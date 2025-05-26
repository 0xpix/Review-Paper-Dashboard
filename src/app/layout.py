from dash import html, dcc
import dash_bootstrap_components as dbc
import src.app.components.tabs as tabs

# Sidebar with Tabs
sidebar = html.Div([
    html.H2("Dashboard", className="sidebar-title"),
    html.Div(id="filters-container", className="filters-container"),

    # Visualization Filters (Initially Visible)
    html.Div(id="visualization-filters", children=tabs.visualization_filters, className="tab-content"),
], className="sidebar-container")

# Right-side content
content_area = html.Div([
    # Visualization Content (Initially Visible)
    html.Div(id="visualization-content", className="tab-content", children=[
        dcc.Loading(
            id="loading-map",
            type="circle",
            children=[dcc.Graph(id="choropleth-map", className="choropleth-map", config={"scrollZoom": True})],
        ),
        dcc.Loading(
            id="loading-legend",
            type="circle",
            children=[html.Div(id="legend-content", className="legend-content")],
        )
    ]),

    # Modeling Content (Initially Hidden)
    html.Div(id="modeling-content", className="tab-content", children=[
        html.H3("Model Training & Upload", className="modeling-title"),
    ], style={'display': 'none'}),
], className="main-content-container")

# Final Layout
layout = html.Div([
    sidebar,
    content_area
], className="parent-container")
