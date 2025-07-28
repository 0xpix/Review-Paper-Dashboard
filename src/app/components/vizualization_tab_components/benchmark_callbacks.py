from dash import Input, Output, html, dash_table
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from src.app.app import app
from src.app.components.data.data_processing import get_data_processor, get_processed_data, get_filter_options
import warnings
warnings.filterwarnings('ignore')

# Quality metrics columns
QUALITY_METRICS = ['Accuracy', 'Precision', 'Recall', 'F1 Score', 'Specificity', 'UAR']

def prepare_quality_data():
    """Prepare data with quality metrics for analysis"""
    quality_data = get_processed_data().copy()

    # Convert quality metrics to numeric, handling NaN values
    for metric in QUALITY_METRICS:
        if metric in quality_data.columns:
            quality_data[metric] = pd.to_numeric(quality_data[metric], errors='coerce')

    # Add overall quality score (average of available metrics)
    available_metrics = [col for col in QUALITY_METRICS if col in quality_data.columns]
    if available_metrics:
        quality_data['Overall_Quality'] = quality_data[available_metrics].mean(axis=1, skipna=True)
    else:
        quality_data['Overall_Quality'] = np.nan

    return quality_data

@app.callback(
    Output("benchmark-study-selection", "options"),
    [
        Input("benchmark-year-filter", "value"),
        Input("benchmark-ml-filter", "value"),
        Input("benchmark-taxa-filter", "value")
    ]
)
def update_study_options(year_filter, ml_filter, taxa_filter):
    """Update study selection dropdown based on filters"""
    try:
        quality_data = prepare_quality_data()

        # Apply filters
        filtered_data = quality_data.copy()

        if year_filter != "all":
            filtered_data = filtered_data[filtered_data["Year"] == year_filter]
        if ml_filter != "all":
            filtered_data = filtered_data[filtered_data["ML Algorithm Category"] == ml_filter]
        if taxa_filter != "all":
            filtered_data = filtered_data[filtered_data["Taxa Order List"] == taxa_filter]

        # Filter to studies with quality data
        # Remove rows without any quality data
        quality_cols = [col for col in QUALITY_METRICS if col in filtered_data.columns]
        if quality_cols:
            has_quality_data = filtered_data[quality_cols].notna().any(axis=1)
            filtered_data = filtered_data[has_quality_data]

        # Create options with study ID and title
        options = []
        for _, row in filtered_data.iterrows():
            title = str(row.get('Title', 'Unknown'))
            if len(title) > 60:
                title = title[:60] + "..."

            study_id = row.get('id', 0)
            if pd.notna(study_id):
                label = f"Study {study_id}: {title}"
                options.append({"label": label, "value": int(study_id)})

        return options[:20]  # Limit to 20 studies for performance
    except Exception as e:
        print(f"Error updating study options: {e}")
        return []

@app.callback(
    Output("benchmark-chart-loading", "children"),
    [
        Input("benchmark-viz-type", "value"),
        Input("benchmark-metric-filter", "value"),
        Input("benchmark-year-filter", "value"),
        Input("benchmark-ml-filter", "value"),
        Input("benchmark-taxa-filter", "value"),
        Input("benchmark-study-selection", "value")
    ]
)
def update_benchmark_chart(viz_type, metric_filter, year_filter, ml_filter, taxa_filter, selected_studies):
    """Update benchmark chart based on selected visualization type"""
    try:
        quality_data = prepare_quality_data()

        # Apply filters
        filtered_data = quality_data.copy()

        if year_filter != "all":
            filtered_data = filtered_data[filtered_data["Year"] == year_filter]
        if ml_filter != "all":
            filtered_data = filtered_data[filtered_data["ML Algorithm Category"] == ml_filter]
        if taxa_filter != "all":
            filtered_data = filtered_data[filtered_data["Taxa Order List"] == taxa_filter]

        # Remove rows without any quality data
        quality_cols = [col for col in QUALITY_METRICS if col in filtered_data.columns]
        if quality_cols:
            has_quality_data = filtered_data[quality_cols].notna().any(axis=1)
            filtered_data = filtered_data[has_quality_data]


        if filtered_data.empty:
            fig = create_no_data_figure("No data available with the selected filters")
        elif viz_type == "radar":
            fig = create_radar_chart(filtered_data, selected_studies)
        elif viz_type == "heatmap":
            fig = create_quality_heatmap(filtered_data)
        elif viz_type == "trends":
            fig = create_trends_chart(filtered_data, metric_filter)
        elif viz_type == "comparative":
            fig = create_comparative_chart(filtered_data, metric_filter)
        elif viz_type == "rankings_viz":
            fig = create_rankings_chart(filtered_data)
        elif viz_type == "gaps_viz":
            fig = create_gaps_chart(filtered_data)
        else:
            fig = create_no_data_figure("Please select a visualization type")
        from dash import dcc
        return dcc.Loading(
            id="benchmark-chart-loading-inner",
            type="circle",
            children=[dcc.Graph(figure=fig, id="benchmark-chart")]
        )

    except Exception as e:
        print(f"Error in benchmark chart: {e}")
        return create_no_data_figure(f"Error: {str(e)}")

