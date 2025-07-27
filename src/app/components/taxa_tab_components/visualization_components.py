# Plotly chart/graph generation functions (map, bar, donut, pie, line, etc.)
import plotly.express as px

def create_map_figure(country_counts):
    if country_counts is None or country_counts.empty:
        return None
    fig = px.choropleth(
        country_counts,
        locations="Country",
        locationmode="country names",
        color="Studies",
        color_continuous_scale=px.colors.sequential.Plasma,
        hover_name="Country",
        hover_data={"Studies": True, "Country": False},
    )
    fig.update_geos(
        showcountries=True, countrycolor="#e5e7eb",
        showcoastlines=False, showframe=False, bgcolor="#f9fafb"
    )
    fig.update_layout(
        margin={"r":0,"t":0,"l":0,"b":0},
        height=480,
        coloraxis_colorbar=dict(
            title={"text": "Studies Collected", "side": "right", "font": {"color": "#6b7280", "size": 14}},
            thickness=14,
            len=0.5,
            bgcolor="#fff",
            outlinewidth=0,
            tickfont=dict(color="#6b7280", size=13),
            xpad=8,
        ),
        plot_bgcolor="#f9fafb",
        paper_bgcolor="#f9fafb",
        font=dict(family="Inter, Arial", color="#23272f", size=15),
        showlegend=False,
        dragmode="zoom",
    )
    fig.update_traces(marker_line_width=0.7, marker_line_color="#e5e7eb")
    return fig

def create_ml_cat_bar_chart(ml_cat_counts):
    if ml_cat_counts is None or ml_cat_counts.empty:
        return None
    fig = px.bar(
        ml_cat_counts,
        x="ML Category",
        y="Count",
        color="ML Category",
        color_discrete_sequence=px.colors.qualitative.Pastel,
        title="ML Categories Used"
    )
    fig.update_layout(showlegend=False, height=260, margin={"l":30,"r":10,"t":40,"b":40})
    return fig

def create_ml_cat_donut_chart(ml_cat_counts):
    if ml_cat_counts is None or ml_cat_counts.empty:
        return None
    fig = px.pie(
        ml_cat_counts,
        names="ML Category",
        values="Count",
        hole=0.5,
        color_discrete_sequence=px.colors.qualitative.Pastel,
        title="ML Category Distribution"
    )
    fig.update_layout(height=220, margin={"l":10,"r":10,"t":40,"b":10})
    return fig

def create_ml_method_pie_chart(ml_method_counts):
    if ml_method_counts is None or ml_method_counts.empty:
        return None
    fig = px.pie(
        ml_method_counts,
        names="ML Method",
        values="Count",
        color_discrete_sequence=px.colors.qualitative.Pastel,
        title="ML Methods Used"
    )
    fig.update_layout(height=260, margin={"l":10,"r":10,"t":40,"b":10})
    return fig

def create_year_trend_line(year_counts):
    if year_counts is None or year_counts.empty:
        return None
    fig = px.line(
        year_counts,
        x="Year",
        y="Studies",
        markers=True,
        title="Studies Over Time"
    )
    fig.update_traces(line_color="#A3B18A")
    fig.update_layout(height=220, margin={"l":30,"r":10,"t":40,"b":40})
    return fig

def create_journal_bar_chart(journal_counts):
    if journal_counts is None or journal_counts.empty:
        return None
    fig = px.bar(
        journal_counts.head(10),
        x="Journal",
        y="Count",
        color="Journal",
        color_discrete_sequence=px.colors.qualitative.Pastel,
        title="Top Journals"
    )
    fig.update_layout(showlegend=False, height=220, margin={"l":30,"r":10,"t":40,"b":40})
    return fig
