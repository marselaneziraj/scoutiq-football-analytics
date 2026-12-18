import numpy as np
import pandas as pd

from football import geometry, parse, role
from models import CAT, NUM, STYLES, fit_shots, profiles, similar


def test_geometry():
    assert geometry(108, 40)[0] == 12
    assert geometry(108, 40)[1] > geometry(108, 50)[1]
    assert geometry(106, 33) == geometry(106, 47)
    assert role(1) == "Keeper" and role(21) == "Wide attacker"


def test_minutes_and_shootout():
    def event(period, time, kind, **kwargs):
        return dict(
            period=period,
            timestamp=time,
            type={"name": kind},
            team={"name": "A"},
            **kwargs,
        )

    a, b = dict(id=1, name="A"), dict(id=2, name="B")
    events = [
        event(
            1,
            "00:00:00",
            "Starting XI",
            tactics={"lineup": [dict(player=a, position={"id": 4})]},
        ),
        event(1, "00:47:00", "Half End"),
        event(
            2,
            "00:00:00",
            "Substitution",
            player=a,
            position={"id": 4},
            substitution={"replacement": b},
        ),
        event(
            2, "00:38:00", "Bad Behaviour", player=b, bad_behaviour={"card": {"id": 5}}
        ),
        event(2, "00:49:00", "Half End"),
        event(5, "00:01:00", "Shot", player=a, location=[108, 40]),
    ]
    events_out, apps = parse(1, events)
    assert events_out == []
    assert [p["minutes"] for p in apps] == [47, 38]


def test_rates_and_matching():
    rows = [
        dict(
            pid=i,
            minutes=m,
            role=role(r),
            **{k: i for k in STYLES + ["goal", "saves", "passes"]},
        )
        for i, m, r in [(1, 90, 2), (2, 180, 6), (3, 100, 1), (4, 5, 6)]
    ]
    p, _ = profiles(pd.DataFrame(rows).set_index("pid", drop=False), 60)
    assert p.at[1, "shots"] == p.at[2, "shots"] == 1
    assert p.at[1, "score"] == 50
    assert list(similar(p, 1).index) == [2]


def test_model_contract():
    assert set(NUM + CAT) == {
        "distance",
        "angle",
        "pressure",
        "first_time",
        "body",
        "situation",
        "pattern",
    }
    d = pd.DataFrame(
        [
            dict(
                mid=i,
                goal=int(j == 0),
                distance=j + 5,
                angle=45 - j,
                pressure=j % 2,
                first_time=0,
                body="Head",
                situation="Open Play",
                pattern="Regular Play",
            )
            for i in range(6)
            for j in range(10)
        ]
    )
    pred, metrics = fit_shots(d)
    assert pred.groupby("mid").fold.nunique().max() == 1
    assert len(metrics) == 4
    logit = pred.bias + pred.filter(regex="^sh_").sum(axis=1)
    np.testing.assert_allclose(pred.XGBoost, 1 / (1 + np.exp(-logit)), atol=1e-5)
