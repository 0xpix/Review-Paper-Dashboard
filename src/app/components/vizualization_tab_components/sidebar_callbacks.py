from dash import Input, Output, State, html, dcc
import plotly.graph_objects as go
import plotly.express as px
from src.app.app import app
from src.app.components.data.data_processing import data_processor, processed_data, filter_options
import src.app.components.vizualization_tab_components.tabs as tabs
import src.app.components.vizualization_tab_components.benchmark_components as benchmark


# Select the sidebar tabs
@app.callback(
    Output("sidebar-tab-content", "children"),
    [Input("sidebar-tabs", "value")]
)
def render_tab_content(active_tab):
    """Render content based on active tab"""
    if active_tab == "filters":
        return tabs.visualization_filters
    elif active_tab == "charts":
        return tabs.charts_content
    elif active_tab == "benchmark":
        return benchmark.benchmark_filters
    else:
        return html.Div("Select a tab")


# Select the main content (right side) based on active tab
@app.callback(
    Output("main-content", "children"),
    [Input("sidebar-tabs", "value")]
)
def render_main_content(active_tab):
    """Render main content area based on active tab"""
    if active_tab == "filters":
        # Show map and legend for filters tab
        return html.Div([
            dcc.Loading(
                id="loading-map",
                type="circle",
                children=[
                    html.Div(
                        dcc.Graph(id="choropleth-map", className="choropleth-map", config={"scrollZoom": True}),
                        style={"padding": "0px", "margin": "0px"}
                    )
                ],
            ),
            dcc.Loading(
                id="loading-legend",
                type="circle",
                children=[html.Div(id="legend-content", className="legend-content")],
            )
        ], style={"padding": "0px", "margin": "0px"})
    elif active_tab == "charts":
        # Show charts for charts tab
        return html.Div([
            dcc.Loading(
                id="loading-chart",
                type="circle",
                children=[
                    html.Div([
                        dcc.Graph(
                            id="main-chart",
                            className="main-chart",
                            config={"displayModeBar": True},
                            style={'height': '700px'}
                        )
                    ])
                ]
            )
        ])
    elif active_tab == "benchmark":
        # Show benchmark content
        return benchmark.benchmark_content
    else:
        return html.Div("Select a tab")


@app.callback(
    Output("main-chart", "figure"),
    [Input("sidebar-tabs", "value")],
    [
        State("chart-type-dropdown", "value"),
        State("chart-year-filter", "value"),
        State("chart-ml-filter", "value"),
        State("chart-region-filter", "value"),
        State("chart-taxa-filter", "value")
    ],
    prevent_initial_call=True
)
def update_main_chart(active_tab, chart_type, year_filter, ml_filter, region_filter, taxa_filter):
    """Update main chart based on chart filters"""
    # Only update when charts tab is active
    if active_tab != "charts":
        return go.Figure()

    # Use default values if State values are None (when elements don't exist)
    chart_type = chart_type or "time_trend"
    year_filter = year_filter or "all"
    ml_filter = ml_filter or "all"
    region_filter = region_filter or "all"
    taxa_filter = taxa_filter or "all"

    # Filter data based on chart filters
    filtered_data = processed_data.copy()

    if year_filter != "all":
        filtered_data = filtered_data[filtered_data["Year"] == year_filter]
    if ml_filter != "all":
        filtered_data = filtered_data[filtered_data["ML Algorithm Category"] == ml_filter]
    if region_filter != "all":
        filtered_data = filtered_data[filtered_data["Region Broad"] == region_filter]
    if taxa_filter != "all":
        filtered_data = filtered_data[filtered_data["Taxa Order List"] == taxa_filter]

    # Create different charts based on chart_type
    if chart_type == "time_trend":
        return create_time_trend_chart(filtered_data)
    elif chart_type == "ml_categories":
        return create_ml_categories_chart(filtered_data)
    elif chart_type == "regions":
        return create_regions_chart(filtered_data)
    elif chart_type == "taxa":
        return create_taxa_chart(filtered_data)
    elif chart_type == "heatmap":
        return create_heatmap_chart(filtered_data)
    else:
        return go.Figure()


