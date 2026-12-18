"""Event parsing and estimated exposure in elapsed period time."""

import math
from collections import Counter, defaultdict


def role(i):
    if i == 1:
        return "Keeper"
    if i in [2, 6, 7, 8]:
        return "Full-back"
    if i in [3, 4, 5]:
        return "Centre-back"
    if i in [12, 16, 17, 21]:
        return "Wide attacker"
    return "Midfielder" if i <= 20 else "Forward"


def seconds(event):
    h, m, s = map(float, event["timestamp"].split(":"))
    return h * 3600 + m * 60 + s


def geometry(x, y):
    dx = 120 - x
    dy = y - 40
    return math.hypot(dx, dy), math.degrees(math.atan2(8 * dx, dx * dx + dy * dy - 16))


def parse(mid, events):
    events = [e for e in events if e["period"] <= 4]
    durations = Counter()
    for e in events:
        p = e["period"]
        durations[p] = max(durations[p], seconds(e))
    active = {}
    exposure = defaultdict(Counter)
    names = {}
    rows = []

    def close(pid, t):
        if pid in active:
            start, pos = active.pop(pid)
            exposure[pid][pos] += max(0, t - start) / 60

    for e in events:
        t = sum(durations[i] for i in range(1, e["period"])) + seconds(e)
        kind = e["type"]["name"]
        team = e["team"]["name"]
        for slot in e.get("tactics", {}).get("lineup", []):
            who = slot["player"]["id"]
            names[who] = (team, slot["player"]["name"])
            close(who, t)
            active[who] = (t, role(slot["position"]["id"]))
        if "player" not in e:
            continue
        pid = e["player"]["id"]
        pos = role(e.get("position", {}).get("id", 13))
        if kind == "Substitution":
            close(pid, t)
            sub = e["substitution"]["replacement"]
            names[sub["id"]] = (team, sub["name"])
            active[sub["id"]] = (t, pos)
        if any(
            e.get(key, {}).get("card", {}).get("id") in (5, 6)
            for key in ("bad_behaviour", "foul_committed")
        ) or e.get("player_off", {}).get("permanent"):
            close(pid, t)
        if "location" not in e:
            continue
        x, y = e["location"][:2]
        a = e.get("pass", {})
        shot = e.get("shot", {})
        complete = int(kind == "Pass" and "outcome" not in a)
        distance, angle = geometry(x, y)
        rows.append(
            dict(
                mid=mid,
                idx=e["index"],
                minute=e["minute"],
                team=team,
                pid=pid,
                name=e["player"]["name"],
                kind=kind,
                x=x,
                y=y,
                recipient=a.get("recipient", {}).get("id"),
                completed=complete,
                progressive=int(complete and a["end_location"][0] - x >= 10),
                chances=int(bool(a.get("shot_assist") or a.get("goal_assist"))),
                carries=int(kind == "Carry" and e["carry"]["end_location"][0] - x >= 5),
                recoveries=int(
                    kind == "Ball Recovery"
                    and not e.get("ball_recovery", {}).get("recovery_failure")
                ),
                pressures=int(kind == "Pressure"),
                saves=int(
                    e.get("goalkeeper", {}).get("type", {}).get("name") == "Shot Saved"
                ),
                goal=int(shot.get("outcome", {}).get("name") == "Goal"),
                distance=distance,
                angle=angle,
                body=shot.get("body_part", {}).get("name", "Other"),
                situation=shot.get("type", {}).get("name", "Other"),
                pattern=e["play_pattern"]["name"],
                pressure=int(bool(e.get("under_pressure"))),
                first_time=int(bool(shot.get("first_time"))),
            )
        )
    for pid in list(active):
        close(pid, sum(durations.values()))
    apps = [
        dict(mid=mid, pid=i, team=names[i][0], name=names[i][1], role=r, minutes=m)
        for i, positions in exposure.items()
        for r, m in positions.items()
        if m > 0
    ]
    return rows, apps
