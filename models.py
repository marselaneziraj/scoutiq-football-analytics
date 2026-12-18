"""Cross-fitted probabilities, exact TreeSHAP and role-relative scouting."""

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from threadpoolctl import threadpool_limits

NUM = ["distance", "angle", "pressure", "first_time"]
CAT = ["body", "situation", "pattern"]
PRIMARY = "Logistic"
STYLES = [
    "completed",
    "progressive",
    "chances",
    "carries",
    "pressures",
    "recoveries",
    "shots",
    "xG",
]
WEIGHTS = {
    "Keeper": ["saves", "completed", "progressive"],
    "Centre-back": ["recoveries", "completed", "progressive", "pressures"],
    "Full-back": ["recoveries", "progressive", "chances", "carries"],
    "Midfielder": ["completed", "progressive", "chances", "recoveries", "pressures"],
    "Wide attacker": ["chances", "carries", "xG", "shots"],
    "Forward": ["xG", "shots", "chances", "pressures"],
}


def fit_shots(shots):
    s = shots.reset_index(drop=True).copy()
    y = s.goal
    groups = s.mid
    if groups.nunique() < 3 or groups[y == 1].nunique() < 2:
        raise ValueError(
            "Need at least three matches with shots and goals in at least two matches. Increase the limit."
        )
    estimators = {
        PRIMARY: LogisticRegression(C=0.5, max_iter=1000),
        "Forest": RandomForestClassifier(
            n_estimators=200, min_samples_leaf=12, random_state=23, n_jobs=2
        ),
        "XGBoost": xgb.XGBClassifier(
            n_estimators=90,
            max_depth=3,
            learning_rate=0.05,
            min_child_weight=4,
            random_state=23,
            n_jobs=2,
        ),
    }
    for fold, (tr, te) in enumerate(
        GroupKFold(min(5, groups.nunique())).split(s, y, groups), 1
    ):
        if y.iloc[tr].nunique() != 2:
            raise ValueError("Insufficient training goals. Add matches.")
        transform = ColumnTransformer(
            [
                ("num", StandardScaler(), NUM),
                (
                    "cat",
                    OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                    CAT,
                ),
            ]
        )
        train = transform.fit_transform(s.iloc[tr][NUM + CAT])
        test = transform.transform(s.iloc[te][NUM + CAT])
        s.loc[te, "fold"] = fold
        s.loc[te, "Base rate"] = y.iloc[tr].mean()
        for key, model in estimators.items():
            model.fit(train, y.iloc[tr])
            s.loc[te, key] = model.predict_proba(test)[:, 1]
        # XGBoost's built-in exact TreeSHAP, summed across one-hot levels.
        values = (
            estimators["XGBoost"]
            .get_booster()
            .predict(xgb.DMatrix(test), pred_contribs=True)
        )
        np.testing.assert_allclose(
            1 / (1 + np.exp(-values.sum(axis=1))), s.loc[te, "XGBoost"], atol=1e-5
        )
        s.loc[te, "bias"] = values[:, -1]
        for i, key in enumerate(NUM):
            s.loc[te, "sh_" + key] = values[:, i]
        start = len(NUM)
        for key, levels in zip(CAT, transform.named_transformers_["cat"].categories_):
            end = start + len(levels)
            s.loc[te, "sh_" + key] = values[:, start:end].sum(axis=1)
            start = end
    scores = []
    for k in ["Base rate", *estimators]:
        scores.append(
            dict(
                model=k,
                Brier=brier_score_loss(y, s[k]),
                LogLoss=log_loss(y, s[k]),
                AUC=roc_auc_score(y, s[k]),
            )
        )
    return s, pd.DataFrame(scores)


def profiles(players, minimum):
    p = players[players.minutes >= minimum].copy()
    for col in STYLES + ["saves", "goal", "passes"]:
        p[col] = 90 * p[col] / p.minutes
    for col in STYLES + ["saves"]:
        g = p.groupby("role")[col]
        p[col + "_pct"] = 100 * (g.rank() - 0.5) / g.transform("size")
    p["score"] = np.nan
    for role, metrics in WEIGHTS.items():
        mask = p.role == role
        p.loc[mask, "score"] = p.loc[mask, [m + "_pct" for m in metrics]].mean(axis=1)
    p["peers"] = p.groupby("role").pid.transform("size")
    p["cluster"] = "Keeper"
    p["PC1"] = p["PC2"] = np.nan
    field = p.role != "Keeper"
    variance = 0
    if field.sum() >= 3:
        z = StandardScaler().fit_transform(p.loc[field, STYLES])
        with threadpool_limits(limits=1):
            km = KMeans(
                n_clusters=min(5, len(np.unique(z, axis=0))), random_state=23, n_init=20
            ).fit(z)
            p.loc[field, "cluster"] = ["Style " + str(n + 1) for n in km.labels_]
            pc = PCA(2)
            p.loc[field, ["PC1", "PC2"]] = pc.fit_transform(z)
            variance = pc.explained_variance_ratio_.sum()
    else:
        p.loc[field, "cluster"] = "Unclassified"
    return p, variance


def similar(p, pid):
    target = p.loc[pid]
    peers = p[p.role == target.role].copy()
    metrics = WEIGHTS["Keeper"] if target.role == "Keeper" else STYLES
    cols = [m + "_pct" for m in metrics]
    peers["cosine"] = cosine_similarity(peers[cols], peers.loc[[pid], cols]).ravel()
    peers["closest metrics"] = (
        peers[cols]
        .sub(target[cols].astype(float))
        .abs()
        .apply(lambda r: ", ".join(k[:-4] for k in r.nsmallest(2).index), axis=1)
    )
    return peers.drop(pid).sort_values("cosine", ascending=False)
