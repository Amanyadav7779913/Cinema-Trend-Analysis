# =============================================================================
# app/dash_app.py  —  IMDb Cinema Analysis Dashboard
# =============================================================================
# PROJECT : "What Makes a Film Succeed on IMDb — and What Can the Industry
#            Learn From It?"
# DATA    : IMDb official public datasets  (datasets.imdbws.com)
#           Non-commercial use — see src/data_acquire.py
#
# TABS & ANALYSES
#   Tab 1 — Overview
#     Plot 1 : Ratings distribution
#     Plot 2 : Film output per year + mean rating trend
#     Plot 3 : Average rating by genre
#     Plot 4 : Rating vs vote count scatter (engagement vs quality)
#
#   Tab 2 — Deep Dive
#     Plot 5 : Genre risk profile  (mean rating vs std dev)
#     Plot 6 : Genre sweet spot matrix  (rating vs median votes, 2×2)
#     Plot 7 : Decade-wise genre share heatmap
#     Plot 8 : Runtime vs rating density
# =============================================================================

from __future__ import annotations
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, Input, Output, State, dcc, html

# ─────────────────────────────────────────────────────────────────────────────
# DATA LOADING
# ─────────────────────────────────────────────────────────────────────────────
BASE = Path(__file__).parent.parent          # project root when run from app/
df     = pd.read_parquet(BASE / "data/processed/imdb_movies_clean.parquet")
g_long = pd.read_parquet(BASE / "data/processed/imdb_movies_genre_long.parquet")

df["startYear"]      = pd.to_numeric(df["startYear"],      errors="coerce").astype("Int64")
df["runtimeMinutes"] = pd.to_numeric(df["runtimeMinutes"], errors="coerce")
df["averageRating"]  = pd.to_numeric(df["averageRating"],  errors="coerce")
df["numVotes"]       = pd.to_numeric(df["numVotes"],        errors="coerce")

MIN_YEAR = int(df["startYear"].min(skipna=True))
MAX_YEAR = int(df["startYear"].max(skipna=True))
ALL_GENRES   = g_long["genre"].dropna().value_counts().index.tolist()
ALL_DECADES  = sorted(df["decade"].dropna().astype(int).unique().tolist())

# ─────────────────────────────────────────────────────────────────────────────
# COLOUR PALETTE
# ─────────────────────────────────────────────────────────────────────────────
C_BLUE   = "#2C5F8A"
C_RED    = "#C44E52"
C_MULTI  = px.colors.qualitative.Set2

px.defaults.template = "plotly_white"

# ─────────────────────────────────────────────────────────────────────────────
# FILTER HELPER
# ─────────────────────────────────────────────────────────────────────────────
def filtered(year_range, genres, min_votes, decade):
    d = df.copy()
    if year_range:
        d = d[d["startYear"].between(year_range[0], year_range[1])]
    if genres:
        mask = pd.Series(False, index=d.index)
        for g in genres:
            mask |= d["genres"].fillna("").str.contains(rf"(^|,){g}(,|$)")
        d = d[mask]
    if min_votes:
        d = d[d["numVotes"] >= min_votes]
    if decade:
        d = d[d["decade"] == decade]
    return d

# ─────────────────────────────────────────────────────────────────────────────
# FIGURE BUILDERS
# ─────────────────────────────────────────────────────────────────────────────
H = 420   # card height px

def layout(fig, title):
    fig.update_layout(
        title=dict(text=title, font=dict(size=13, color="#1a1a2e")),
        height=H,
        margin=dict(l=55, r=20, t=52, b=45),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hovermode="closest",
    )
    return fig


# ── Plot 1 ───────────────────────────────────────────────────────────────────
def plot1_ratings_dist(d):
    fig = px.histogram(
        d, x="averageRating", nbins=40, opacity=0.85,
        color_discrete_sequence=[C_BLUE],
        labels={"averageRating": "IMDb Rating"},
    )
    med = float(d["averageRating"].median())
    fig.add_vline(x=med, line_dash="dash", line_color=C_RED,
                  annotation_text=f"Median {med:.2f}",
                  annotation_position="top right")
    fig.update_xaxes(title="IMDb Rating", range=[1, 10])
    fig.update_yaxes(title="Number of Films")
    return layout(fig, "Plot 1 — Ratings Distribution")


