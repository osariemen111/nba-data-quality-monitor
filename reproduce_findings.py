"""Reproduce six ESPN scoreboard/play-by-play comparisons.
Python 3.9+; standard library only. Default retrieves current responses.
Pass --archive to verify a privately retained evidence ZIP instead.
"""
import argparse
import json
from datetime import datetime, timezone
from urllib.request import urlopen
from zipfile import ZipFile

IDS = ('401910021','401810469','401810102','401469200','401469149','401468786')
BASE = 'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event='


def summarize(data, game_id):
    header = data['header']
    if str(header['id']) != game_id:
        raise ValueError('Unexpected game ID')
    game = header['competitions'][0]
    teams = {t['homeAway']: t for t in game['competitors']}
    final = tuple(int(teams[side]['score']) for side in ('home','away'))
    plays = data.get('plays') or []
    last = plays[-1] if plays else {}
    scores = (last.get('homeScore'), last.get('awayScore'))
    periods = [p.get('period', {}).get('number') for p in plays]
    gap = sum(abs(a-int(b)) for a,b in zip(final,scores)) if all(x is not None for x in scores) else None
    return {'game_id': game_id,
            'home': teams['home']['team']['displayName'],
            'away': teams['away']['team']['displayName'],
            'completed': game.get('status',{}).get('type',{}).get('completed'),
            'scoreboard_home_away': final, 'last_pbp_home_away': scores,
            'combined_absolute_score_gap': gap,
            'events': len(plays), 'q4_events': periods.count(4),
            'playByPlaySource': game.get('playByPlaySource'),
            'last_period': last.get('period',{}).get('number'),
            'last_clock': last.get('clock',{}).get('displayValue'),
            'last_event': last.get('text')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', help='Private ZIP of saved ESPN responses')
    args = parser.parse_args()
    if args.archive:
        with ZipFile(args.archive) as z:
            for game_id in IDS:
                saved = json.loads(z.read(game_id+'.json'))
                print(json.dumps(dict(summarize(saved['data'], game_id), retrieved_at=saved['retrieved_at'], source=saved['source']), ensure_ascii=False))
    else:
        for game_id in IDS:
            try:
                with urlopen(BASE+game_id, timeout=30) as response:
                    data = json.load(response)
                print(json.dumps(dict(summarize(data,game_id), retrieved_at=datetime.now(timezone.utc).isoformat(), source=BASE+game_id), ensure_ascii=False))
            except Exception as exc:
                print(json.dumps({'game_id':game_id, 'error':str(exc)}))

if __name__ == '__main__':
    main()
