"""Build a replaceable local SQLite snapshot."""

import argparse
import sqlite3
from contextlib import closing
from datetime import datetime, timezone

import pandas as pd

from collect import ROOT, download, fetch
from football import parse
from models import PRIMARY, fit_shots

DB = ROOT / "data/scout.db"
SQL = """
WITH mins AS (
 SELECT pid,team,name,role,sum(minutes) AS duration FROM appearances GROUP BY pid,team,name,role
), ranked AS (
 SELECT *,row_number() OVER(PARTITION BY pid,team ORDER BY duration DESC,role) AS rn,
 sum(duration) OVER(PARTITION BY pid,team) AS minutes FROM mins
), totals AS (
 SELECT pid,team,sum(kind='Pass') passes,sum(completed) completed,sum(progressive) progressive,
 sum(chances) chances,sum(carries) carries,sum(recoveries) recoveries,sum(pressures) pressures,
 sum(saves) saves,sum(kind='Shot') shots,sum(goal) goal,sum(xG) xG
 FROM events GROUP BY pid,team
)
SELECT ranked.pid,ranked.team,ranked.name,role,minutes,passes,completed,progressive,chances,
 carries,recoveries,pressures,saves,shots,goal,xG
 FROM ranked LEFT JOIN totals USING(pid,team) WHERE rn=1
"""


def build(competition=55, season=282, limit=None):
    matches = download(competition, season, limit)
    events, apps, fixtures = [], [], []
    for m in matches:
        mid = m["match_id"]
        rows, minutes = parse(mid, fetch(f"events/{mid}.json"))
        events.extend(rows)
        apps.extend(minutes)
        fixtures.append(
            dict(
                mid=mid,
                date=m["match_date"],
                home=m["home_team"]["home_team_name"],
                away=m["away_team"]["away_team_name"],
                competition=m["competition"]["competition_name"]
                + " "
                + m["season"]["season_name"],
                built=datetime.now(timezone.utc).date().isoformat(),
            )
        )
    e = pd.DataFrame(events)
    shots, scores = fit_shots(e[e.kind == "Shot"])
    e["xG"] = 0.0
    e.loc[e.kind == "Shot", "xG"] = shots[PRIMARY].to_numpy()
    e = e.drop(
        columns=[
            "distance",
            "angle",
            "pressure",
            "first_time",
            "body",
            "pattern",
            "situation",
        ]
    )
    temp = DB.with_suffix(".tmp")
    with closing(sqlite3.connect(temp)) as con:
        for table, df in dict(
            fixtures=pd.DataFrame(fixtures),
            events=e,
            appearances=pd.DataFrame(apps),
            shots=shots,
            scores=scores,
        ).items():
            df.to_sql(table, con, index=False, if_exists="replace")
        players = pd.read_sql_query(SQL, con).fillna(0)
        if players.pid.duplicated().any():
            raise ValueError(
                "Multi-team players detected. Select a single-team-per-player tournament."
            )
        players.to_sql("players", con, index=False, if_exists="replace")
        con.execute("CREATE INDEX player_idx ON events(pid)")
        con.execute("CREATE INDEX match_idx ON events(mid,team)")
        con.commit()
    temp.replace(DB)
    print(
        len(matches),
        "matches",
        len(players),
        "players",
        len(shots),
        "shots",
        shots.goal.sum(),
        "goals",
    )
    print(scores.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--competition", type=int, default=55)
    parser.add_argument("--season", type=int, default=282)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--catalog", action="store_true")
    args = parser.parse_args()
    if args.catalog:
        from statsbombpy import sb

        print(
            sb.competitions(creds={})[
                ["competition_id", "season_id", "competition_name", "season_name"]
            ].to_string(index=False)
        )
    else:
        build(args.competition, args.season, args.limit)
