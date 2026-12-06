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

Or upload the project files to a GitHub repository and deploy `app.py` with Streamlit Community Cloud. The initial screen shows archived notebook findings; run an audit to retrieve and analyze fresh data. The default season ends in 2027; historical seasons are experimental until validated.

## Original audit (5 December 2026, notebook snapshot)

- 327 completed games, all with at least one play-by-play event.
- 161,873 events; no duplicate game/event keys or missing identifiers.
- 326/327 comparable final scores matched (99.69%).
- 38,591 recorded scoring events; no nulls in six selected scoring fields.
- Case 401910021, Minnesota vs New York, 19 November 2026: schedule and ESPN summary 99–102; SportsDataverse and ESPN play-by-play 97–102. All 447 unique event IDs and associated home/away scores matched between the two PBP sources. This supports an upstream inconsistency in the retrieved snapshots, not proof of the original cause.
- Issue [#39](https://github.com/sportsdataverse/hoopR-nba-data/issues/39), the initial investigation target, was not reproducible in the downloaded snapshot.

The notebook's quarter reference scores were manually transcribed; independently recheck the official gamebook and suspected scoring event before citing them publicly. No original dataset commit or content hash was recorded at the time. The archived results above are notebook-reported, not recalculated by this app.

## Version 1.1 — historical schema compatibility

The audit now has 15 checks. Five core scoring fields are validated independently of `possession_number`. When that column is absent, the scoring possession completeness check is marked Unavailable, with no pass rate or issue count; the other checks continue. When the column exists, missing scoring possession values are flagged. Other required fields remain mandatory. Historical live compatibility still requires testing.

## Method and limitations

The app checks game coverage relative to completed schedule records, score agreement using the last uniquely ordered event, event key integrity, scoring fields, and schema-related date/status/order checks. An unavailable or ambiguous final score is excluded from agreement and reported separately. An empty denominator is not a pass. Multiple checks can flag the same underlying problem; do not sum their issue counts as unique defects. Null field profiles are descriptive, not automatic error labels. No external official scoreboard is queried; both input files can be stale or wrong together. A record's presence does not establish complete event coverage. Historical schemas and upstream revisions may affect results. Source URLs, retrieval time and content hashes are exported for traceability; use a fixed commit SHA for repeatability.

## Tests

`python -m unittest -v` runs offline synthetic checks. Current-season live retrieval and Streamlit rendering were verified in version 1.0; the updated application and historical seasons must be retested in the deployment environment. No raw third-party data is bundled. Review source data terms before redistribution. The project was developed with AI assistance; review and understand the code before presenting it or submitting findings.