# ── Plot 2 ───────────────────────────────────────────────────────────────────
def plot2_yearly_trend(d):
    by_year = (
        d[d["startYear"].notna()]
        .groupby("startYear")
        .agg(count=("tconst", "count"), mean_rating=("averageRating", "mean"))
        .reset_index()
        .sort_values("startYear")
    )
    fig = go.Figure()
    fig.add_bar(x=by_year["startYear"], y=by_year["count"],
                name="Film count", marker_color=C_BLUE, opacity=0.75)
    fig.add_trace(go.Scatter(
        x=by_year["startYear"], y=by_year["mean_rating"],
        name="Mean rating", yaxis="y2",
        mode="lines", line=dict(color=C_RED, width=2),
    ))
    fig.update_layout(
        xaxis=dict(title="Year"),
        yaxis=dict(title="Film Count", color=C_BLUE),
        yaxis2=dict(title="Mean Rating", overlaying="y", side="right",
                    color=C_RED, range=[4, 8]),
    )
    return layout(fig, "Plot 2 — Film Output Per Year & Mean Rating Trend")


# ── Plot 3 ───────────────────────────────────────────────────────────────────
def plot3_genre_rating(d):
    dd = d.merge(g_long[["tconst", "genre"]], on="tconst", how="left")
    grp = (
        dd.dropna(subset=["genre"])
        .groupby("genre")
        .agg(mean_rating=("averageRating", "mean"), n=("tconst", "count"))
        .reset_index()
    )
    grp = grp[grp["n"] >= 200].sort_values("mean_rating")
    fig = px.bar(
        grp, x="mean_rating", y="genre", orientation="h",
        color="mean_rating", color_continuous_scale="Blues",
        text=grp["mean_rating"].round(2),
        labels={"mean_rating": "Avg Rating", "genre": "Genre"},
    )
    fig.update_traces(textposition="outside")
    fig.update_coloraxes(showscale=False)
    fig.update_xaxes(title="Average IMDb Rating", range=[4.5, 7.8])
    fig.update_yaxes(title="")
    return layout(fig, "Plot 3 — Average Rating by Genre")


# ── Plot 4 ───────────────────────────────────────────────────────────────────
def plot4_votes_scatter(d):
    sample = d.sample(min(len(d), 8000), random_state=42)
    fig = px.scatter(
        sample, x="averageRating", y="numVotes",
        hover_name="primaryTitle", opacity=0.35,
        color_discrete_sequence=[C_BLUE],
        labels={"averageRating": "IMDb Rating", "numVotes": "Vote Count"},
    )
    fig.update_yaxes(type="log", title="Vote Count  (log scale — audience reach proxy)")
    fig.update_xaxes(title="IMDb Rating", range=[1, 10])
    med_r = float(d["averageRating"].median())
    med_v = float(d["numVotes"].median())
    fig.add_vline(x=med_r, line_dash="dot", line_color="gray", opacity=0.5)
    fig.add_hline(y=med_v, line_dash="dot", line_color="gray", opacity=0.5)
    # quadrant labels
    ymax = d["numVotes"].quantile(0.97)
    fig.add_annotation(x=8.8, y=np.log10(ymax), text="Industry Goldmine",
                       showarrow=False, font=dict(size=9, color="#2a6a2a"))
    fig.add_annotation(x=2.8, y=np.log10(ymax), text="Crowd Pleasers",
                       showarrow=False, font=dict(size=9, color="#6a4c00"))
    return layout(fig, "Plot 4 — Rating vs Audience Reach  (dashed lines = medians)")


# ── Plot 5 ───────────────────────────────────────────────────────────────────
def plot5_risk_profile(d):
    dd = d.merge(g_long[["tconst", "genre"]], on="tconst", how="left")
    grp = (
        dd.dropna(subset=["genre"])
        .groupby("genre")
        .agg(mean_rating=("averageRating", "mean"),
             std_rating=("averageRating", "std"),
             n=("tconst", "count"))
        .reset_index()
    )
    grp = grp[grp["n"] >= 300].dropna(subset=["std_rating"])
    fig = px.scatter(
        grp, x="std_rating", y="mean_rating",
        size="n", text="genre", hover_name="genre",
        size_max=50, color="mean_rating",
        color_continuous_scale="RdYlGn",
        labels={"std_rating": "Rating Std Dev  (higher = more inconsistent)",
                "mean_rating": "Average Rating"},
    )
    fig.update_traces(textposition="top center")
    fig.update_coloraxes(showscale=False)
    fig.update_xaxes(title="Rating Std Dev  (Risk / Inconsistency)")
    fig.update_yaxes(title="Average Rating  (Quality)")
    return layout(fig, "Plot 5 — Genre Risk Profile: Quality vs Consistency  (bubble = film count)")


