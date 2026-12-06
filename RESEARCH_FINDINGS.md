# Every Point Counts — NBA data quality investigation

**Audit snapshots:** 5–6 December 2026. **Upstream evidence captured:** 6 December 2026, 17:23 UTC.

## Objective and scope

An independent audit of public NBA schedule and play-by-play datasets published by SportsDataverse. The project compares completed game IDs and final scores, evaluates event identifiers and selected fields, and flags potential inconsistencies for investigation. The application was tested across four season snapshots: 2022/23, 2024/25, 2025/26 and the ongoing 2026/27 season. The dashboard runs up to 15 checks depending on available columns. These are consistency and coverage tests, not certification of every event's correctness.

The archived upstream responses were checked separately from the dashboard. All six ESPN headers report completed games. The comparisons below are in home–away order; the gap is the sum of absolute differences in the two team scores, not necessarily the number of missing scoring plays.

## Results

| ESPN game ID | Season | Home vs away | ESPN scoreboard | Last ESPN event score | Gap | ESPN events | Q4 events | Feed label |
|---|---|---|---:|---:|---:|---:|---:|---|
| 401910021 | 2026/27 | Minnesota vs New York | 99–102 | 97–102 | 2 | 447 | 116 | full |
| 401810469 | 2025/26 | Chicago vs LA Clippers | 138–110 | 129–107 | 12 | 426 | 97 | none |
| 401810102 | 2025/26 | New Orleans vs Oklahoma City | 109–126 | 109–120 | 6 | 481 | 123 | full |
| 401469200 | 2022/23 | Milwaukee vs Indiana | 123–139 | 123–136 | 3 | 468 | 128 | full |
| 401469149 | 2022/23 | Orlando vs Utah | 124–131 | 124–129 | 2 | 450 | 119 | full |
| 401468786 | 2022/23 | Portland vs Cleveland | 113–119 | 89–85 | 58 | 347 | 0 | full |

Four feeds contain an end-of-game record but disagree with their respective scoreboard. Chicago's last returned event is in Q4 with 14.4 seconds left. The `playByPlaySource` flag is `none`, despite 426 returned plays; the audited SportsDataverse dataset has zero plays for this game. The documented hoopR parser excludes feeds labeled `none`, which is a plausible explanation; the historical build has not been reproduced. Portland's feed contains no fourth-quarter events and its last returned event is in Q3 with 1:03 left. The audited SportsDataverse play-by-play for the other five games has the same reported terminal scores and counts as the upstream snapshots. This does not establish that all events across all five feeds are identical.

## Reproduction

Run `python reproduce_findings.py` (Python 3.9+, no extra libraries). It fetches the ESPN summary for the six IDs and prints scoreboard scores, final returned event scores, event counts, period and clock, and the feed label. The source endpoint is `https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event=<game_id>`.

For offline comparison with a privately held evidence archive, run `python reproduce_findings.py --archive NBA_Research_Evidence.zip`. This was tested against the six archived responses; live data may change. The archive is not included in the public submission. Historical SportsDataverse snapshots were retrieved from the moving `main` reference; exact historical source files/commit pins are not included here. This report does not claim that these are previously unknown issues or that any upstream provider has accepted or corrected them.

## Suggested maintainer discussion

Would a per-game coverage/score mismatch indicator, including incomplete feeds and unavailable feeds, be useful to downstream users? The existing reconstruction fallback and `score_source` field already address important scoring limitations. This proposal is to surface residual cases rather than modify scores without evidence. I would be happy to discuss a contribution or test fixture if useful.

## Links

- Data repository: https://github.com/sportsdataverse/hoopR-nba-data
- Existing scoring reconstruction documentation: https://github.com/sportsdataverse/hoopR/blob/main/NEWS.md
- NBA play-by-play parser: https://github.com/sportsdataverse/hoopR/blob/main/R/espn_nba_data.R
- Related issue: https://github.com/sportsdataverse/hoopR/issues/146 (different example of upstream scoring/order problems)
- Project code: https://github.com/osariemen111/nba-data-quality-monitor
- Application: https://nba-data-quality-monitor.streamlit.app
