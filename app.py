import sqlite3
from contextlib import closing

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from build import DB, build
from collect import LOGO, ROOT
from models import CAT, NUM, PRIMARY, STYLES, profiles, similar
from reports import LABELS, evidence, narrative, report
from visuals import BLUE, GOLD, MINT, calibration, finish, heatmap, network, shotmap

st.set_page_config(
    page_title="ScoutIQ • Football intelligence", page_icon="⚽", layout="wide"
)
st.markdown(
    """<style>
.block-container {padding-top:2.7rem;max-width:1500px}
[data-testid="stMetric"]{background:linear-gradient(120deg,#14293a,#102030);border:1px solid #23394a;padding:16px;border-radius:14px}
[data-testid="stMetricValue"]{font-weight:650;letter-spacing:-1px}
[data-testid="stSidebar"]{border-right:1px solid #273947}
h1,h2,h3{letter-spacing:-.035em}
.eyebrow{color:#56e6b5;font-size:.74rem;font-weight:700;letter-spacing:.17em;margin-top:10px}
.brand{font-size:34px;font-weight:800;letter-spacing:-1.6px}
</style>""",
    unsafe_allow_html=True,
)
pages = [
    "Overview",
    "Player Analytics",
    "Team Analytics",
    "Expected Goals",
    "Player Comparison",
    "Similar Player Finder",
    "Scouting Reports",
    "Methodology",
]
st.sidebar.markdown(
    '<div class="brand">Scout<span style="color:#56e6b5">IQ</span></div>',
    unsafe_allow_html=True,
)
st.sidebar.caption("FOOTBALL INTELLIGENCE  /  01")
st.sidebar.caption(
    "Data source · [StatsBomb Open Data](https://github.com/hudl/open-data)"
)
if not DB.exists() or DB.stat().st_size == 0:
    st.title("Build your scouting workspace")
    st.write(
        "Load UEFA Euro 2024 from StatsBomb Open Data. The first run downloads roughly 153 MiB and trains three models. Subsequent runs use local SQLite."
    )
    st.markdown(
        "Review the [data agreement](https://github.com/hudl/open-data/blob/master/LICENSE.pdf) and [register interest](https://statsbomb.com/resource-centre/) as requested by StatsBomb. For non-commercial research only."
    )
    if st.button("Download & train", type="primary"):
        try:
            with st.spinner("Collecting matches and validating models…"):
                build()
        except Exception as error:
            st.error(str(error))
        else:
            st.rerun()
    st.stop()


@st.cache_data
def query(version, sql, args):
    with closing(sqlite3.connect(DB)) as con:
        return pd.read_sql_query(sql, con, params=args)


def read(sql, *args):
    return query(DB.stat().st_mtime_ns, sql, args)


def chart(fig):
    st.plotly_chart(
        fig,
        width="stretch",
        theme=None,
        config={"displaylogo": False, "displayModeBar": False},
    )


def cards(items):
    for col, (label, value) in zip(st.columns(len(items)), items):
        col.metric(label, value)


def table(df):
    st.dataframe(df.reset_index(drop=True).round(3), hide_index=True, width="stretch")


def shots_map(s, model=PRIMARY):
    if s.empty:
        st.info("No shots in this selection.")
    else:
        chart(shotmap(s, model))
        st.caption(
            "Attacking →   •   Blue indicates a missed, blocked or saved shot. Gold indicates a goal. Larger marks indicate higher xG."
        )


def select_player(pool, label="Player", default=None):
    ids = pool.sort_values("name").index.tolist()
    if not ids:
        st.info("No eligible players. Lower the minutes threshold.")
        st.stop()
    return st.selectbox(
        label,
        ids,
        index=ids.index(default) if default in ids else 0,
        format_func=lambda i: f"{pool.at[i, 'name']}  ·  {pool.at[i, 'team']}",
    )


def bars(row):
    data = evidence(row)[::-1]
    fig = go.Figure(
        go.Bar(
            x=[v[2] for v in data],
            y=[v[0] for v in data],
            orientation="h",
            marker_color=MINT,
            text=[f"{v[1]:.2f} / 90" for v in data],
            customdata=[v[2] for v in data],
            hovertemplate="%{y} · percentile %{x:.1f}<extra></extra>",
        )
    )
    fig.update_xaxes(range=[0, 100], title="Role percentile")
    chart(finish(fig, 285))


