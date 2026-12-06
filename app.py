import hashlib
from io import BytesIO
from datetime import datetime, timezone
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from audit import audit

st.set_page_config(page_title='NBA Data Quality Monitor',page_icon='🏀',layout='wide')
BASE='https://raw.githubusercontent.com/sportsdataverse/hoopR-nba-data/'
REPO='https://github.com/sportsdataverse/hoopR-nba-data'

@st.cache_data(ttl=900,show_spinner=False,max_entries=3)
def fetch(season,ref):
    files=[f'nba/schedules/parquet/nba_schedule_{season}.parquet',f'nba/pbp/parquet/play_by_play_{season}.parquet']
    frames=[]; evidence=[]
    for path in files:
        url=f'{BASE}{ref}/{path}'
        r=requests.get(url,timeout=(15,120)); r.raise_for_status()
        frames.append(pd.read_parquet(BytesIO(r.content)))
        evidence.append({'URL':url,'SHA-256':hashlib.sha256(r.content).hexdigest(),'Bytes':len(r.content)})
    return audit(*frames),evidence,datetime.now(timezone.utc).isoformat()

def csv(df): return df.to_csv(index=False).encode('utf-8')

def pct(v): return 'N/A' if pd.isna(v) else f'{v:.2f}%'

st.sidebar.header('Audit controls')
season=st.sidebar.number_input('Season ending year',min_value=2003,max_value=2027,value=2027,step=1)
ref=st.sidebar.text_input('Git reference (branch or commit SHA)',value='main').strip()
st.sidebar.caption('Default: 2026/27. Historical seasons depend on source availability and compatible core schemas.')
run=st.sidebar.button('Run / refresh audit',type='primary',use_container_width=True)
st.sidebar.markdown(f'[Source repository]({REPO})')
st.title('NBA Data Quality Monitor')
st.caption('Independent data analytics project · SportsDataverse schedule and play-by-play data')
if run:
    fetch.clear()
    st.session_state.pop('result',None)
    if not ref or any(x in ref for x in ['..','?','#','\\',' ']): st.error('Enter a valid branch or commit reference.')
    else:
        try:
            with st.spinner('Downloading datasets and validating game records…'):
                st.session_state['result']=(season,ref,*fetch(season,ref))
        except Exception as exc: st.error(f'Audit could not run: {exc}')
if 'result' not in st.session_state:
    st.info('Choose a season and select Run / refresh audit. Results below are an archived 2026/27 notebook snapshot, not live output for the selected season.')
    for col,(label,value) in zip(st.columns(4),[('Games audited','327'),('Events','161,873'),('Score agreement','99.69%'),('Score discrepancies','1')]): col.metric(label,value)
    st.subheader('Notebook case study · 5 December 2026')
    st.write('Game 401910021: Minnesota 99–102 New York in schedule and ESPN summary, versus 97–102 in both play-by-play sources. All 447 event IDs and associated scores agreed across ESPN and SportsDataverse.')
    st.caption('Reported notebook results; no live data fetched yet. Exact upstream cause not established.')
    st.stop()
loaded_season,loaded_ref,result,evidence,stamp=st.session_state['result']
if (season,ref)!=(loaded_season,loaded_ref): st.warning('Controls changed. Run a new audit to update the displayed results.')
st.caption(f'Season {loaded_season-1}/{str(loaded_season)[-2:]} · Retrieved {stamp} · Reference: {loaded_ref}')
report=result['report']; games=result['games']; flagged=games[games.Status.ne('Match')]
rate=report.loc[report['Quality test'].eq('Final score consistency'),'Pass rate (%)'].iloc[0]
for col,(label,value) in zip(st.columns(4),[('Completed games audited',f'{len(games):,}'),('Event records',f"{result['events']:,}"),('Score agreement',pct(rate)),('Flagged games',f'{len(flagged):,}')]): col.metric(label,value)
if report['Issues found'].gt(0).any(): st.warning('One or more validation checks detected issues. Review the details below.')
else: st.info('No issues detected among evaluated checks. This is not a guarantee of data accuracy or completeness.')
if report['Status'].eq('Unavailable').any():
    st.info('Some checks are unavailable in this dataset schema (e.g. possession_number). They are not counted as passed or failed; all supported checks are still evaluated.')
