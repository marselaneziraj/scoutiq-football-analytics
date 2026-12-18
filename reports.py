"""Portable analysis only. Embed attribution so it travels with the report."""

from base64 import b64encode
from html import escape

from collect import LOGO
from models import WEIGHTS

LABELS = dict(
    completed="Completed passes",
    progressive="Forward passes ≥10",
    chances="Shot assists",
    carries="Forward carries ≥5",
    pressures="Pressures",
    recoveries="Recoveries",
    shots="Shots",
    xG="Expected goals",
    saves="Shot saves",
)


def evidence(player):
    keys = WEIGHTS[player.role]
    return sorted(
        [(LABELS[k], player[k], player[k + "_pct"]) for k in keys],
        key=lambda item: -item[2],
    )


def narrative(p):
    best, *_, low = evidence(p)
    return [
        f"{best[0]} ranks highest within this profile at {best[1]:.2f} per 90 (percentile {best[2]:.0f} among {int(p.peers)} eligible players in this role).",
        f"Review {low[0].lower()} on video. The rate is {low[1]:.2f} per 90 (percentile {low[2]:.0f}). Check how formation, possession and opponents shaped opportunities.",
        "Small sample. Extend the observation window before shortlisting."
        if p.minutes < 450 or p.peers < 15
        else "Cross-check against another competition and review off-ball movement before shortlisting.",
    ]


def report(p, competition, minimum):
    logo = b64encode(LOGO.read_bytes()).decode()
    rows = "".join(
        f"<tr><td>{k}</td><td>{v:.2f}</td><td>{pct:.1f}</td></tr>"
        for k, v, pct in evidence(p)
    )
    notes = "".join(f"<p>{escape(line)}</p>" for line in narrative(p))
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>ScoutIQ | {escape(p["name"])}</title>
    <style>body{{font:16px/1.55 system-ui;color:#102436;max-width:740px;margin:5% auto;padding:20px}}
    header{{border-top:6px solid #139a81;color:#12715f;padding-top:20px;letter-spacing:3px}}
    table{{border-collapse:collapse;width:100%;text-align:left}}td,th{{padding:9px;border-bottom:1px solid #cad9da}}
    footer{{margin-top:32px;font-size:13px}}img{{display:block;margin:14px 0}}</style>
    <header>SCOUTIQ / PLAYER REVIEW</header><h1>{escape(p["name"])}</h1>
    {escape(competition)} · {escape(p.team)} · {p.role} · {p.minutes:.0f} minutes
    <h2>Role index {p.score:.1f} / 100</h2>
    Mean of the percentiles below. Minimum {minimum} minutes. Activity depends on tactical context.
    <table><tr><th>Metric</th><th>Per 90</th><th>Percentile</th></tr>{rows}</table>
    {notes}<footer>Distances use a 120 × 80 grid. ScoutIQ xG uses cross-fitted logistic regression.
    Independent research by Marsela Neziraj. Data source: StatsBomb Open Data.
    <img width="195" alt="StatsBomb" src="data:image/png;base64,{logo}"></footer></html>"""