f = read("SELECT * FROM fixtures")
s = read("SELECT * FROM shots")
raw = read("SELECT * FROM players").set_index("pid", drop=False)
competition = f.competition.iloc[0]
page = st.sidebar.radio("Workspace", pages, label_visibility="collapsed")
minimum = st.sidebar.slider(
    "Minimum player minutes",
    1,
    max(2, int(raw.minutes.max())),
    min(180, int(raw.minutes.max())),
    step=1,
)
p, var = profiles(raw, minimum)
st.sidebar.caption(
    f"{len(p)} eligible players · Team and xG totals include all minutes."
)
st.sidebar.divider()
st.sidebar.caption("Marsela Neziraj  /  Independent research")
st.markdown(
    '<div class="eyebrow">SCOUTIQ  /  RESEARCH WORKSPACE</div>', unsafe_allow_html=True
)
st.title(page)
st.caption(
    f"{competition}    /    {len(f)} matches    /    {f.date.min()} — {f.date.max()}"
)
teams = sorted(raw.team.unique())
default_team = "Albania" if "Albania" in teams else teams[0]
default_id = p[p.team == default_team].sort_values("minutes", ascending=False).index
default_id = default_id[0] if len(default_id) else None

if page == "Overview":
    cards(
        [
            ("Teams", len(teams)),
            ("Players", len(raw)),
            ("Shots", f"{len(s):,}"),
            ("ScoutIQ xG", f"{s[PRIMARY].sum():.1f}"),
        ]
    )
    left, right = st.columns([1.4, 1])
    with left:
        st.subheader("Chance creation")
        counts = pd.concat([f.home, f.away]).value_counts()
        scores = (
            s.groupby("team")[PRIMARY]
            .sum()
            .reindex(counts.index, fill_value=0)
            .div(counts)
            .sort_values()
            .tail(10)
        )
        fig = go.Figure(
            go.Bar(
                x=scores,
                y=scores.index,
                orientation="h",
                marker_color=[
                    MINT if i >= 7 else "#46778d" for i in range(len(scores))
                ],
                text=scores.round(2),
            )
        )
        fig.update_xaxes(title="Expected goals per match")
        chart(finish(fig, 400))
    with right:
        st.subheader("Squad watch")
        t = st.selectbox("Team", teams, index=teams.index(default_team))
        table(
            p[p.team == t]
            .sort_values("score", ascending=False)[["name", "role", "score"]]
            .head(8)
        )
        st.caption(
            "The role index averages selected activity percentiles. Use the reports to interpret each score."
        )
    st.subheader("Playing styles")
    q = p.dropna(subset=["PC1"])
    if len(q):
        chart(
            finish(
                px.scatter(
                    q,
                    x="PC1",
                    y="PC2",
                    color="cluster",
                    hover_name="name",
                    hover_data=["team", "role", "minutes"],
                    opacity=0.8,
                ),
                430,
            )
        )
        st.caption(
            f"PCA retains {var:.1%} of standardized outfield variance. Each point represents one player. Cluster numbers are arbitrary."
        )
        table(q.groupby("cluster")[STYLES].mean().rename(columns=LABELS).reset_index())
    else:
        st.info("Lower the minutes threshold for clustering.")
elif page == "Team Analytics":
    t = st.selectbox("Team", teams, index=teams.index(default_team))
    games = f[(f.home == t) | (f.away == t)].set_index("mid")
    a = s[s.mid.isin(games.index)]
    own = a[a.team == t]
    cards(
        [
            ("Matches", len(games)),
            ("Shots", len(own)),
            ("xG for", f"{own[PRIMARY].sum():.2f}"),
            ("xG against", f"{a[a.team != t][PRIMARY].sum():.2f}"),
        ]
    )
    mid = st.selectbox(
        "Match",
        games.index.tolist(),
        format_func=lambda i: (
            f"{games.at[i, 'date']}  ·  {games.at[i, 'home']} vs {games.at[i, 'away']}"
        ),
    )
    e = read("SELECT * FROM events WHERE mid=? AND team=?", int(mid), t)
    left, right = st.columns(2)
    with left:
        st.subheader("Passing network")
        threshold = st.slider("Minimum completions per direction", 1, 20, 4)
        chart(network(e, threshold))
        st.caption(
            "Node size reflects completed passes at mean pass origin. Hover over links for direction and volume. Substitutes included."
        )
    with right:
        st.subheader("Match shot map")
        a = own[own.mid == mid]
        st.write(f"{len(a)} shots · {a[PRIMARY].sum():.2f} xG")
        shots_map(a)
    table(
        e.groupby("name")[
            ["completed", "progressive", "chances", "recoveries", "pressures", "xG"]
        ]
        .sum()
        .sort_values("completed", ascending=False)
        .reset_index()
    )
