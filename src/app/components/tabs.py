from dash import html, dcc
import src.app.components.data_loader as dl

# Year dropdown
year_dropdown = dcc.Dropdown(
    id="year-dropdown",
    options=[{"label": str(year), "value": year} for year in dl.years] + [{"label": "All Years", "value": "all"}],  # type: ignore
    value="all",
    clearable=False,
)

variables_dropdown = dcc.Dropdown(
    id="variables-dropdown",
    options=[  # type: ignore
        {"label": "ML Algorithm Categories", "value": "ml_categories"},
        {"label": "Year", "value": "year"},
        {"label": "Region", "value": "region"},
        {"label": "Taxa", "value": "taxa"},
    ],
    value=[],
    placeholder="Select variables to filter by...",
    clearable=True,
    multi=True
)

# ML Category dropdown
ml_category_dropdown = dcc.Dropdown(
    id="ml-category-dropdown",
    options=[{"label": "All Categories", "value": "all"}] + [{"label": str(cat), "value": str(cat)} for cat in dl.ml_categories],  # type: ignore
    value="all",
    clearable=False,
)

# Visualization Tab Content
visualization_filters = html.Div([
    html.Br(className="sidebar-br"),
    html.Label("Select Year:", className="sidebar-label"),
    year_dropdown,
    html.Br(className="sidebar-br"),
    html.Label("Select Additional Filters:", className="sidebar-label"),
    variables_dropdown,
    html.Br(className="sidebar-br"),
    html.Div(id="conditional-dropdowns")
])

# Charts tab content with chart-specific filters
charts_content = html.Div([
    html.Div([
        html.Label("Chart Filters", className="sidebar-title"),
        html.Br(className="sidebar-br"),
        html.Label("Select Chart Type:", className="sidebar-label"),
        dcc.Dropdown(
            id="chart-type-dropdown",
            options=[  # type: ignore
                {"label": "Studies Over Time", "value": "time_trend"},
                {"label": "ML Categories Distribution", "value": "ml_categories"},
                {"label": "Regional Distribution", "value": "regions"},
                {"label": "Taxa Distribution", "value": "taxa"},
                {"label": "Year vs ML Category Heatmap", "value": "heatmap"}
            ],
            value="time_trend",
            clearable=False
        ),
        html.Br(className="sidebar-br"),
        html.Label("Filter by Year:", className="sidebar-label"),
        dcc.Dropdown(
            id="chart-year-filter",
            options=[{"label": str(year), "value": year} for year in dl.years] + [{"label": "All Years", "value": "all"}],  # type: ignore
            value="all",
            clearable=False
        ),
        html.Br(className="sidebar-br"),
        html.Label("Filter by ML Category:", className="sidebar-label"),
        dcc.Dropdown(
            id="chart-ml-filter",
            options=[{"label": "All Categories", "value": "all"}] + [{"label": str(cat), "value": str(cat)} for cat in dl.ml_categories],  # type: ignore
            value="all",
            clearable=False
        ),
        html.Br(className="sidebar-br"),
        html.Label("Filter by Region:", className="sidebar-label"),
        dcc.Dropdown(
            id="chart-region-filter",
            options=[{"label": "All Regions", "value": "all"}] + [{"label": str(region), "value": str(region)} for region in sorted(dl.processed_data['Region Broad'].dropna().unique())],  # type: ignore
            value="all",
            clearable=False
        ),
        html.Br(className="sidebar-br"),
        html.Label("Filter by Taxa:", className="sidebar-label"),
        dcc.Dropdown(
            id="chart-taxa-filter",
            options=dl.taxa_options,  # type: ignore
            value="all",
            clearable=False
        )
    ])
])

# Create tabbed sidebar
sidebar_tabs = dcc.Tabs(
    id="sidebar-tabs",
    value="filters",
    children=[
        dcc.Tab(
            label="Filters",
            value="filters",
            className="sidebar-tab"
        ),
        dcc.Tab(
            label="Charts",
            value="charts",
            className="sidebar-tab"
        )
    ],
    className="sidebar-tabs"
)

# Container for tab content
sidebar_tab_content = html.Div(id="sidebar-tab-content", className="sidebar-tab-content")
