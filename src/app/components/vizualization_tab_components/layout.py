from dash import html, dcc
import src.app.components.vizualization_tab_components.tabs as tabs

# ==================
# Left-side content
# ==================

# Sidebar with Tabs
sidebar = html.Div([
    html.Div([
        dcc.Link("← Home", href="/", className="breadcrumb-link"),
        html.Span("/ Explore Visualizations", className="breadcrumb-current")
    ], className="breadcrumb"),
    html.H2("Dashboard", className="sidebar-title"),
    tabs.sidebar_tabs,
    tabs.sidebar_tab_content
], className="sidebar-container")

# ==================
# Right-side content
# ==================

content_area = html.Div([
    # Dynamic content that changes based on active tab
    html.Div(id="main-content", className="tab-content")
], className="main-content-container")

# Final Layout
layout = html.Div([
    # Store for filter values
    dcc.Store(id="filter-store", data={
        "year": "all",
        "ml_category": "all",
        "ml_methods": ["all"],
        "region_broad": "all",
        "region_specific": "all",
        "taxa": "all",
        "species": "all",
        "data_availability": "all",
        "evaluation_method": "all",
        "data_representation": "all",
        "preprocessing_methods": ["all"],
        "search_text": "",
        "boolean_search": "",
        # Quality thresholds will be added dynamically
        # Dataset ranges will be added dynamically
    }),
    sidebar,
    content_area
], className="parent-container")