elif page == "Expected Goals":
    st.subheader("Out-of-match validation")
    l, r = st.columns(2)
    with l:
        table(read("SELECT * FROM scores"))
        st.write(
            f"{len(s):,} attempts · {s.goal.sum()} shot goals · {s.goal.mean():.1%} conversion"
        )
        st.caption(
            "Lower Brier and log loss are better. Higher ROC-AUC indicates better ranking. Base rate uses the training fold. The dotted line represents perfect calibration. Zoomed axes show the low-probability region."
        )
    with r:
        chart(calibration(s))
    t = st.selectbox("Attacking team", teams, index=teams.index(default_team))
    model = st.radio(
        "Shot probability", ["Logistic", "Forest", "XGBoost"], horizontal=True
    )
    a = s[s.team == t]
    shots_map(a, model)
    if len(a):
        st.subheader("Explain one XGBoost estimate")
        idx = st.selectbox(
            "Shot",
            a.index.tolist(),
            format_func=lambda i: (
                f"{a.at[i, 'name']} · match {a.at[i, 'mid']} · {a.at[i, 'minute']}′ · event {a.at[i, 'idx']}"
            ),
        )
        shot = a.loc[idx]
        cards(
            [
                ("Distance", f"{shot.distance:.1f}"),
                ("Angle", f"{shot.angle:.1f}°"),
                ("XGBoost xG", f"{shot.XGBoost:.3f}"),
                ("Outcome", "Goal" if shot.goal else "No goal"),
            ]
        )
        st.write(
            f"{shot.body} · {shot.situation} · {shot.pattern} · Pressure {bool(shot.pressure)} · First time {bool(shot.first_time)}"
        )
        vals = pd.Series({k: shot["sh_" + k] for k in NUM + CAT}).sort_values()
        chart(
            finish(
                go.Figure(
                    go.Bar(
                        x=vals,
                        y=vals.index,
                        orientation="h",
                        marker_color=[MINT if v > 0 else GOLD for v in vals],
                    )
                ),
                280,
            )
        )
        st.caption(
            f"TreeSHAP contributions in log-odds. Baseline {shot.bias:.3f} plus contributions equals {shot.bias + vals.sum():.3f}. Green increases the estimate. Values explain model behavior, not causality."
        )
elif page == "Methodology":
    st.markdown((ROOT / "METHODS.md").read_text(encoding="utf8"))
else:
    pid = select_player(p, default=default_id)
    player = p.loc[pid]
    cards(
        [
            ("Role", player.role),
            ("Minutes", f"{player.minutes:.0f}"),
            ("Role index", f"{player.score:.1f}"),
            ("Role cohort", int(player.peers)),
        ]
    )
    if player.peers < 15 or player.minutes < 450:
        st.caption("Limited sample · Interpret role rankings cautiously.")
    if page == "Player Analytics":
        st.subheader("Role profile")
        bars(player)
        st.caption(f"Playing style · {player.cluster}")
        l, r = st.columns(2)
        with l:
            st.subheader("Event heatmap")
            e = read("SELECT * FROM events WHERE pid=?", int(pid))
            kind = st.selectbox(
                "Event type", ["All located actions"] + sorted(e.kind.unique())
            )
            chart(heatmap(e if kind == "All located actions" else e[e.kind == kind]))
            st.caption(
                "Recorded event origins, attacking →. This is not tracking data."
            )
        with r:
            st.subheader("Shot locations")
            shots_map(s[s.pid == pid])
        table(p.loc[[pid], list(LABELS)].rename(columns=LABELS))
        st.caption("All counting metrics per 90 minutes.")
    elif page == "Player Comparison":
        same = st.checkbox("Same role only", True)
        other = select_player(
            (p[p.role == player.role] if same else p).drop(pid), "Compare with"
        )
        keys = list(LABELS)
        fig = go.Figure()
        for i, c in [(pid, MINT), (other, BLUE)]:
            fig.add_bar(
                y=list(LABELS.values()),
                x=[p.at[i, k + "_pct"] for k in keys],
                orientation="h",
                name=p.at[i, "name"],
                marker_color=c,
            )
        fig.update_layout(barmode="group")
        fig.update_xaxes(range=[0, 100], title="Percentile in each player’s own role")
        chart(finish(fig, 550))
        table(
            p.loc[[pid, other], ["name", "role", "minutes"] + keys].rename(
                columns=LABELS
            )
        )
        st.caption("Raw rates per 90. Tied zero values can have a middle percentile.")
    elif page == "Similar Player Finder":
        st.subheader("Closest role profiles")
        peers = similar(p, pid)
        if st.checkbox("Other teams only", True):
            peers = peers[peers.team != player.team]
        table(
            peers[
                ["name", "team", "minutes", "cosine", "closest metrics", "cluster"]
            ].head(10)
        )
        st.caption(
            "Cosine similarity of activity percentiles. A score near 1 indicates similar proportions. Review volume and context separately."
        )
        if peers.empty:
            st.info("Expand the cohort or allow teammates.")
    else:
        st.subheader(player["name"] + "  /  " + player.team)
        bars(player)
        for line in narrative(player):
            st.write(line)
        st.download_button(
            "Download printable report",
            report(player, competition, minimum),
            file_name=f"ScoutIQ-{pid}.html",
            mime="text/html",
            type="primary",
        )
        st.caption("Open the downloaded file in a browser to print or save as PDF.")
st.divider()
st.caption(
    "Source · StatsBomb Open Data   /   Independent research by Marsela Neziraj"
)