@app.callback(
    Output("benchmark-table-loading", "children"),
    [
        Input("benchmark-analysis-type", "value"),
        Input("benchmark-year-filter", "value"),
        Input("benchmark-ml-filter", "value"),
        Input("benchmark-taxa-filter", "value")
    ]
)
def update_benchmark_table(analysis_type, year_filter, ml_filter, taxa_filter):
    """Update benchmark table based on analysis type"""
    try:
        quality_data = prepare_quality_data()

        # Apply filters
        filtered_data = quality_data.copy()

        if year_filter != "all":
            filtered_data = filtered_data[filtered_data["Year"] == year_filter]
        if ml_filter != "all":
            filtered_data = filtered_data[filtered_data["ML Algorithm Category"] == ml_filter]
        if taxa_filter != "all":
            filtered_data = filtered_data[filtered_data["Taxa Order List"] == taxa_filter]

        # Remove rows without any quality data
        quality_cols = [col for col in QUALITY_METRICS if col in filtered_data.columns]
        if quality_cols:
            has_quality_data = filtered_data[quality_cols].notna().any(axis=1)
            filtered_data = filtered_data[has_quality_data]


        if filtered_data.empty:
            table = html.Div("No data available", className="no-data-message")
        elif analysis_type == "rankings":
            table = create_rankings_table(filtered_data)
        elif analysis_type == "gaps":
            table = create_gaps_table(filtered_data)
        else:
            table = create_summary_table(filtered_data)
        from dash import dcc
        return dcc.Loading(
            id="benchmark-table-loading-inner",
            type="circle",
            children=[table]
        )

    except Exception as e:
        print(f"Error in benchmark table: {e}")
        return html.Div(f"Error: {str(e)}", className="error-message")

def create_no_data_figure(message):
    """Create a figure with no data message"""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        x=0.5, y=0.5,
        xref="paper", yref="paper",
        showarrow=False,
        font=dict(size=16)
    )
    fig.update_layout(
        height=600,
        showlegend=False,
        plot_bgcolor='white',
        paper_bgcolor='white'
    )
    return fig

def create_radar_chart(data, selected_studies):
    """Create radar chart for selected studies"""
    if not selected_studies:
        return create_no_data_figure("Please select studies to compare")

    fig = go.Figure()

    # Get data for selected studies
    selected_data = data[data['id'].isin(selected_studies)]

    if selected_data.empty:
        return create_no_data_figure("Selected studies not found in filtered data")

    colors = px.colors.qualitative.Set3

    for i, (_, study) in enumerate(selected_data.iterrows()):
        values = []
        metrics = []

        for metric in QUALITY_METRICS:
            if metric in study and pd.notna(study[metric]):
                values.append(float(study[metric]))
                metrics.append(metric)

        if values:
            # Close the radar chart
            values.append(values[0])
            metrics.append(metrics[0])

            title = str(study.get('Title', 'Unknown'))
            if len(title) > 30:
                title = title[:30] + "..."

            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=metrics,
                fill='toself',
                name=f"Study {study.get('id', 'N/A')}: {title}",
                line_color=colors[i % len(colors)]
            ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1]
            )
        ),
        showlegend=True,
        title="Quality Metrics Comparison",
        height=600
    )

    return fig

