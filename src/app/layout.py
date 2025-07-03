from dash import html, dcc
import dash_bootstrap_components as dbc
import src.app.components.tabs as tabs

# ==================
# Left-side content
# ==================

# Sidebar with Tabs
sidebar = html.Div([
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
        "region": "all",
        "taxa": "all"
    }),
    sidebar,
    content_area
], className="parent-container")
