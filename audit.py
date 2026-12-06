"""NBA schedule and play-by-play validation. No network calls in this module."""
import pandas as pd

SCORE_FIELDS = ['athlete_id_1','athlete_name_1','team_id','home_score','away_score']
S_REQUIRED = ['game_id','game_date','status_type_completed','home_score','away_score']
P_REQUIRED = ['game_id','id','game_date','game_play_number','scoring_play',*SCORE_FIELDS]

def normalize_id(series):
    s = series.astype('string').str.strip().str.replace(r'^(\d+)\.0+$',r'\1',regex=True)
    return s.mask(s.str.lower().isin(['','nan','none','null','<na>']))

def present(series):
    return series.notna() & ~series.astype('string').str.strip().str.lower().isin(['','nan','none','null','<na>'])

def bool_masks(series):
    s = series.astype('string').str.strip().str.lower()
    yes = s.isin(['true','1','1.0']); no = s.isin(['false','0','0.0'])
    return yes, ~(yes | no)

def audit(schedule, pbp):
    for name, df, required in [('Schedule',schedule,S_REQUIRED),('Play-by-play',pbp,P_REQUIRED)]:
        missing = sorted(set(required)-set(df.columns))
        if missing: raise ValueError(f'{name} missing required columns: {", ".join(missing)}')
    s = schedule.copy(); p = pbp.copy()
    for df in (s,p):
        df['game_id'] = normalize_id(df['game_id'])
        df['game_date'] = pd.to_datetime(df['game_date'],errors='coerce',utc=True).dt.tz_localize(None).dt.normalize()
        for col in ['home_score','away_score']:
            vals = pd.to_numeric(df[col],errors='coerce')
            df[col] = vals.where(vals.ge(0) & vals.lt(float('inf')) & vals.mod(1).eq(0))
    p['id'] = normalize_id(p['id'])
    done, unknown_status = bool_masks(s['status_type_completed'])
    scoring, unknown_scoring = bool_masks(p['scoring_play'])
    completed_rows = s[done & s.game_id.notna()]
    completed = completed_rows.drop_duplicates('game_id').copy()
    ambiguous_schedule = set(completed_rows.loc[completed_rows.duplicated('game_id',keep=False),'game_id'])
    p_valid = p.dropna(subset=['game_id','id'])
    counts = p.groupby('game_id').size()
    completed['pbp_events'] = completed.game_id.map(counts).fillna(0).astype(int)
    p['event_order'] = pd.to_numeric(p['game_play_number'],errors='coerce')
    p['event_order'] = p.event_order.where(p.event_order.ge(0) & p.event_order.lt(float('inf')) & p.event_order.mod(1).eq(0))
    bad_order = set(p.loc[p.event_order.isna(),'game_id'].dropna())
    ordered = p.dropna(subset=['game_id','event_order'])
    tied_order = set(ordered.loc[ordered.duplicated(['game_id','event_order'],keep=False),'game_id'])
    final = ordered.sort_values(['game_id','event_order'],kind='stable').drop_duplicates('game_id',keep='last')
    extra = [c for c in ['text','score_source'] if c in final]
    details = completed[['game_id','game_date','home_score','away_score','pbp_events'] + [c for c in ['home_display_name','away_display_name'] if c in completed]].merge(
        final[['game_id','home_score','away_score',*extra]],on='game_id',how='left',suffixes=('_schedule','_pbp'),validate='one_to_one')
    score_cols = ['home_score_schedule','away_score_schedule','home_score_pbp','away_score_pbp']
    comparable = details[score_cols].notna().all(axis=1) & ~details.game_id.isin(bad_order | tied_order | ambiguous_schedule)
    mismatch = comparable & ((details.home_score_schedule != details.home_score_pbp) | (details.away_score_schedule != details.away_score_pbp))
    details['Status'] = 'Match'
    details.loc[mismatch,'Status'] = 'Score discrepancy'
    details.loc[~comparable,'Status'] = 'Unverifiable score'
    details.loc[details.pbp_events.eq(0),'Status'] = 'Missing play-by-play'
    for side in ['home','away']:
        details[f'{side}_difference'] = (details[f'{side}_score_schedule'] - details[f'{side}_score_pbp']).where(comparable)
    scored = p[scoring]
    missing_scoring = ~pd.DataFrame({c:present(scored[c]) for c in SCORE_FIELDS}).all(axis=1)
    has_possession = 'possession_number' in p.columns
    possession_issues = int((~present(scored['possession_number'])).sum()) if has_possession else None
    report = pd.DataFrame([
        ('Game coverage',len(completed),int(completed.pbp_events.eq(0).sum())),
        ('Final score consistency',int(comparable.sum()),int(mismatch.sum())),
        ('Final score availability',len(details),int((~comparable).sum())),
        ('Event uniqueness',len(p_valid),int(p_valid.duplicated(['game_id','id']).sum())),
        ('Event ID completeness',len(p),len(p)-len(p_valid)),
        ('Scoring field completeness',len(scored),int(missing_scoring.sum())),
        ('Scoring possession completeness',len(scored) if has_possession else 0,possession_issues),
        ('Completed schedule ID completeness',int(done.sum()),int((done & s.game_id.isna()).sum())),
        ('Completed schedule ID uniqueness',len(completed_rows),len(completed_rows)-len(completed)),
        ('Schedule status validity',len(s),int(unknown_status.sum())),
        ('Scoring flag validity',len(p),int(unknown_scoring.sum())),
        ('Event order availability',len(p),int(p.event_order.isna().sum())),
        ('Event order uniqueness',len(ordered),int(ordered.duplicated(['game_id','event_order']).sum())),
        ('Schedule date validity',len(s),int(s.game_date.isna().sum())),
        ('Play-by-play date validity',len(p),int(p.game_date.isna().sum())),
    ],columns=['Quality test','Records checked','Issues found'])
    report['Pass rate (%)'] = (100*(1-report['Issues found']/report['Records checked'].where(report['Records checked'].gt(0)))).round(2)
    report['Status'] = ['No data' if n==0 else 'Issue detected' if i else 'Passed' for n,i in zip(report['Records checked'],report['Issues found'])]
    if not has_possession:
        report.loc[report['Quality test'].eq('Scoring possession completeness'),'Status'] = 'Unavailable'
    report['Issues found'] = report['Issues found'].astype('Int64')
    profile = pd.DataFrame({'Field':pbp.columns,'Missing values':pbp.isna().sum().to_numpy(),'Missing (%)':(pbp.isna().mean()*100).round(2).to_numpy()}).sort_values('Missing (%)',ascending=False)
    daily = pd.concat([s.groupby('game_date').game_id.nunique().rename('Scheduled'),completed.groupby('game_date').game_id.nunique().rename('Completed'),p.groupby('game_date').game_id.nunique().rename('With PBP')],axis=1).fillna(0).astype(int).sort_index().reset_index()
    return {'report':report,'games':details,'profile':profile,'daily':daily,'events':len(p),'latest_pbp':p.game_date.max(),'latest_completed':completed.game_date.max()}
