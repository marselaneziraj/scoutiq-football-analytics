import numpy as np
import plotly.graph_objects as go
from mplsoccer import Pitch
from sklearn.calibration import calibration_curve

MINT = "#56e6b5"
BLUE = "#81adff"
GOLD = "#ffba77"
INK = "#09131f"
LINE = "#34505d"
PALETTE = [MINT, BLUE, GOLD, "#eb92d5", "#a5d8f3"]


def finish(fig, h=365):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=16, b=16, l=10, r=14),
        height=h,
        font=dict(color="#c8d7e5", family="Arial"),
        legend=dict(orientation="h", y=-0.15),
        colorway=PALETTE,
    )
    fig.update_xaxes(gridcolor="#203242")
    fig.update_yaxes(gridcolor="#203242")
    return fig


def pitch():
    fig = finish(go.Figure(), 440)
    fig.update_layout(plot_bgcolor="#0c302f", showlegend=False)
    fig.update_xaxes(range=[-3, 123], visible=False, constrain="domain")
    fig.update_yaxes(
        range=[83, -3], visible=False, scaleanchor="x", scaleratio=1, constrain="domain"
    )
    line = dict(color="#84b6ab", width=1.2)
    for a, b, c, d in [
        (0, 0, 120, 80),
        (0, 18, 18, 62),
        (102, 18, 120, 62),
        (0, 30, 6, 50),
        (114, 30, 120, 50),
        (-2, 36, 0, 44),
        (120, 36, 122, 44),
    ]:
        fig.add_shape(type="rect", x0=a, y0=b, x1=c, y1=d, line=line)
    fig.add_shape(type="line", x0=60, y0=0, x1=60, y1=80, line=line)
    for x, r in [(60, 10), (60, 0.32), (12, 0.32), (108, 0.32)]:
        fig.add_shape(
            type="circle", x0=x - r, x1=x + r, y0=40 - r, y1=40 + r, line=line
        )
    for x, sign in [(12, 1), (108, -1)]:
        a = np.linspace(-np.arccos(0.6), np.arccos(0.6), 45)
        fig.add_trace(
            go.Scatter(
                x=x + sign * 10 * np.cos(a),
                y=40 + 10 * np.sin(a),
                mode="lines",
                line=line,
                hoverinfo="skip",
            )
        )
    return fig


def shotmap(d, model):
    fig = pitch()
    for goal, color, label in [(0, BLUE, "No goal"), (1, GOLD, "Goal")]:
        s = d[d.goal == goal]
        fig.add_trace(
            go.Scatter(
                x=s.x,
                y=s.y,
                mode="markers",
                marker=dict(
                    size=7 + 31 * np.sqrt(s[model]),
                    color=color,
                    opacity=0.82,
                    line=dict(color=INK, width=1),
                ),
                text=s.name,
                customdata=s[["minute", model, "body", "situation"]].values,
                hovertemplate="<b>%{text}</b> · %{customdata[0]}'<br>%{customdata[2]} · %{customdata[3]}<br>xG %{customdata[1]:.3f}<extra>"
                + label
                + "</extra>",
            )
        )
    return fig


def heatmap(d):
    grid = Pitch(pitch_type="statsbomb").bin_statistic(
        d.x.to_numpy(), d.y.to_numpy(), bins=(18, 12)
    )
    fig = pitch()
    fig.add_trace(
        go.Heatmap(
            x=grid["cx"][0],
            y=grid["cy"][:, 0],
            z=grid["statistic"],
            colorscale=["#0c302f", "#136e64", MINT, "#ffcc80"],
            showscale=False,
            hovertemplate="%{z} events<extra></extra>",
        )
    )
    return fig


def network(d, minimum):
    a = d[(d.completed == 1) & d.recipient.notna()].copy()
    nodes = a.groupby("pid").agg(
        x=("x", "mean"), y=("y", "mean"), n=("x", "size"), name=("name", "first")
    )
    edges = a.groupby(["pid", "recipient"]).size().sort_values(ascending=False)
    fig = pitch()
    for (i, j), n in edges.items():
        if n < minimum or j not in nodes.index:
            continue
        u, v = nodes.loc[i], nodes.loc[j]
        dx, dy = v.x - u.x, v.y - u.y
        length = max(np.hypot(dx, dy), 1)
        xx = np.array([u.x, v.x]) - dy / length * 0.55
        yy = np.array([u.y, v.y]) + dx / length * 0.55
        fig.add_trace(
            go.Scatter(
                x=xx,
                y=yy,
                mode="lines",
                line=dict(color="rgba(108,218,190,.5)", width=0.7 + n * 0.16),
                hovertemplate=f"{u['name']} → {v['name']} · {n}<extra></extra>",
            )
        )
    fig.add_trace(
        go.Scatter(
            x=nodes.x,
            y=nodes.y,
            mode="markers+text",
            text=nodes.name.str.split().str[-1],
            textposition="top center",
            textfont=dict(size=11, color="white"),
            marker=dict(
                size=8 + 2 * np.sqrt(nodes.n), color=MINT, line=dict(color=INK, width=2)
            ),
            customdata=nodes[["name", "n"]].values,
            hovertemplate="%{customdata[0]} · %{customdata[1]} completed<extra></extra>",
        )
    )
    return fig


def calibration(s):
    fig = go.Figure()
    fig.add_scatter(
        x=[0, 1],
        y=[0, 1],
        name="Ideal",
        mode="lines",
        line=dict(dash="dot", color="#718599"),
    )
    for key, color in zip(["Logistic", "Forest", "XGBoost"], PALETTE):
        actual, pred = calibration_curve(s.goal, s[key], n_bins=10, strategy="quantile")
        fig.add_scatter(
            x=pred, y=actual, mode="lines+markers", name=key, line_color=color
        )
    fig.update_xaxes(title="Mean probability", range=[0, 0.52], tickformat=".0%")
    fig.update_yaxes(title="Observed goal rate", range=[0, 0.52], tickformat=".0%")
    return finish(fig)