def create_quality_heatmap(data):
    """Create heatmap of quality scores across studies"""
    # Prepare data for heatmap
    heatmap_data = data[['id', 'Title'] + QUALITY_METRICS].copy()
    heatmap_data = heatmap_data.dropna(subset=QUALITY_METRICS, how='all')

    if heatmap_data.empty:
        return create_no_data_figure("No quality data available for heatmap")

    # Limit to top 20 studies for readability
    heatmap_data = heatmap_data.head(20)

    # Create study labels
    study_labels = []
    for _, row in heatmap_data.iterrows():
        title = str(row.get('Title', 'Unknown'))
        if len(title) > 40:
            title = title[:40] + "..."
        study_labels.append(f"Study {row.get('id', 'N/A')}: {title}")

    # Prepare matrix
    matrix = heatmap_data[QUALITY_METRICS].values

    fig = go.Figure(data=go.Heatmap(
        z=matrix,
        x=QUALITY_METRICS,
        y=study_labels,
        colorscale='Viridis',
        showscale=True,
        zmin=0,
        zmax=1
    ))

    fig.update_layout(
        title="Quality Scores Heatmap",
        xaxis_title="Quality Metrics",
        yaxis_title="Studies",
        height=600,
        margin=dict(l=300, r=40, t=60, b=60)
    )

    return fig

