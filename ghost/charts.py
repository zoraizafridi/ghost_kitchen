
import plotly.express as px
import plotly.graph_objects as go

COLORS = ["#6366F1","#10B981","#F59E0B","#EF4444","#8B5CF6","#06B6D4","#F97316","#EC4899","#84CC16","#14B8A6"]

LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="var(--mono)", size=11, color="#94A3B8"),
    title_font=dict(family="var(--mono)", size=13, color="#E2E8F0"),
    margin=dict(l=10, r=10, t=40, b=10),
    legend=dict(bgcolor="rgba(17,24,39,0.8)", bordercolor="#1F2B40", borderwidth=1, font=dict(size=10)),
    xaxis=dict(gridcolor="#1F2B40", linecolor="#1F2B40", tickfont=dict(size=10), zerolinecolor="#1F2B40"),
    yaxis=dict(gridcolor="#1F2B40", linecolor="#1F2B40", tickfont=dict(size=10), zerolinecolor="#1F2B40"),
)

def _apply(fig): return fig.update_layout(**LAYOUT)

def bar(df, x, y, title="", color=None):
    fig = px.bar(df, x=x, y=y, title=title, color_discrete_sequence=[color or COLORS[0]])
    fig.update_traces(marker_line_width=0)
    return _apply(fig)

def hbar(df, x, y, title="", color=None):
    fig = px.bar(df, x=x, y=y, orientation="h", title=title, color_discrete_sequence=[color or COLORS[0]])
    fig.update_traces(marker_line_width=0)
    fig.update_layout(yaxis=dict(autorange="reversed"))
    return _apply(fig)

def pie(df, names, values, title=""):
    fig = px.pie(df, names=names, values=values, title=title, color_discrete_sequence=COLORS, hole=0.45)
    fig.update_traces(textfont_size=10, textfont_color="#E2E8F0", marker=dict(line=dict(color="#0A0F1E", width=2)))
    return _apply(fig)

def line(df, x, y, title=""):
    fig = px.line(df, x=x, y=y, title=title, color_discrete_sequence=COLORS)
    fig.update_traces(line_width=2)
    return _apply(fig)

def grouped_bar(df, x, y, color, title=""):
    fig = px.bar(df, x=x, y=y, color=color, barmode="group", title=title, color_discrete_sequence=COLORS)
    fig.update_traces(marker_line_width=0)
    return _apply(fig)