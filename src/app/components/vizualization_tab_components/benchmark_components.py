from dash import html

# Benchmark summary table and chart logic
import plotly.graph_objects as go
from dash import html, dcc
from src.app.components.data.data_processing import data_processor, processed_data, filter_options

def create_benchmark_summary_table(summary_stats):
    if not summary_stats:
        return html.Table([
            html.Thead([
                html.Tr([
                    html.Th("Metric"),
                    html.Th("Mean"),
                    html.Th("Std"),
                    html.Th("Min"),
                    html.Th("Max"),
                    html.Th("Median"),
                    html.Th("N")
                ])
            ]),
            html.Tbody([html.Tr([html.Td("No benchmark data available.", colSpan=7)])])
        ], className="benchmark-table")
    return html.Table([
        html.Thead([
            html.Tr([
                html.Th("Metric"),
                html.Th("Mean"),
                html.Th("Std"),
                html.Th("Min"),
                html.Th("Max"),
                html.Th("Median"),
                html.Th("N")
            ])
        ]),
        html.Tbody(summary_stats)
    ], className="benchmark-table")

def create_benchmark_bar_chart(benchmark_chart_data):
    if not benchmark_chart_data or not benchmark_chart_data["Metric"]:
        return None
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=benchmark_chart_data["Metric"],
        y=benchmark_chart_data["Mean"],
        error_y=dict(type='data', array=benchmark_chart_data["Std"]),
        marker_color="#A3B18A",
        name="Mean ± Std"
    ))
    fig.update_layout(
        title="Benchmark Metrics (Mean ± Std)",
        yaxis_title="Score",
        height=220,
        margin={"l":30,"r":10,"t":40,"b":40},
        plot_bgcolor="#f9fafb",
        paper_bgcolor="#f9fafb",
    )
    return fig

# Benchmark tab filters
benchmark_filters = html.Div([
    html.H4("Benchmark Analysis Settings", className="sidebar-title"),

    # Analysis Type Selection
    html.Label("Analysis Type:", className="sidebar-label"),
    dcc.Dropdown(
        id="benchmark-analysis-type",
        options=[
            {"label": "Study Rankings", "value": "rankings"},
            {"label": "Quality Score Analytics", "value": "analytics"},
            {"label": "Performance Gaps", "value": "gaps"}
        ],
        value="rankings",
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
        value="trends",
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
        options=filter_options['years_options'], # type: ignore
        value="all",
        clearable=False,
        style={"marginBottom": "10px"}
    ),

    html.Label("ML Category:", className="sidebar-label"),
    dcc.Dropdown(
        id="benchmark-ml-filter",
        options=filter_options['ml_category_options'], # type: ignore
        value="all",
        clearable=False,
        style={"marginBottom": "10px"}
    ),

    html.Label("Taxa Order:", className="sidebar-label"),
    dcc.Dropdown(
        id="benchmark-taxa-filter",
        options=filter_options['taxa_options'], # type: ignore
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