# ── Plot 6 ───────────────────────────────────────────────────────────────────
def plot6_sweet_spot(d):
    dd = d.merge(g_long[["tconst", "genre"]], on="tconst", how="left")
    grp = (
        dd.dropna(subset=["genre"])
        .groupby("genre")
        .agg(avg_rating=("averageRating", "mean"),
             med_votes=("numVotes", "median"),
             n=("tconst", "count"))
        .reset_index()
    )
    grp = grp[grp["n"] >= 300]
    med_r = grp["avg_rating"].median()
    med_v = grp["med_votes"].median()
    fig = px.scatter(
        grp, x="avg_rating", y="med_votes",
        size="n", text="genre", hover_name="genre",
        size_max=55, color="genre",
        color_discrete_sequence=C_MULTI,
        labels={"avg_rating": "Average Rating  (Quality)",
                "med_votes": "Median Vote Count  (Audience Reach)"},
    )
    fig.update_traces(textposition="top center")
    fig.add_vline(x=med_r, line_dash="dash", line_color="#888", opacity=0.6)
    fig.add_hline(y=med_v, line_dash="dash", line_color="#888", opacity=0.6)
    # quadrant labels
    xpad = (grp["avg_rating"].max() - grp["avg_rating"].min()) * 0.04
    ypad = (grp["med_votes"].max() - grp["med_votes"].min()) * 0.04
    for label, ax, ay in [
        ("Industry Goldmine",   grp["avg_rating"].max() - xpad, grp["med_votes"].max() - ypad),
        ("Cult Classics",       grp["avg_rating"].max() - xpad, grp["med_votes"].min() + ypad),
        ("Crowd Pleasers",      grp["avg_rating"].min() + xpad, grp["med_votes"].max() - ypad),
        ("High Risk",           grp["avg_rating"].min() + xpad, grp["med_votes"].min() + ypad),
    ]:
        fig.add_annotation(x=ax, y=ay, text=f"<b>{label}</b>", showarrow=False,
                           font=dict(size=9, color="#555"),
                           bgcolor="rgba(255,255,255,0.7)")
    fig.update_xaxes(title="Average Rating  (Quality)")
    fig.update_yaxes(title="Median Vote Count  (Audience Reach Proxy)")
    return layout(fig, "Plot 6 — Genre Sweet Spot Matrix  (dashed = medians, bubble = film count)")