# Callback to update chart when chart filters change (only when charts tab is active)
@app.callback(
    Output("main-chart", "figure", allow_duplicate=True),
    [
        Input("chart-type-dropdown", "value"),
        Input("chart-year-filter", "value"),
        Input("chart-ml-filter", "value"),
        Input("chart-region-filter", "value"),
        Input("chart-taxa-filter", "value")
    ],
    [State("sidebar-tabs", "value")],
    prevent_initial_call=True
)
def update_chart_on_filter_change(chart_type, year_filter, ml_filter, region_filter, taxa_filter, active_tab):
    """Update chart when filter values change, but only if charts tab is active"""
    if active_tab != "charts":
        return go.Figure()

    return update_main_chart("charts", chart_type, year_filter, ml_filter, region_filter, taxa_filter)


def create_time_trend_chart(data):
    """Create studies over time line chart"""
    if data.empty:
        return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5, showarrow=False)

    year_counts = data.groupby('Year').size().reset_index(name='count')
    year_counts = year_counts.sort_values('Year')

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=year_counts['Year'],
        y=year_counts['count'],
        mode='lines+markers',
        name='Studies',
        line=dict(color='#007bff', width=3),
        marker=dict(size=8, color='#007bff')
    ))

    fig.update_layout(
        title="Studies Over Time",
        xaxis_title="Year",
        yaxis_title="Number of Studies",
        margin=dict(l=60, r=40, t=60, b=60),
        height=600,
        font=dict(size=14),
        showlegend=False,
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')

    return fig


def create_ml_categories_chart(data):
    """Create ML categories bar chart"""
    if data.empty:
        return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5, showarrow=False)

    ml_counts = data['ML Algorithm Category'].value_counts().reset_index()
    ml_counts.columns = ['ML_Category', 'count']

    colors = px.colors.qualitative.Set3[:len(ml_counts)]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=ml_counts['ML_Category'],
        y=ml_counts['count'],
        marker_color=colors,
        name='Studies'
    ))

    fig.update_layout(
        title="ML Categories Distribution",
        xaxis_title="ML Category",
        yaxis_title="Number of Studies",
        margin=dict(l=60, r=40, t=60, b=100),
        height=600,
        font=dict(size=14),
        showlegend=False,
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray', tickangle=45)
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')

    return fig


def create_regions_chart(data):
    """Create regions pie chart"""
    if data.empty:
        return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5, showarrow=False)

    region_counts = data['Region Broad'].value_counts().reset_index()
    region_counts.columns = ['Region', 'count']

    fig = go.Figure()
    fig.add_trace(go.Pie(
        labels=region_counts['Region'],
        values=region_counts['count'],
        hole=0.3
    ))

    fig.update_layout(
        title="Regional Distribution",
        margin=dict(l=60, r=40, t=60, b=60),
        height=600,
        font=dict(size=14),
        showlegend=True
    )

    return fig


def create_taxa_chart(data):
    """Create taxa horizontal bar chart"""
    if data.empty:
        return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5, showarrow=False)

    taxa_counts = data['Taxa Order List'].value_counts().head(10).reset_index()
    taxa_counts.columns = ['Taxa', 'count']

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=taxa_counts['count'],
        y=taxa_counts['Taxa'],
        orientation='h',
        marker_color='lightblue'
    ))

    fig.update_layout(
        title="Taxa Distribution (Top 10)",
        xaxis_title="Number of Studies",
        yaxis_title="Taxa Order",
        margin=dict(l=120, r=40, t=60, b=60),
        height=600,
        font=dict(size=14),
        showlegend=False,
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')

    return fig


def create_heatmap_chart(data):
    """Create year vs ML category heatmap"""
    if data.empty:
        return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5, showarrow=False)

    heatmap_data = data.groupby(['Year', 'ML Algorithm Category']).size().reset_index(name='count')
    pivot_data = heatmap_data.pivot(index='ML Algorithm Category', columns='Year', values='count').fillna(0)

    fig = go.Figure()
    fig.add_trace(go.Heatmap(
        z=pivot_data.values,
        x=pivot_data.columns,
        y=pivot_data.index,
        colorscale='Blues',
        showscale=True
    ))

    fig.update_layout(
        title="Studies Heatmap: Year vs ML Category",
        xaxis_title="Year",
        yaxis_title="ML Category",
        margin=dict(l=120, r=40, t=60, b=60),
        height=600,
        font=dict(size=14)
    )

    return fig
