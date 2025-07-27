from dash import html
import plotly.graph_objects as go

def create_benchmark_summary_table(summary_stats):
    if not summary_stats:
        return html.Table([
            html.Thead([
                html.Tr([
                    html.Th("Metric"),
                    html.Th("Mean"),
                    # html.Th("Std"),
                    html.Th("Min"),
                    html.Th("Max"),
                    # html.Th("Median"),
                    html.Th("Count")
                ])
            ]),
            html.Tbody([html.Tr([html.Td("No benchmark data available.", colSpan=7)])])
        ], className="benchmark-table")
    return html.Table([
        html.Thead([
            html.Tr([
                html.Th("Metric"),
                html.Th("Mean"),
                # html.Th("Std"),
                html.Th("Min"),
                html.Th("Max"),
                # html.Th("Median"),
                html.Th("Count")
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
        # error_y=dict(type='data', array=benchmark_chart_data["Std"]),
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
