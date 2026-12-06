# NBA Data Quality Monitor

Independent Python/Streamlit project for auditing NBA schedule and play-by-play data from [SportsDataverse](https://github.com/sportsdataverse/hoopR-nba-data). Not affiliated with the NBA, ESPN or SportsDataverse.

## Run locally

Python 3.10+ recommended. In a terminal opened in this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py
```

Or upload the project files to a GitHub repository and deploy `app.py` with Streamlit Community Cloud. The initial screen shows archived notebook findings; run an audit to retrieve and analyze fresh data. The default season ends in 2027; 2024/25 and 2025/26 were tested in v1.1; other historical seasons are experimental.

## Original audit (5 December 2026, notebook snapshot)

- 327 completed games, all with at least one play-by-play event.
- 161,873 events; no duplicate game/event keys or missing identifiers.
- 326/327 comparable final scores matched (99.69%).
- 38,591 recorded scoring events; no nulls in six selected scoring fields.
- Case 401910021, Minnesota vs New York, 19 November 2026: schedule and ESPN summary 99–102; SportsDataverse and ESPN play-by-play 97–102. All 447 unique event IDs and associated home/away scores matched between the two PBP sources. This supports an upstream inconsistency in the retrieved snapshots, not proof of the original cause.
- Issue [#39](https://github.com/sportsdataverse/hoopR-nba-data/issues/39), the initial investigation target, was not reproducible in the downloaded snapshot.

The notebook's quarter reference scores were manually transcribed; independently recheck the official gamebook and suspected scoring event before citing them publicly. No original dataset commit or content hash was recorded at the time. The archived results above are notebook-reported, not recalculated by this app.

## Version 1.1 — historical schema compatibility

The audit now has 15 checks. Five core scoring fields are validated independently of `possession_number`. When that column is absent, the scoring possession completeness check is marked Unavailable, with no pass rate or issue count; the other checks continue. When the column exists, missing scoring possession values are flagged. Other required fields remain mandatory. Live historical compatibility was subsequently demonstrated for 2024/25 and 2025/26. Other historical seasons remain unverified.

## Method and limitations

The app checks game coverage relative to completed schedule records, score agreement using the last uniquely ordered event, event key integrity, scoring fields, and schema-related date/status/order checks. An unavailable or ambiguous final score is excluded from agreement and reported separately. An empty denominator is not a pass. Multiple checks can flag the same underlying problem; do not sum their issue counts as unique defects. Null field profiles are descriptive, not automatic error labels. No external official scoreboard is queried; both input files can be stale or wrong together. A record's presence does not establish complete event coverage. Historical schemas and upstream revisions may affect results. Source URLs, retrieval time and content hashes are exported for traceability; use a fixed commit SHA for repeatability.

## Tests

`python -m unittest -v` runs offline synthetic checks. Current-season live retrieval and Streamlit rendering were verified in version 1.0; the updated v1.1 application was subsequently verified for 2024/25 and 2025/26. The v2.0 presentation layer must be retested in the deployment environment. No raw third-party data is bundled. Review source data terms before redistribution. The project was developed with AI assistance; review and understand the code before presenting it or submitting findings.

## Version 2.0 — Every Point Counts

The visual redesign adds an original animated basketball hero with three-pointer, layup and dunk modes, pause and reduced-motion support, an illustrative shot during retrieval, plain-English validation labels, an interactive score-agreement chart, visual game comparisons, and a compact game explorer. The underlying 15-check validation engine is unchanged from v1.1. No third-party artwork or NBA footage is bundled.

The landing page presents an archived research snapshot from December 5–6, 2026, distinct from live audit results:

| Season | Completed games audited | Event records | Flagged games |
|---|---:|---:|---:|
| 2024/25 | 1,324 | 624,997 | 0 |
| 2025/26 | 1,326 | 642,472 | 2 |
| 2026/27 (partial) | 327 | 161,873 | 1 |
| Total | 2,977 | 1,429,342 | 3 |

Version 1.x was successfully deployed and audited these three seasons. The two historical cases were investigated on December 6: game 401810469 had zero SportsDataverse play-by-play records while the retrieved ESPN feed had 426 events and ended at 129–107 with 14.4 seconds left, versus a summary score of 138–110. Game 401810102 had a 109–126 summary score versus 109–120 in both play-by-play sources, each with 481 events. Matching counts do not prove event-level equivalence. The precise upstream causes are unknown. These observations are reported from the research sessions and may not reproduce after source revisions. No claim of external acceptance is made.

Version 2.0 requires deployment smoke testing. The existing offline audit tests remain applicable; the interface has been redesigned without new Python dependencies. Use the sidebar to select a season and run a live audit; historical availability is not guaranteed. All animations are illustrative, not actual game events or progress measurements.

## Version 2.1 — Courtside visual refresh

The presentation uses a black, crimson and warm-cream palette, condensed sports-editorial headline styling, and AI-generated raster player poses in a Chicago Bulls uniform. The original hero eyebrow label is removed. Three-pointer, layup and dunk scenes use pose swaps and CSS movement rather than a rigged 3D model. Artwork is illustrative, not a reconstruction of actual NBA games. No new runtime dependencies are introduced; the v1.1 audit engine remains unchanged. This project is not affiliated with any team or league.