tabs=st.tabs(['Overview','Game explorer','Missing values','Freshness','Sources & method'])
with tabs[0]:
    fig=px.bar(report.dropna(subset=['Pass rate (%)']),x='Pass rate (%)',y='Quality test',color='Status',orientation='h',text='Pass rate (%)',hover_data=['Records checked','Issues found'],color_discrete_map={'Passed':'#16a34a','Issue detected':'#d97706'},category_orders={'Quality test':report['Quality test'].tolist()})
    fig.update_traces(texttemplate='%{text:.2f}%',textposition='outside'); fig.update_layout(height=620,xaxis_range=[0,112],yaxis_title=None,legend_title=None);fig.update_yaxes(autorange='reversed')
    st.plotly_chart(fig,use_container_width=True)
    st.caption('Only evaluated checks appear in the chart. The table also lists unavailable and no-data checks.')
    st.dataframe(report,hide_index=True,use_container_width=True)
    st.download_button('Download audit report',csv(report),'nba_quality_report.csv','text/csv')
with tabs[1]:
    only=st.checkbox('Show flagged games only',value=True)
    query=st.text_input('Filter by game ID or team').strip().lower()
    shown=flagged.copy() if only else games.copy()
    if query:
        mask=shown.game_id.astype(str).str.lower().str.contains(query,regex=False)
        for c in ['home_display_name','away_display_name']:
            if c in shown: mask |= shown[c].astype(str).str.lower().str.contains(query,regex=False)
        shown=shown[mask]
    st.dataframe(shown,hide_index=True,use_container_width=True)
    st.download_button('Download displayed games',csv(shown),'nba_game_audit.csv','text/csv')
    st.caption('Flagged games include missing play-by-play, unverifiable scores and score discrepancies. A discrepancy is not proof of which source is correct.')
with tabs[2]:
    profile=result['profile']; top=profile.head(15)
    st.plotly_chart(px.bar(top,x='Missing (%)',y='Field',orientation='h',hover_data=['Missing values']).update_yaxes(autorange='reversed'),use_container_width=True)
    st.dataframe(profile,hide_index=True,use_container_width=True)
    st.download_button('Download missing-value profile',csv(profile),'nba_missing_values.csv','text/csv')
    st.caption('Null values may be structurally expected (e.g. additional player IDs). The chart does not classify them as errors.')
with tabs[3]:
    st.write('Latest play-by-play date:',str(result['latest_pbp']))
    st.write('Latest completed schedule date:',str(result['latest_completed']))
    daily=result['daily']; available=daily[daily['game_date'].le(result['latest_completed'])].tail(30)
    if not available.empty: st.plotly_chart(px.line(available,x='game_date',y=['Scheduled','Completed','With PBP'],markers=True),use_container_width=True)
    st.dataframe(daily,hide_index=True,use_container_width=True)
    st.download_button('Download daily coverage',csv(daily),'nba_daily_coverage.csv','text/csv')
    st.caption('Internal freshness only: both datasets may be stale together. Independent schedule validation is not automated.')
with tabs[4]:
    st.dataframe(pd.DataFrame(evidence),hide_index=True,use_container_width=True)
    st.write('Game IDs are normalized. The last uniquely ordered event is compared with the schedule; games with ambiguous order or duplicate completed schedule IDs are excluded from score agreement and flagged as unverifiable. No-data tests do not pass.')
    st.write('Scoring field completeness checks five core fields: primary athlete ID and name, team ID, and home and away scores. Scoring possession completeness is a separate check; if possession_number is absent, its result is unavailable, not a pass or failure.')
    st.write('The tool checks internal agreement, not official NBA accuracy. Event completeness, logically duplicated events with distinct IDs, and exact upstream causes are outside its scope. Scoring field rules are heuristic. No automatic data repair is performed.')
    st.write('Main is mutable; record the hashes above or use an immutable commit SHA for reproducibility. Files are fetched separately, so a moving branch may change between requests.')
    st.download_button('Download source provenance',csv(pd.DataFrame(evidence).assign(retrieved_at=stamp,git_ref=loaded_ref,season=loaded_season)),'nba_source_provenance.csv','text/csv')
