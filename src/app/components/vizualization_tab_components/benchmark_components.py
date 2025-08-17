from dash import html

# Benchmark summary table and chart logic
import plotly.graph_objects as go
from dash import html, dcc
from src.app.components.data.data_processing import get_data_processor, get_processed_data, get_filter_options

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

    # Data & Metric
    html.Div([
        html.Label("Metric:", className="sidebar-label"),
        dcc.Dropdown(
            id="benchmark-metric",
            value="F1 Score",
            clearable=False,
            options=[{"label": m, "value": m} for m in ["Accuracy","Precision","Recall","F1 Score","Specificity","UAR"]],
            style={"marginBottom": "6px"}
        ),
        dcc.RadioItems(
            id="benchmark-agg",
            value="mean",
            options=[{"label":"Mean","value":"mean"},{"label":"Median","value":"median"}],
            inline=True,
            style={"marginBottom": "10px"}
        ),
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
            style={"marginBottom": "10px"}
        ),
        html.Label("Analysis Type:", className="sidebar-label"),
        dcc.Dropdown(
            id="benchmark-analysis-type",
            options=[
                {"label": "Study Rankings", "value": "rankings"},
                {"label": "Quality Score Analytics", "value": "analytics"},
                {"label": "Performance Gaps", "value": "gaps"}
            ],
            value="rankings",
            clearable=False
        ),
    ], className="sidebar-group"),

    # Grouping & Labels
    html.Div([
        html.Label("Group By:", className="sidebar-label"),
        dcc.Dropdown(
            id="benchmark-y-field",
            value="Study",
            clearable=False,
            options=[
              {"label": "Study", "value": "Study"},
              {"label": "Dataset", "value": "Dataset"},
              {"label": "Model", "value": "Model"},
            ],
            style={"marginBottom": "10px"}
        ),
        html.Label("Label Mode:", className="sidebar-label"),
        dcc.Dropdown(
            id="benchmark-label-mode",
            value="authors_year",
            clearable=False,
            options=[
              {"label": "Authors (Year)", "value": "authors_year"},
              {"label": "First Author (Year)", "value": "first_author_year"},
              {"label": "Study ID", "value": "study_id"},
              {"label": "Abbrev Title (Year)", "value": "title_abbrev_year"},
              {"label": "Dataset · Model", "value": "dataset_model"},
            ]
        ),
    ], className="sidebar-group"),

    # Sorting & Limits
    html.Div([
        html.Label("Sorting & Top-K:", className="sidebar-label"),
        dcc.RadioItems(
            id="benchmark-sort-order",
            value="desc",
            options=[{"label":"Highest first","value":"desc"},{"label":"Lowest first","value":"asc"}],
            inline=True,
            style={"marginBottom": "6px"}
        ),
        dcc.Slider(
            id="benchmark-topk",
            min=5,
            max=50,
            step=1,
            value=20,
            marks=None,
            tooltip={"placement":"bottom","always_visible":False}
        ),
    ], className="sidebar-group"),

    # Display
    html.Div([
        html.Label("Display:", className="sidebar-label"),
        dcc.Checklist(
            id="benchmark-horizontal",
            value=["on"], options=[{"label":"Horizontal bars","value":"on"}], inline=True,
            style={"marginBottom": "4px"}
        ),
        dcc.Checklist(
            id="benchmark-errorbars",
            value=["on"], options=[{"label":"Show std/iqr error bars","value":"on"}], inline=True
        ),
    ], className="sidebar-group"),

    # Metric Selection for Trends
    html.Div([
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
            clearable=False
        ),
    ], className="sidebar-group"),

    html.Hr(),

    # Data Filters
    html.H5("Filter Data:", className="sidebar-subtitle"),

    html.Div([
        html.Label("Year:", className="sidebar-label"),
        dcc.Dropdown(
            id="benchmark-year-filter",
            options=get_filter_options()['years_options'], # type: ignore
            value="all",
            clearable=False
        ),
    ], className="sidebar-group"),

    html.Div([
        html.Label("ML Category:", className="sidebar-label"),
        dcc.Dropdown(
            id="benchmark-ml-filter",
            options=get_filter_options()['ml_category_options'], # type: ignore
            value="all",
            clearable=False
        ),
    ], className="sidebar-group"),

    html.Div([
        html.Label("Taxa Order:", className="sidebar-label"),
        dcc.Dropdown(
            id="benchmark-taxa-filter",
            options=get_filter_options()['taxa_options'], # type: ignore
            value="all",
            clearable=False
        ),
    ], className="sidebar-group"),

    # Study Selection for Radar Chart
    html.Div([
        html.Label("Select Studies (for Radar Chart):", className="sidebar-label"),
        dcc.Dropdown(
            id="benchmark-study-selection",
            options=[],  # Will be populated by callback
            value=[],
            multi=True,
            clearable=True,
            placeholder="Select studies to compare..."
        ),
    ], className="sidebar-group"),

    html.Hr(),

    # (Export controls moved next to the graph to avoid duplicate IDs)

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
            dcc.Graph(
                id="benchmark-figure",
                style={"height": "640px"},
                config={"displayModeBar": True}
            ),
            html.Div([
                html.Button("Download PNG", id="btn-benchmark-png", className="linklike"),
                html.Button("Download CSV", id="btn-benchmark-csv", className="linklike", style={"marginLeft": "8px"}),
                dcc.Store(id="benchmark-export-store"),
                dcc.Download(id="download-benchmark-csv"),
                html.Div(id="benchmark-png-dummy", style={"display": "none"}),
            ], style={"margin": "6px 0 10px"}),
            html.Div(id="benchmark-table-area")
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