def create_trends_chart(data, metric_filter):
    """Create trends over time chart"""
    if metric_filter == "all":
        metrics_to_plot = QUALITY_METRICS
    else:
        metrics_to_plot = [metric_filter]

    # Group by year and calculate mean
    yearly_trends = data.groupby('Year')[metrics_to_plot].mean().reset_index()

    fig = go.Figure()

    colors = px.colors.qualitative.Set3

    for i, metric in enumerate(metrics_to_plot):
        if metric in yearly_trends.columns:
            fig.add_trace(go.Scatter(
                x=yearly_trends['Year'],
                y=yearly_trends[metric],
                mode='lines+markers',
                name=metric,
                line=dict(color=colors[i % len(colors)], width=3),
                marker=dict(size=8)
            ))

    fig.update_layout(
        title="Quality Metrics Trends Over Time",
        xaxis_title="Year",
        yaxis_title="Average Score",
        height=600,
        showlegend=True,
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')

    return fig

def create_comparative_chart(data, metric_filter):
    """Create comparative analysis by ML category"""
    if metric_filter == "all":
        metric = 'Overall_Quality'
    else:
        metric = metric_filter

    if metric not in data.columns:
        return create_no_data_figure(f"Metric {metric} not available")

    # Filter out NaN values
    plot_data = data.dropna(subset=[metric])

    if plot_data.empty:
        return create_no_data_figure(f"No data available for {metric}")

    fig = go.Figure()

    # Create box plot by ML category
    for category in plot_data['ML Algorithm Category'].unique():
        if pd.notna(category):
            category_data = plot_data[plot_data['ML Algorithm Category'] == category]
            fig.add_trace(go.Box(
                y=category_data[metric],
                name=str(category),
                boxpoints='all',
                jitter=0.3,
                pointpos=-1.8
            ))

    fig.update_layout(
        title=f"Comparative Analysis: {metric} by ML Category",
        xaxis_title="ML Algorithm Category",
        yaxis_title=metric,
        height=600,
        showlegend=False,
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    return fig

def create_rankings_chart(data):
    """Create rankings visualization"""
    # Sort by overall quality
    ranked_data = data.dropna(subset=['Overall_Quality']).sort_values('Overall_Quality', ascending=False).head(15)

    if ranked_data.empty:
        return create_no_data_figure("No studies with overall quality scores")

    # Create study labels
    study_labels = []
    for _, row in ranked_data.iterrows():
        title = str(row.get('Title', 'Unknown'))
        if len(title) > 30:
            title = title[:30] + "..."
        study_labels.append(f"Study {row.get('id', 'N/A')}")

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=ranked_data['Overall_Quality'],
        y=study_labels,
        orientation='h',
        marker_color='lightblue',
        text=ranked_data['Overall_Quality'].round(3),
        textposition='auto'
    ))

    fig.update_layout(
        title="Top 15 Studies by Overall Quality Score",
        xaxis_title="Overall Quality Score",
        yaxis_title="Studies",
        height=600,
        margin=dict(l=150, r=40, t=60, b=60),
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    return fig

def create_gaps_chart(data):
    """Create performance gaps visualization"""
    # Calculate missing data percentage for each metric
    total_studies = len(data)
    gaps_data = []

    for metric in QUALITY_METRICS:
        if metric in data.columns:
            missing_count = data[metric].isna().sum()
            missing_pct = (missing_count / total_studies) * 100
            avg_score = data[metric].mean() if not data[metric].isna().all() else 0

            gaps_data.append({
                'Metric': metric,
                'Missing_Percentage': missing_pct,
                'Average_Score': avg_score,
                'Studies_Available': total_studies - missing_count
            })

    gaps_df = pd.DataFrame(gaps_data)

    if gaps_df.empty:
        return create_no_data_figure("No gap analysis data available")

    fig = go.Figure()

    # Missing data percentage
    fig.add_trace(go.Bar(
        x=gaps_df['Metric'],
        y=gaps_df['Missing_Percentage'],
        name='Missing Data %',
        marker_color='lightcoral'
    ))

    fig.update_layout(
        title="Performance Reporting Gaps by Metric",
        xaxis_title="Quality Metrics",
        yaxis_title="Missing Data Percentage",
        height=600,
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    return fig

def create_rankings_table(data):
    """Create rankings table"""
    # Sort by overall quality
    ranked_data = data.dropna(subset=['Overall_Quality']).sort_values('Overall_Quality', ascending=False)

    if ranked_data.empty:
        return html.Div("No ranking data available", className="no-data-message")

    # Prepare table data
    table_data = []
    for i, (_, row) in enumerate(ranked_data.head(10).iterrows()):
        title = str(row.get('Title', 'Unknown'))
        if len(title) > 60:
            title = title[:60] + "..."

        table_data.append({
            'Rank': i + 1,
            'Study_ID': row.get('id', 'N/A'),
            'Title': title,
            'Overall_Quality': round(row.get('Overall_Quality', 0), 3),
            'ML_Category': row.get('ML Algorithm Category', 'Unknown'),
            'Year': row.get('Year', 'Unknown')
        })

    return html.Div([
        html.H4("Top 10 Studies by Overall Quality Score", className="table-title"),
        dash_table.DataTable(
            data=table_data,
            columns=[
                {"name": "Rank", "id": "Rank"},
                {"name": "Study ID", "id": "Study_ID"},
                {"name": "Title", "id": "Title"},
                {"name": "Overall Quality", "id": "Overall_Quality"},
                {"name": "ML Category", "id": "ML_Category"},
                {"name": "Year", "id": "Year"}
            ],
            style_cell={'textAlign': 'left', 'padding': '10px'},
            style_header={'backgroundColor': 'lightblue', 'fontWeight': 'bold'},
            style_data_conditional=[
                {
                    'if': {'row_index': 0},
                    'backgroundColor': '#FFD700' # type: ignore
                }
            ]
        )
    ])

def create_gaps_table(data):
    """Create gaps analysis table"""
    gaps_data = []
    total_studies = len(data)

    for metric in QUALITY_METRICS:
        if metric in data.columns:
            available_count = data[metric].notna().sum()
            missing_count = data[metric].isna().sum()
            avg_score = data[metric].mean() if available_count > 0 else 0

            gaps_data.append({
                'Metric': metric,
                'Available_Studies': available_count,
                'Missing_Studies': missing_count,
                'Coverage_Percentage': round((available_count / total_studies) * 100, 1),
                'Average_Score': round(avg_score, 3) if not np.isnan(avg_score) else 'N/A'
            })

    return html.Div([
        html.H4("Quality Metrics Coverage Analysis", className="table-title"),
        dash_table.DataTable(
            data=gaps_data,
            columns=[
                {"name": "Metric", "id": "Metric"},
                {"name": "Available Studies", "id": "Available_Studies"},
                {"name": "Missing Studies", "id": "Missing_Studies"},
                {"name": "Coverage %", "id": "Coverage_Percentage"},
                {"name": "Average Score", "id": "Average_Score"}
            ],
            style_cell={'textAlign': 'left', 'padding': '10px'},
            style_header={'backgroundColor': 'lightgreen', 'fontWeight': 'bold'},
        )
    ])

def create_summary_table(data):
    """Create summary statistics table"""
    summary_data = []

    for metric in QUALITY_METRICS:
        if metric in data.columns and data[metric].notna().any():
            metric_data = data[metric].dropna()
            summary_data.append({
                'Metric': metric,
                'Count': len(metric_data),
                'Mean': round(metric_data.mean(), 3),
                'Std': round(metric_data.std(), 3),
                'Min': round(metric_data.min(), 3),
                'Max': round(metric_data.max(), 3)
            })

    return html.Div([
        html.H4("Quality Metrics Summary Statistics", className="table-title"),
        dash_table.DataTable(
            data=summary_data,
            columns=[
                {"name": "Metric", "id": "Metric"},
                {"name": "Count", "id": "Count"},
                {"name": "Mean", "id": "Mean"},
                {"name": "Std Dev", "id": "Std"},
                {"name": "Min", "id": "Min"},
                {"name": "Max", "id": "Max"}
            ],
            style_cell={'textAlign': 'left', 'padding': '10px'},
            style_header={'backgroundColor': 'lightcyan', 'fontWeight': 'bold'},
        )
    ])
