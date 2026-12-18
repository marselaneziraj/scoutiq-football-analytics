<div align="center">

# ScoutIQ ⚽

### Explainable Machine Learning for Football Performance Analysis and Intelligent Player Scouting

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

An end-to-end football analytics platform combining machine learning, statistical analysis and interactive visualizations to support player evaluation and recruitment decisions.

[Overview](#project-overview) •
[Features](#key-features) •
[Results](#model-evaluation-and-results) •
[Installation](#installation) •
[Methodology](METHODS.md)

</div>

---

## Project Overview

How can football clubs identify promising players, evaluate performance and make more informed recruitment decisions using event-level data?

ScoutIQ explores this question through an interactive football analytics platform built with Python and real StatsBomb event data.

The platform transforms raw football events into interpretable performance indicators, expected goals predictions, player similarity recommendations and position-specific scouting reports.

The project covers the complete data science workflow, from automated data collection and feature engineering to machine learning, model evaluation, explainability and interactive application development.

### Project at a Glance

| Metric | Value |
|---|---:|
| Competition | UEFA Euro 2024 |
| Matches analysed | 51 |
| National teams | 24 |
| Players analysed | 493 |
| Located player events processed | 186,077 |
| Shots analysed | 1,316 |
| Goals from shot events | 107 |
| Supervised ML models | 3 |
| Interactive dashboard pages | 8 |
| Best observed ROC-AUC | 0.7509 |

---

## Dashboard Preview

![ScoutIQ Dashboard](assets/overview.png)

The dashboard provides an interactive environment for exploring team performance, individual player profiles, playing styles and machine learning predictions.

Albania is selected by default, allowing users to explore the national team's performance within the wider UEFA Euro 2024 tournament.

---

## Key Features

### Football Performance Analytics

- Individual player performance analysis.
- Team-level performance evaluation.
- Position-specific performance metrics.
- Per-90-minute statistical normalization.
- Role-based percentile rankings.
- Interactive player comparisons.

### Expected Goals Prediction

- Machine learning-based Expected Goals (xG) estimation.
- Shot distance and shooting angle calculations.
- Body part and match situation analysis.
- Interactive shot maps.
- Probability calibration analysis.
- SHAP-based prediction explanations.

### Intelligent Player Scouting

- Player similarity recommendations using cosine similarity.
- Playing-style identification using K-Means clustering.
- Dimensionality reduction using Principal Component Analysis.
- Position-specific player evaluation.
- Automated scouting reports.
- Downloadable and printable player assessments.

### Tactical Visualizations

- Interactive football pitches.
- Player event heatmaps.
- Passing network analysis.
- Shot location visualizations.
- Playing-style cluster visualizations.
- Model calibration curves.

---

## Dataset

ScoutIQ uses publicly available football event data provided by StatsBomb.

**Data source:** [StatsBomb Open Data](https://github.com/hudl/open-data)

The primary dataset covers UEFA Euro 2024 and includes detailed information about on-ball actions, match events and tactical changes.

| Data component | Information extracted |
|---|---|
| Matches | Teams, competition and match dates |
| Shots | Location, outcome, body part and situation |
| Passes | Origin, destination, recipient and completion |
| Players | Identity, position and estimated playing time |
| Defensive actions | Pressures, recoveries and goalkeeper saves |
| Tactical events | Starting lineups, substitutions and formation changes |
| Carries | Movement and forward progression |

The application automatically downloads the required data, processes the event records and stores the analytical results in a local SQLite database.

Raw StatsBomb data is excluded from this repository.

---

## Machine Learning Methodology

### 1. Expected Goals (xG) Model

The Expected Goals model estimates the probability that a shot results in a goal based on the characteristics of the shooting opportunity.

The problem is formulated as a binary classification task.

| Target value | Meaning |
|---|---|
| 0 | Shot did not result in a goal |
| 1 | Shot resulted in a goal |

Three supervised machine learning algorithms are compared.

| Algorithm | Purpose |
|---|---|
| Logistic Regression | Interpretable probability estimation |
| Random Forest | Nonlinear relationships and feature interactions |
| XGBoost | Gradient-boosted decision trees |

### 2. Feature Engineering

The following features are extracted or calculated from event-level data.

| Feature | Description |
|---|---|
| Shot distance | Distance between the shooter and the centre of the goal |
| Shooting angle | Visible angle between the two goalposts |
| Body part | Body part used to take the shot |
| Shot situation | Open play, penalty, free kick and other situations |
| Play pattern | Tactical context leading to the shot |
| Under pressure | Whether the shooter was under defensive pressure |
| First-time shot | Whether the shot was taken first time |

### 3. Data Leakage Prevention

Only information available at the time of the shot is used as predictive input.

The following information is excluded from the model features.

- Shot outcome.
- Final ball coordinates.
- Goalkeeper response.
- Post-shot information.
- Existing StatsBomb xG values.
- Player identity.

Preprocessing transformations are fitted independently within each training fold.

### 4. Cross-Validation Strategy

The models are evaluated using five-fold grouped cross-validation with match identifiers as grouping variables.

All shots belonging to the same match remain in the same fold, preventing events from a single match from appearing in both training and validation sets.

Each shot receives an out-of-fold probability prediction generated by a model trained on other matches.

---

## Model Evaluation and Results

The following results were obtained from a local execution of the complete UEFA Euro 2024 dataset.

| Model | Brier Score ↓ | Log Loss ↓ | ROC-AUC ↑ |
|---|---:|---:|---:|
| Training prevalence baseline | 0.07474 | 0.28225 | 0.46812 |
| **Logistic Regression** | **0.06688** | **0.24582** | **0.75092** |
| Random Forest | 0.06815 | 0.24973 | 0.74400 |
| XGBoost | 0.06878 | 0.25375 | 0.72694 |

### Key Findings

- Logistic Regression achieved the strongest observed performance across all three evaluation metrics.
- The model reduced Brier error by approximately **10.5%** compared with the training prevalence baseline.
- The estimated tournament total was **106.2 xG**, compared with 107 observed goals from shot events.
- The more complex tree-based models did not outperform Logistic Regression on this dataset.

These findings illustrate the importance of evaluating model complexity against dataset size, predictive performance and interpretability.

Logistic Regression is used as the primary xG model throughout the dashboard.

The results are specific to the selected tournament. Further validation across multiple competitions and seasons is required to assess generalizability.

### Evaluation Metrics

| Metric | Purpose |
|---|---|
| Brier Score | Measures squared probability prediction error |
| Log Loss | Evaluates the quality of probability predictions |
| ROC-AUC | Measures the ability to rank scoring opportunities |
| Calibration Curve | Compares predicted probabilities with observed scoring frequencies |

---

## Explainable Artificial Intelligence

ScoutIQ incorporates explainable machine learning through XGBoost's native TreeSHAP implementation.

The dashboard allows users to investigate individual shot predictions and understand which features contributed to the model's estimated scoring probability.

Users can explore questions such as:

- How did shooting distance influence the prediction?
- How did the shooting angle affect the estimated probability?
- What contribution did defensive pressure make?
- How did the shot situation influence the model?

SHAP contributions are calculated in log-odds space and validated against the corresponding XGBoost predictions.

These explanations describe the model's behaviour and should not be interpreted as causal effects.

---

## Player Similarity and Recruitment

### Cosine Similarity

The recommendation system identifies players with comparable statistical profiles within the same positional group.

Player profiles are constructed using role-relative performance percentiles.

The similarity between two player vectors is calculated using cosine similarity.

$$
\text{Similarity}(A,B) =
\frac{A \cdot B}{\|A\|\|B\|}
$$

The recommendation system considers the following outfield performance indicators.

- Completed passes.
- Forward passes.
- Shot assists.
- Forward carries.
- Pressures.
- Ball recoveries.
- Shots.
- Expected goals.

Goalkeepers are evaluated separately using role-specific indicators.

The system supports candidate discovery and shortlist development through statistical comparison.

### Playing-Style Clustering

K-Means clustering is applied to standardized outfield performance statistics to identify groups of players with similar statistical characteristics.

Principal Component Analysis (PCA) projects the multidimensional player profiles into a two-dimensional visualization.

This allows users to explore playing styles, identify comparable profiles and investigate differences between player groups.

Cluster assignments are exploratory and depend on the selected player population.

---

## Position-Specific Player Evaluation

Players are evaluated within positional groups to account for differences in tactical responsibilities.

| Position | Main evaluation indicators |
|---|---|
| Goalkeeper | Saves, completed passes, forward passes |
| Centre-back | Recoveries, completed passes, forward passes, pressures |
| Full-back | Recoveries, forward passes, shot assists, forward carries |
| Midfielder | Passing, progression, chance creation, recoveries, pressures |
| Wide attacker | Shot assists, forward carries, xG, shots |
| Forward | Expected goals, shots, shot assists, pressures |

Counting statistics are normalized per 90 minutes.

$$
\text{Metric per 90} =
\frac{\text{Total metric}}{\text{Minutes played}} \times 90
$$

The role index is calculated using the average of selected positional performance percentiles.

An adjustable minimum playing-time threshold allows users to control the comparison population and reduce the influence of very small samples.

The resulting index represents relative statistical activity within a role. Tactical context and video analysis remain important when assessing overall player quality.

---

## System Architecture

```mermaid
flowchart TD
    A[StatsBomb Open Data] --> B[Automated Data Collection]
    B --> C[Data Cleaning and Transformation]
    C --> D[Feature Engineering]
    D --> E[Expected Goals Modelling]
    D --> F[Player Performance Aggregation]
    E --> G[Model Evaluation and TreeSHAP]
    G --> H[SQLite Database]
    F --> H
    H --> I[Player Similarity]
    H --> J[Playing-Style Clustering]
    H --> K[Performance Analytics]
    I --> L[Streamlit Dashboard]
    J --> L
    K --> L
    L --> M[Scouting Reports]
```

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming language | Python |
| Data manipulation | Pandas, NumPy |
| Database management | SQLite, SQL |
| Machine learning | Scikit-learn, XGBoost |
| Explainable AI | TreeSHAP |
| Unsupervised learning | K-Means, PCA |
| Recommendation system | Cosine Similarity |
| Football data | StatsBomb Open Data, StatsBombPy |
| Data visualization | Plotly, mplsoccer |
| Application development | Streamlit |
| Testing | Pytest |
| Continuous integration | GitHub Actions |
| Version control | Git, GitHub |

---

## Dashboard Walkthrough

The application contains eight interactive pages.

| Page | Functionality |
|---|---|
| Overview | Tournament statistics, team performance and player clusters |
| Player Analytics | Individual metrics, role percentiles, heatmaps and shot maps |
| Team Analytics | Team-level xG, passing networks and match analysis |
| Expected Goals | Model evaluation, calibration and SHAP explanations |
| Player Comparison | Side-by-side statistical comparison |
| Similar Player Finder | Position-specific player recommendations |
| Scouting Reports | Automated and downloadable player assessments |
| Methodology | Technical documentation, assumptions and limitations |

### Example Scouting Workflow

1. Select Albania in the tournament overview.
2. Explore the passing network from the Italy vs Albania match.
3. Analyse Kristjan Asllani's individual performance and event heatmap.
4. Identify statistically similar midfielders from other national teams.
5. Compare their per-90-minute performance indicators.
6. Investigate the quality of scoring opportunities using the xG model.
7. Generate and download a scouting report.

---

## Installation

### Prerequisites

- Python 3.12 recommended.
- Git.
- Internet connection for the initial data download.
- A modern web browser.

### Clone the Repository

```bash
git clone https://github.com/marselaneziraj/scoutiq-football-analytics.git
cd scoutiq-football-analytics
```

### Windows — Quick Start

Run the following command in PowerShell.

```powershell
.\START_WINDOWS.bat
```

The launcher automatically creates a virtual environment, installs the required dependencies and starts the Streamlit application.

If Streamlit requests an email address during the first launch, press Enter to skip it.

### Windows — Manual Installation

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

### Linux and macOS

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

### Launch the Dashboard

Open the following address in your browser.

http://localhost:8501

On the first launch, select **Download & train**.

The application will automatically:

1. Download the competition and match events.
2. Process and clean the event records.
3. Calculate player playing time and performance statistics.
4. Engineer predictive features.
5. Train and evaluate the machine learning models.
6. Create the local SQLite database.
7. Load the interactive dashboard.

The initial football data download requires approximately 153 MiB. Subsequent launches use the locally stored database.

No API keys or paid services are required.

---

## Project Structure

| File or directory | Description |
|---|---|
| `app.py` | Main Streamlit application and dashboard navigation |
| `collect.py` | Automated football data collection and caching |
| `football.py` | Event processing, playing time and feature extraction |
| `build.py` | Data pipeline and SQLite database generation |
| `models.py` | Machine learning, clustering and similarity algorithms |
| `visuals.py` | Interactive charts and football pitch visualizations |
| `reports.py` | Automated scouting report generation |
| `assets/` | Dashboard preview and attribution assets |
| `tests/` | Automated tests |
| `.github/workflows/` | Continuous integration configuration |
| `.streamlit/` | Dashboard theme and application configuration |
| `requirements.txt` | Python dependencies |
| `START_WINDOWS.bat` | Windows setup and application launcher |
| `METHODS.md` | Detailed analytical methodology |
| `.gitignore` | Exclusion of local data and environment files |

---

## Reproducibility and Testing

The project includes automated tests covering:

- Shot geometry calculations.
- Playing-time estimation.
- Substitutions and player dismissals.
- Penalty shootout exclusion.
- Per-90-minute normalization.
- Position-specific player comparison.
- Match-level cross-validation.
- SHAP contribution consistency.
- Database reconciliation.
- Dashboard page functionality.

### Run the Tests

With the virtual environment activated, execute:

```bash
python -m pip install pytest
python -m pytest -q
```

All six tests passed during local validation with the complete tournament database.

Database-dependent tests are skipped when the local database has not yet been generated.

### Explore Available Competitions

```bash
python build.py --catalog
```

### Rebuild the UEFA Euro 2024 Dataset

```bash
python build.py --competition 55 --season 282
```

The default configuration has been validated using UEFA Euro 2024. Additional competitions require compatible event structures and sufficient observations for model training.

For a detailed explanation of the analytical methods, see [METHODS.md](METHODS.md).

---

## Limitations

The current implementation has several limitations.

- The primary analysis is based on a single international tournament.
- Playing time is estimated from recorded match events.
- Short observation periods can influence player rankings.
- Team strength, possession and opponent quality are not fully adjusted.
- Event-level data provides limited information about off-ball movement.
- Player similarity does not guarantee tactical compatibility.
- The xG models require additional validation across seasons and competitions.
- Position-specific index weights are based on transparent analytical choices.

The platform is designed to support football analysis and human scouting judgement.

---

## Future Development

- [ ] Extend the analysis across multiple seasons and competitions.
- [ ] Introduce possession-adjusted defensive metrics.
- [ ] Develop expected assists (xA) models.
- [ ] Implement Expected Threat (xT) analysis.
- [ ] Incorporate StatsBomb 360 spatial information.
- [ ] Explore temporal validation strategies.
- [ ] Introduce uncertainty estimates for player performance.
- [ ] Develop tactical-fit recommendations.
- [ ] Support customizable recruitment criteria.
- [ ] Explore cloud deployment for interactive demonstrations.

---

## Professional Motivation

My experience as a Statistics & Database Intern at the Albanian Football Association (FSHF) and as a Match Operations Coordinator at UEFA introduced me to the importance of accurate information, structured data and analytical thinking in football.

Through my MSc studies in Data Science and Artificial Intelligence, I wanted to explore how machine learning and statistical modelling could contribute to football performance analysis and player recruitment.

ScoutIQ brings these interests together in an independent project that combines my academic background in data science with my professional experience in football.

This project was developed independently using publicly available data. Neither FSHF nor UEFA provided private data, commissioned the project or endorsed its findings.

---

## Data Attribution

Football data is provided by StatsBomb Open Data.

<a href="https://github.com/hudl/open-data">
  <img src="assets/statsbomb.png" alt="StatsBomb" width="220">
</a>

- [StatsBomb Open Data Repository](https://github.com/hudl/open-data)
- [StatsBomb Public Data User Agreement](https://github.com/hudl/open-data/blob/master/LICENSE.pdf)
- [StatsBomb Resource Centre](https://statsbomb.com/resource-centre/)

This project is intended for educational and non-commercial research purposes.

All rights to StatsBomb data and branding remain with their respective owners. The original event records and generated local database are excluded from this repository.

Users should review and comply with the applicable StatsBomb data usage and publication requirements.

---

## Author

**Marsela Neziraj**

MSc in Data Science and Artificial Intelligence  
University of Tirana

Research interests include machine learning, explainable artificial intelligence, sports analytics and data-driven decision-making.

[![GitHub](https://img.shields.io/badge/GitHub-marselaneziraj-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/marselaneziraj)

---

<div align="center">

**ScoutIQ | Football Analytics & Explainable Machine Learning**

Developed by Marsela Neziraj · 2026

</div>