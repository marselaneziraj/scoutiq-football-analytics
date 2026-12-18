### What counts as evidence

ScoutIQ uses public [StatsBomb Open Data](https://github.com/hudl/open-data) only. Marsela Neziraj’s experience as a Statistics & Database Intern at FSHF and a Match Operations Coordinator at UEFA motivated the questions about match records and player evaluation. Neither organization supplied private data, commissioned this work or endorsed it. This is independent, non-commercial portfolio research.

### Exposure and roles

The loader uses periods 1–4, including stoppage and extra time. Summing period-relative timestamps at each period end avoids counting half-time breaks. Starting XIs open player intervals. Substitutions, tactical lineups, dismissals and permanent departures update them. Replacements inherit the departing role until a tactical update. Brief absences, unreported changes and event timing can affect the estimates. Numerical rates are counts × 90 / estimated minutes. Team summaries include everyone.

The role with the most elapsed time defines each player's cohort. All that player's actions, including time spent in other roles, count toward the profile. Full-backs include wing-backs. Wide attackers include wide midfielders. The slider filters players before comparison. A percentile equals 100 × (average rank − 0.5) / cohort size. Ties share the midpoint. A one-player cohort always scores 50. Higher activity need not imply better execution.

### Role index

Each index averages the percentiles of the listed measures with equal weights. These are transparent scouting choices, not learned estimates of player value.

| Role | Measures per 90 |
|---|---|
| Keeper | Shot saves, completed and forward passes |
| Centre-back | Recoveries, completed and forward passes, pressures |
| Full-back | Recoveries, forward passes, shot assists, forward carries |
| Midfielder | Completed and forward passes, shot assists, recoveries, pressures |
| Wide attacker | Shot assists, forward carries, xG, shots |
| Forward | xG, shots, shot assists, pressures |

A completed pass has no recorded pass outcome. Forward passes require completion and at least 10 units gained along the attacking axis. Carries require 5. These are simple progression proxies on a 120 × 80 grid. Shot assists include goal assists. Recoveries exclude recorded failures. Shot saves count the goalkeeper event type “Shot Saved”. Keeper activity is especially dependent on opponent volume. A heatmap counts located events, including overlapping event types. Pass links show completed passes between players who each completed at least one pass in the match. Locations represent average origins across the full match, including substitutions.

### Expected goals

The target is a Shot event ending in Goal. Own-goal events and penalty shootouts are excluded. In-match penalties remain. The feature allowlist contains distance to (120, 40), opening angle between posts (120, 36) and (120, 44), pressure, first-time indicator, body part, shot situation and play pattern at contact. Neither provider xG, endpoint, outcome, assist outcome, goalkeeper response nor player identity enters the model. A contact-time estimate is different from a forecast before a chance develops.

Up to five GroupKFold splits hold out entire matches. Each training fold fits its own standardization, categorical encoding and classifiers. Unknown categories produce zero indicators. Each shot receives one held-out forecast. Logistic regression is the reporting model. The forest and boosted trees provide nonlinear benchmarks. The reference assigns each held-out shot the corresponding training goal rate.

Brier score is mean squared probability error. Log loss penalizes confident mistakes. ROC-AUC measures ranking. Calibration curves compare mean probability with observed frequency in ten roughly equal-sized groups. These diagnostics evaluate calibration without post-hoc recalibration. TreeSHAP uses XGBoost's native exact contributions for the held-out model. Summing encoded levels restores each category's contribution. Applying the sigmoid to the baseline plus contributions recovers the boosted probability. These explanations apply only to XGBoost.

### Similarity and styles

Cosine similarity compares vectors of role percentiles. Outfield vectors contain completed passes, forward passes, shot assists, forward carries, pressures, recoveries, shots and xG. Keepers use their three index metrics. Similarity rewards proportional patterns and can remain high when magnitudes differ. The closest metrics have the smallest absolute percentile differences. Review per-90 values before acting.

K-Means uses the eight standardized outfield rates, up to five clusters, 20 initializations and seed 23. Five is an exploratory choice. PCA projects the same standardized data into two dimensions for display only. Cluster numbers can change when filters change. Use the cluster averages to interpret them. Keepers are excluded from clustering.

### Limits and responsible use

A short tournament offers few goals and uneven minutes. Results are descriptive and have no independent future-season validation. Possession, score state, tactics, team strength and opponent quality are not adjusted. Examine video, sample sizes, additional seasons and off-ball evidence before drawing recruitment conclusions. The platform does not estimate transfer value or fitness.

Credit StatsBomb and include its official logo with published analysis. Do not redistribute the records or database. Review the [public data agreement](https://github.com/hudl/open-data/blob/master/LICENSE.pdf) before publication.
