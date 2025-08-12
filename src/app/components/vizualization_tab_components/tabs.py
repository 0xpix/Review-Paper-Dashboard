from dash import html, dcc
from src.app.components.data.data_processing import get_data_processor, get_processed_data, get_filter_options

# Year dropdown
year_dropdown = dcc.Dropdown(
    id="year-dropdown",
    options=get_filter_options()['years_options'],  # type: ignore
    value="all",
    clearable=False,
)

variables_dropdown = dcc.Dropdown(
    id="variables-dropdown",
    options=[  # type: ignore
        {"label": "ML Algorithm Categories", "value": "ml_categories"},
        {"label": "ML Algorithm Methods", "value": "ml_methods"},
        {"label": "Region (Broad)", "value": "region_broad"},
        {"label": "Region (Specific)", "value": "region_specific"},
        {"label": "Taxa", "value": "taxa"},
        {"label": "Species", "value": "species"},
        {"label": "Data Availability", "value": "data_availability"},
        {"label": "Quality Thresholds", "value": "quality_thresholds"},
        {"label": "Dataset Size", "value": "dataset_size"},
        {"label": "Evaluation Method", "value": "evaluation_method"},
        {"label": "Data Representation", "value": "data_representation"},
        {"label": "Preprocessing Methods", "value": "preprocessing_methods"},
    ],
    value=[],
    placeholder="Select variables to filter by...",
    clearable=True,
    multi=True
)

# Visualization Tab Content
visualization_filters = html.Div([
    html.Br(className="sidebar-br"),
    html.Label("Select Year:", className="sidebar-label"),
    year_dropdown,
    html.Br(className="sidebar-br"),
    html.Label("Select Filters:", className="sidebar-label"),
    variables_dropdown,
    html.Br(className="sidebar-br"),
    html.Div(id="conditional-dropdowns"),
    html.Hr(),

    # Advanced Search
    html.H4("Advanced Search", className="sidebar-title"),
    html.Label("Full-Text Search:", className="sidebar-label"),
    dcc.Input(
        id="search-input",
        type="text",
        placeholder="Search in title, authors, focus, findings...",
        style={"width": "100%", "marginBottom": "10px"}
    ),
    html.Label("Boolean Search:", className="sidebar-label"),
    dcc.Input(
        id="boolean-search-input",
        type="text",
        placeholder="e.g., 'CNN AND bird' OR 'detection NOT classification'",
        style={"width": "100%", "marginBottom": "10px"}
    ),
    html.Button("Clear All Filters", id="clear-filters-btn", n_clicks=0,
                style={"width": "100%"})
])

# Charts tab content with chart-specific filters
charts_content = html.Div([
    html.Div([
        html.Label("Chart Filters", className="sidebar-title"),
        html.Br(className="sidebar-br"),
    html.Label("Select Chart Type:", className="sidebar-label"),
    html.Span("?", className="help-tip", title="Chart Type changes which filters matter. Irrelevant filters will hide automatically."),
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
        html.Div([
            html.Label("Filter by Year:", className="sidebar-label"),
            dcc.Dropdown(
                id="chart-year-filter",
                options=get_filter_options()['years_options'],  # type: ignore
                value="all",
                clearable=False
            ),
        ], id="chart-year-filter-wrap", className="sidebar-group"),
        html.Div([
            html.Label("Filter by ML Category:", className="sidebar-label"),
            dcc.Dropdown(
                id="chart-ml-filter",
                options=get_filter_options()['ml_category_options'],  # type: ignore
                value="all",
                clearable=False
            ),
        ], id="chart-ml-filter-wrap", className="sidebar-group"),
        html.Div([
            html.Label("Filter by Region:", className="sidebar-label"),
            dcc.Dropdown(
                id="chart-region-filter",
                options=get_filter_options()['region_broad_options'],  # type: ignore
                value="all",
                clearable=False
            ),
        ], id="chart-region-filter-wrap", className="sidebar-group"),
        html.Div([
            html.Label("Filter by Taxa:", className="sidebar-label"),
            dcc.Dropdown(
                id="chart-taxa-filter",
                options=get_filter_options()['taxa_options'],  # type: ignore
                value="all",
                clearable=False
            ),
        ], id="chart-taxa-filter-wrap", className="sidebar-group"),
        html.Hr(),
    html.Label("Analysis", className="sidebar-title"),
        html.Span("?", className="help-tip", title="Some analysis options only apply to certain charts (e.g., smoothing only for time series)."),
    html.Div([
            html.Label("Aggregation:", className="sidebar-label"),
            dcc.Dropdown(
                id="chart-agg-mode",
                clearable=False,
                value="count",
                options=[
                    {"label": "Count", "value": "count"},
                    {"label": "Share (%)", "value": "share"}
                ]
            ),
    ], id="analysis-agg-wrap", className="sidebar-group"),
    html.Div([
            dcc.Checklist(
                id="chart-smoothing",
                value=[],
                options=[{"label": "Smooth (7-yr MA)", "value": "ma"}],
                inputStyle={"marginRight": "6px"}
            ),
            html.Small(id="smoothing-note", className="muted")
    ], id="analysis-smooth-wrap", className="sidebar-group"),
        html.Div([
            html.Label("MA Window:", className="sidebar-label"),
            dcc.Dropdown(
                id="chart-ma-window",
                value=7,
                clearable=False,
                options=[
                    {"label": "3 years", "value": 3},
                    {"label": "5 years", "value": 5},
                    {"label": "7 years", "value": 7}
                ]
            ),
        ], id="analysis-ma-window-wrap", className="sidebar-group"),
        html.Div([
            dcc.Checklist(
                id="chart-trendline",
                value=[],
                options=[{"label": "Trendline (OLS)", "value": "ols"}],
                inputStyle={"marginRight": "6px"}
            ),
        ], id="analysis-trend-wrap", className="sidebar-group"),
    html.Div([
            dcc.Checklist(
                id="chart-cumulative",
                value=[],
                options=[{"label": "Cumulative", "value": "cum"}]
            ),
    ], id="analysis-cum-wrap", className="sidebar-group"),
    html.Div([
            html.Label("Y-axis Scale:", className="sidebar-label"),
            dcc.RadioItems(
                id="chart-y-scale",
                value="linear",
                options=[
                    {"label": "Linear", "value": "linear"},
                    {"label": "Log", "value": "log"}
                ],
                inline=True
            )
    ], id="analysis-yscale-wrap", className="sidebar-group")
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
        ),
        dcc.Tab(
            label="Benchmark",
            value="benchmark",
            className="sidebar-tab"
        )
    ],
    className="sidebar-tabs"
)

# Container for tab content
sidebar_tab_content = html.Div(id="sidebar-tab-content", className="sidebar-tab-content")
