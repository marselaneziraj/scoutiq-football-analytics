# ScoutIQ | Football analytics and explainable scouting

**Marsela Neziraj** · 

How can a scout narrow a shortlist while keeping the evidence visible? ScoutIQ connects match events, opportunity quality, role-specific rates and similar players in one local Streamlit application. The default workspace covers UEFA Euro 2024 and opens with Albania selected.

![ScoutIQ dashboard with the Albania squad and expected goals per match](assets/overview.png)

My experience as a Statistics & Database Intern at FSHF and a Match Operations Coordinator at UEFA motivated this independent study of event data and player evaluation. Neither organization provided private data or endorsed the project. All football data comes from [StatsBomb Open Data](https://github.com/hudl/open-data).

![StatsBomb](assets/statsbomb.png)

## Run on Windows

1. Extract the entire ZIP into a writable folder. Install 64-bit Python 3.12 if needed.
2. Double-click **START_WINDOWS.bat**. It creates a local virtual environment, installs packages and starts Streamlit. Keep the terminal open.
3. Review the [StatsBomb agreement](https://github.com/hudl/open-data/blob/master/LICENSE.pdf) and the provider’s [registration request](https://statsbomb.com/resource-centre/). Select **Download & train** in the browser. Allow time for 51 matches and three models. If needed, open http://127.0.0.1:8501.
4. Stop with Ctrl+C. On later launches the application reads its local database. No API key, paid service or separate SQL server is required.

The initial setup requires internet access for dependencies and about 153 MiB of match JSON. Allow several GB for Python dependencies and workspace files. The launcher is a convenience wrapper. For manual installation, open PowerShell in the extracted folder and run

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
~~~

## Run on Linux or macOS

~~~bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
~~~

If XGBoost on macOS reports a missing OpenMP runtime, install libomp with Homebrew. Use a single local build at a time.

## A five-minute portfolio walkthrough

1. **Overview** shows team xG per game and role indices. Scroll to compare the cluster averages and inspect players in PCA space.
2. Under **Team Analytics**, select Albania and Italy vs Albania. Change the pass threshold and hover over directed links. Compare pass origins with shot locations.
3. In **Player Analytics**, search for Kristjan Asllani. Filter the heatmap to passes. Check minutes and role before interpreting the chart.
4. In **Similar Player Finder**, inspect another team's midfielders. Use **Player Comparison** to determine whether similar shapes conceal different activity levels. Change the minimum minutes and examine whether the result holds.
5. In **Expected Goals**, compare the three models with the training prevalence baseline. Select a shot and inspect the boosted model’s log-odds contributions.
6. In **Scouting Reports**, export a standalone HTML analysis. Open it locally and print to PDF. **Methodology** details the assumptions and limitations.

## Measured validation results

A local run of the full 2024 tournament yielded 51 matches, 24 teams, 493 players with estimated playing time, 1,316 shots and 107 shot goals. At 180 minutes, 265 players qualified. Own goals and shootouts are outside the shot target. The five grouped folds held out 10, 10, 10, 10 and 11 matches respectively.

| Out-of-fold forecast | Brier ↓ | Log loss ↓ | ROC-AUC ↑ |
|---|---:|---:|---:|
| Training prevalence | 0.07474 | 0.28225 | 0.46812 |
| Logistic regression | 0.06688 | 0.24582 | 0.75092 |
| Random forest | 0.06815 | 0.24973 | 0.74400 |
| XGBoost | 0.06878 | 0.25375 | 0.72694 |

Logistic regression reduced Brier error by approximately 10.5% relative to fold prevalence and produced 106.2 total xG. The baseline varies between folds, so its pooled AUC can differ from 0.5. The close tournament total alone cannot establish calibration. Inspect the reliability curves, especially high-probability bins with few goals. Repeated use of one tournament limits conclusions about future competitions. [Read the full methodology](METHODS.md).

## Engineering and reproducibility

| Module | Responsibility |
|---|---|
| collect.py | Fetch official JSON from hudl/open-data, retry with the legacy StatsBomb path and cache successful responses |
| football.py | Parse pitch coordinates, timeline intervals, actions and shot geometry |
| build.py | Build the six SQLite tables, aggregate roles with SQL window functions and replace the database after a successful run |
| models.py | Fit fold-local pipelines, validate native TreeSHAP additivity, compute percentiles, K-Means, PCA and cosine matches |
| visuals.py | Render interactive Plotly pitches, mplsoccer spatial bins and calibration plots |
| reports.py | Produce evidence-based printable reports with embedded source attribution |
| app.py | Serve all eight views from local SQLite |

With the virtual environment active, optional commands are

~~~bash
python build.py --catalog
python build.py --competition 55 --season 282
python -m pip install pytest
python -m pytest -q
~~~

StatsBombPy supplies the optional public competition catalog. The main collector reads the original nested events to retain tactical lineups and timestamp precision. The default tournament is tested. Other competitions must have compatible events, enough scoring matches for cross-validation and one team per player. A successful rebuild replaces the active snapshot. Use --limit 12 for a smaller trial. Rerun without the limit to restore full coverage.

Raw files persist under data/raw. If access fails, retry or copy the matching matches/55/282.json and events files from the official repository into data/raw, preserving the directory structure. Remove the relevant local cache files before rebuilding to refresh upstream changes. The source branch can change. Exact reproduction depends on the same data and library versions. The reference run used Python 3.12, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, XGBoost 3.0.4 and Streamlit 1.59.2. Native XGBoost pred_contribs provides TreeSHAP without a separate SHAP dependency.

The tests cover geometry, timekeeping, dismissals, shootout exclusion, exposure, role filters, match grouping and SHAP additivity. The dashboard test checks onboarding without a database and all eight pages after a build. The database reconciliation test skips until a local build exists. GitHub Actions runs without publishing or downloading match files.

## Publication

Source and brand mark belong to StatsBomb. The logo is from the [official repository](https://github.com/hudl/open-data/tree/master/img). Retain the source credit and official logo on any shared analysis, including cropped screenshots. This project is for non-commercial research. Follow the [StatsBomb Public Data User Agreement](https://github.com/hudl/open-data/blob/master/LICENSE.pdf). Do not redistribute source records, the local database or extracts. The included .gitignore excludes local data. 
