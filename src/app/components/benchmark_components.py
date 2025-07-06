from dash import html, dcc
import src.app.components.data_loader as dl

# Benchmark tab filters
benchmark_filters = html.Div([
    html.H4("Benchmark Analysis Settings", className="sidebar-title"),

    # Analysis Type Selection
    html.Label("Analysis Type:", className="sidebar-label"),
    dcc.Dropdown(
        id="benchmark-analysis-type",
        options=[
            {"label": "Quality Score Analytics", "value": "analytics"},
            {"label": "Study Rankings", "value": "rankings"},
            {"label": "Performance Gaps", "value": "gaps"}
        ],
        value="analytics",
        clearable=False,
        style={"marginBottom": "15px"}
    ),

    # Visualization Type Selection
    html.Label("Visualization Type:", className="sidebar-label"),
    dcc.Dropdown(
        id="benchmark-viz-type",
        options=[
            {"label": "Radar Chart", "value": "radar"},
            {"label": "Quality Heatmap", "value": "heatmap"},
            {"label": "Trends Over Time", "value": "trends"},
            {"label": "Comparative Analysis", "value": "comparative"},
            {"label": "Study Rankings", "value": "rankings_viz"},
            {"label": "Performance Gaps", "value": "gaps_viz"}
        ],
        value="radar",
        clearable=False,
        style={"marginBottom": "15px"}
    ),

    # Metric Selection for Trends
    html.Label("Quality Metric (for trends):", className="sidebar-label"),
    dcc.Dropdown(
        id="benchmark-metric-filter",
        options=[
            {"label": "All Metrics", "value": "all"},
            {"label": "Accuracy", "value": "Accuracy"},
            {"label": "Precision", "value": "Precision"},
            {"label": "Recall", "value": "Recall"},
            {"label": "F1 Score", "value": "F1 Score"},
            {"label": "Specificity", "value": "Specificity"},
            {"label": "UAR", "value": "UAR"}
        ],
        value="all",
        clearable=False,
        style={"marginBottom": "15px"}
    ),

    html.Hr(),

    # Data Filters
    html.H5("Filter Data:", className="sidebar-subtitle"),

    html.Label("Year:", className="sidebar-label"),
    dcc.Dropdown(
        id="benchmark-year-filter",
        options=[{"label": str(year), "value": year} for year in dl.years] + [{"label": "All Years", "value": "all"}],
        value="all",
        clearable=False,
        style={"marginBottom": "10px"}
    ),

    html.Label("ML Category:", className="sidebar-label"),
    dcc.Dropdown(
        id="benchmark-ml-filter",
        options=[{"label": "All Categories", "value": "all"}] + [{"label": str(cat), "value": str(cat)} for cat in dl.ml_categories],
        value="all",
        clearable=False,
        style={"marginBottom": "10px"}
    ),

    html.Label("Taxa Order:", className="sidebar-label"),
    dcc.Dropdown(
        id="benchmark-taxa-filter",
        options=dl.taxa_options,
        value="all",
        clearable=False,
        style={"marginBottom": "15px"}
    ),

    # Study Selection for Radar Chart
    html.Label("Select Studies (for Radar Chart):", className="sidebar-label"),
    dcc.Dropdown(
        id="benchmark-study-selection",
        options=[],  # Will be populated by callback
        value=[],
        multi=True,
        clearable=True,
        placeholder="Select studies to compare...",
        style={"marginBottom": "15px"}
    ),

    html.Hr(),

    # Quality Metrics Information
    html.Div([
        html.H6("Available Quality Metrics:", style={"marginBottom": "10px"}),
        html.Ul([
            html.Li("Accuracy: Overall classification accuracy"),
            html.Li("Precision: Positive prediction accuracy"),
            html.Li("Recall: True positive rate/sensitivity"),
            html.Li("F1 Score: Harmonic mean of precision/recall"),
            html.Li("Specificity: True negative rate"),
            html.Li("UAR: Unweighted Average Recall")
        ], style={"fontSize": "12px", "color": "#666"})
    ], style={"backgroundColor": "#f8f9fa", "padding": "10px", "borderRadius": "5px"})
])

# Main benchmark content area
benchmark_content = html.Div([
    dcc.Loading(
        id="loading-benchmark",
        type="circle",
        children=[
            # Chart Area
            html.Div([
                dcc.Graph(
                    id="benchmark-chart",
                    style={'height': '600px'},
                    config={"displayModeBar": True}
                )
            ], style={"marginBottom": "20px"}),

            # Table/Information Area
            html.Div([
                html.Div(id="benchmark-table")
            ])
        ]
    )
])

# Complete benchmark tab layout
benchmark_tab_layout = html.Div([
    # Sidebar with filters
    html.Div([
        benchmark_filters
    ], className="sidebar-container", style={"width": "25%"}),

    # Main content area
    html.Div([
        benchmark_content
    ], className="main-content-container", style={"width": "75%"})
], className="parent-container")