# ── Plot 7 ───────────────────────────────────────────────────────────────────
def plot7_decade_heatmap(d):
    dd = d.merge(g_long[["tconst", "genre"]], on="tconst", how="left")
    dd = dd[dd["startYear"].notna()].copy()
    dd["decade_int"] = (dd["startYear"].astype(float) // 10 * 10).astype(int)
    dd = dd[dd["decade_int"].between(1960, 2020)].dropna(subset=["genre"])

    pivot = (
        dd.groupby(["decade_int", "genre"])["tconst"]
        .count()
        .unstack(fill_value=0)
    )
    top12 = pivot.sum().sort_values(ascending=False).head(12).index
    pivot = pivot[top12]
    pct   = pivot.div(pivot.sum(axis=1), axis=0) * 100

    fig = go.Figure(data=go.Heatmap(
        z=pct.values,
        x=list(pct.columns),
        y=[f"{int(y)}s" for y in pct.index],
        colorscale="Blues",
        text=pct.round(1).values,
        texttemplate="%{text}%",
        colorbar=dict(title="Share %"),
    ))
    fig.update_xaxes(title="Genre")
    fig.update_yaxes(title="Decade", autorange="reversed")
    return layout(fig, "Plot 7 — Decade-Wise Genre Share (%): How the Industry Has Shifted")


# ── Plot 8 ───────────────────────────────────────────────────────────────────
def plot8_runtime_rating(d):
    d8 = d[d["runtimeMinutes"].between(40, 240) & d["averageRating"].notna()]
    fig = px.density_heatmap(
        d8, x="runtimeMinutes", y="averageRating",
        nbinsx=40, nbinsy=40,
        color_continuous_scale="Blues",
        labels={"runtimeMinutes": "Runtime (minutes)", "averageRating": "IMDb Rating"},
    )
    fig.add_vline(x=90,  line_dash="dash", line_color=C_RED,
                  annotation_text="90 min", annotation_position="top")
    fig.add_vline(x=140, line_dash="dot",  line_color=C_RED,
                  annotation_text="140 min", annotation_position="top")
    fig.update_xaxes(title="Runtime (minutes)")
    fig.update_yaxes(title="IMDb Rating")
    return layout(fig, "Plot 8 — Runtime vs Rating Density  (red lines = 90 & 140 min)")


# ─────────────────────────────────────────────────────────────────────────────
# LAYOUT
# ─────────────────────────────────────────────────────────────────────────────
CARD = {
    "background": "white",
    "border": "1px solid #e5e7eb",
    "borderRadius": "8px",
    "padding": "4px",
    "boxShadow": "0 1px 4px rgba(0,0,0,0.06)",
}

GRID = {
    "display": "grid",
    "gridTemplateColumns": "1fr 1fr",
    "gap": "14px",
    "padding": "14px",
}

sidebar = html.Div([
    html.H3("Filters", style={"marginTop": 0, "fontSize": "15px", "color": "#1a1a2e"}),

    html.Label("Year range", style={"fontSize": "12px", "fontWeight": "600"}),
    dcc.RangeSlider(
        id="yr", min=MIN_YEAR, max=MAX_YEAR, step=1,
        value=[1990, MAX_YEAR], allowCross=False,
        tooltip={"placement": "bottom"},
    ),
    html.Div(id="yr-label", style={"fontSize": "11px", "color": "#888", "marginBottom": "12px"}),

    html.Label("Genre", style={"fontSize": "12px", "fontWeight": "600"}),
    dcc.Dropdown(id="genre-dd", options=[{"label": g, "value": g} for g in ALL_GENRES],
                 value=[], multi=True, placeholder="All genres",
                 style={"fontSize": "12px"}),

    html.Br(),
    html.Label("Min votes", style={"fontSize": "12px", "fontWeight": "600"}),
    dcc.Slider(id="votes-sl", min=50, max=50000, step=50, value=500,
               tooltip={"placement": "bottom"}),
    html.Div(id="votes-label", style={"fontSize": "11px", "color": "#888", "marginBottom": "12px"}),

    html.Label("Decade", style={"fontSize": "12px", "fontWeight": "600"}),
    dcc.Dropdown(id="decade-dd",
                 options=[{"label": f"{d}s", "value": d} for d in ALL_DECADES],
                 value=None, clearable=True, placeholder="All decades",
                 style={"fontSize": "12px"}),

    html.Hr(),
    html.Div(id="summary", style={"fontSize": "11px", "color": "#888"}),

    html.Hr(),
    html.Button("Download CSV", id="dl-btn",
                style={"width": "100%", "padding": "7px", "background": C_BLUE,
                       "color": "white", "border": "none", "borderRadius": "4px",
                       "cursor": "pointer", "fontSize": "12px"}),
    dcc.Download(id="dl"),
], style={
    "width": "250px", "flex": "0 0 250px",
    "padding": "14px", "borderRight": "1px solid #eee",
    "background": "#fafafa", "overflowY": "auto",
    "position": "sticky", "top": 0, "maxHeight": "100vh",
})

tab1 = html.Div([
    html.Div([dcc.Graph(id="p1", config={"displayModeBar": False})], style=CARD),
    html.Div([dcc.Graph(id="p2", config={"displayModeBar": False})], style=CARD),
    html.Div([dcc.Graph(id="p3", config={"displayModeBar": False})], style=CARD),
    html.Div([dcc.Graph(id="p4", config={"displayModeBar": False})], style=CARD),
], style=GRID)

tab2 = html.Div([
    html.Div([dcc.Graph(id="p5", config={"displayModeBar": False})], style=CARD),
    html.Div([dcc.Graph(id="p6", config={"displayModeBar": False})], style=CARD),
    html.Div([dcc.Graph(id="p7", config={"displayModeBar": False})],
             style={**CARD, "gridColumn": "1 / -1"}),
    html.Div([dcc.Graph(id="p8", config={"displayModeBar": False})], style=CARD),
], style=GRID)

app = Dash(__name__)
app.title = "IMDb Cinema Analysis"

app.layout = html.Div([
    # header
    html.Div([
        html.H1("What Makes a Film Succeed on IMDb?",
                style={"margin": "0 0 4px", "fontSize": "20px", "color": "#1a1a2e"}),
        html.P("Exploratory analysis of 182,000+ films — ratings, genres, audience reach & industry trends.",
               style={"margin": 0, "fontSize": "12px", "color": "#666"}),
    ], style={"padding": "14px 20px", "borderBottom": "2px solid " + C_BLUE, "background": "white"}),

    # body
    html.Div([
        sidebar,
        html.Div([
            dcc.Tabs(id="tabs", value="t1", children=[
                dcc.Tab(label="Overview",   value="t1",
                        selected_style={"fontWeight": "700", "borderTop": "3px solid " + C_BLUE}),
                dcc.Tab(label="Deep Dive",  value="t2",
                        selected_style={"fontWeight": "700", "borderTop": "3px solid " + C_BLUE}),
            ], style={"margin": "0 14px"}),
            html.Div(id="tab-content"),
        ], style={"flex": "1", "minWidth": 0}),
    ], style={"display": "flex", "alignItems": "flex-start"}),

    # footer
    html.Div(
        "Data: IMDb official public datasets (datasets.imdbws.com) | "
        "Vote count used as audience-reach proxy — box office data unavailable in free tier | "
        "Non-commercial use.",
        style={"padding": "8px 16px", "fontSize": "10px", "color": "#aaa",
               "borderTop": "1px solid #eee", "background": "#fafafa"}
    ),
], style={"fontFamily": "Arial, sans-serif", "maxWidth": "1500px", "margin": "0 auto"})


# ─────────────────────────────────────────────────────────────────────────────
# CALLBACKS
# ─────────────────────────────────────────────────────────────────────────────
@app.callback(Output("tab-content", "children"), Input("tabs", "value"))
def render_tab(t):
    return tab1 if t == "t1" else tab2


@app.callback(
    Output("yr-label",    "children"),
    Output("votes-label", "children"),
    Input("yr",       "value"),
    Input("votes-sl", "value"),
)
def _labels(yr, mv):
    return f"{yr[0]}–{yr[1]}", f"Min votes: {mv:,}"


@app.callback(
    Output("p1",      "figure"),
    Output("p2",      "figure"),
    Output("p3",      "figure"),
    Output("p4",      "figure"),
    Output("summary", "children"),
    Input("yr",       "value"),
    Input("genre-dd", "value"),
    Input("votes-sl", "value"),
    Input("decade-dd","value"),
)
def _tab1(yr, genres, mv, decade):
    d = filtered(yr, genres, mv, decade)
    return (
        plot1_ratings_dist(d),
        plot2_yearly_trend(d),
        plot3_genre_rating(d),
        plot4_votes_scatter(d),
        f"Showing {len(d):,} films",
    )


@app.callback(
    Output("p5",      "figure"),
    Output("p6",      "figure"),
    Output("p7",      "figure"),
    Output("p8",      "figure"),
    Input("yr",       "value"),
    Input("genre-dd", "value"),
    Input("votes-sl", "value"),
    Input("decade-dd","value"),
)
def _tab2(yr, genres, mv, decade):
    d = filtered(yr, genres, mv, decade)
    return (
        plot5_risk_profile(d),
        plot6_sweet_spot(d),
        plot7_decade_heatmap(d),
        plot8_runtime_rating(d),
    )


@app.callback(
    Output("dl", "data"),
    Input("dl-btn", "n_clicks"),
    State("yr",       "value"),
    State("genre-dd", "value"),
    State("votes-sl", "value"),
    State("decade-dd","value"),
    prevent_initial_call=True,
)
def _download(_, yr, genres, mv, decade):
    d = filtered(yr, genres, mv, decade)
    return dict(content=d.to_csv(index=False), filename="imdb_filtered.csv")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8050, debug=False)
