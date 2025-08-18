from dash import Input, Output, State, html, dcc, dash_table
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from src.app.app import app
from src.app.components.data.data_processing import get_data_processor, get_processed_data, get_filter_options
import warnings
warnings.filterwarnings('ignore')
@app.callback(
    Output("section-metric", "style"),
    Output("section-agg", "style"),
    Output("section-label-mode", "style"),
    Output("section-heatmap-xdim", "style"),
    Output("section-sorting", "style"),
    Output("section-display", "style"),
    Output("section-radar", "style"),
    Input("benchmark-viz-type", "value")
)
def toggle_benchmark_sections(viz):
    hide = {"display": "none"}
    show = {}

    metric_style = hide
    agg_style = hide
    label_style = hide
    heatmap_style = hide
    sorting_style = hide
    display_style = hide
    radar_style = hide

    if viz == "trends":
        metric_style = show
    elif viz == "heatmap":
        metric_style = show
        agg_style = show
        label_style = show
        heatmap_style = show
    elif viz == "rankings_viz":
        # Rankings driven by selected metric; show agg/sorting/display and label mode
        metric_style = show
        agg_style = show
        sorting_style = show
        display_style = show
        label_style = show
    elif viz == "comparative":
        metric_style = show
    elif viz == "radar":
        radar_style = show
    elif viz == "gaps_viz":
        pass

    return metric_style, agg_style, label_style, heatmap_style, sorting_style, display_style, radar_style


# Quality metrics columns
QUALITY_METRICS = ['Accuracy', 'Precision', 'Recall', 'F1 Score', 'Specificity', 'UAR']

def ensure_cols(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    for c in cols:
        if c not in df.columns:
            df[c] = ""
    return df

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


# -----------------------
# Label helpers (short, readable)
# -----------------------
def _first_author(authors: str) -> str:
    if not isinstance(authors, str) or not authors.strip():
        return "Unknown"
    first = authors.split(";")[0].split(",")[0].strip()
    return first if first else "Unknown"


def make_label(row, mode: str):
    title = (row.get("Title") or "").strip()
    year_raw = row.get("Year")
    year = int(year_raw) if str(year_raw).isdigit() else ""
    authors = (row.get("Authors") or "").strip()
    study_id = row.get("id", "")
    dataset = (row.get("Dataset") or "").strip()
    model = (row.get("Model") or "").strip()

    if mode == "authors_year":
        return f"{authors} ({year})" if authors else f"Study {study_id} ({year})"
    if mode == "first_author_year":
        return f"{_first_author(authors)} et al. ({year})"
    if mode == "study_id":
        return f"Study {study_id}"
    if mode == "title_abbrev_year":
        abbr = (title[:40] + "…") if len(title) > 40 else title
        return f"{abbr} ({year})" if year else abbr
    if mode == "dataset_model":
        return f"{dataset} · {model}".strip(" ·")
    return f"Study {study_id}"


# -----------------------
# Aggregation helper
# -----------------------
def aggregate_benchmark(df, group_field: str, metric: str, agg: str):
    # Map UI field to column key
    mapping = {"Study": "id", "Dataset": "Dataset", "Model": "Model"}
    g = mapping.get(group_field, "id")
    if metric not in df.columns:
        # create empty structure
        out = pd.DataFrame(columns=[g, "value", "err", "Title", "Authors", "Year", "Dataset", "Model", "id"]).reset_index(drop=True)
        return out

    # ensure numeric and drop nans for this metric
    series = pd.to_numeric(df[metric], errors='coerce')
    df = df.assign(**{metric: series})
    df_nonan = df.dropna(subset=[metric])
    if df_nonan.empty:
        out = pd.DataFrame(columns=[g, "value", "err", "Title", "Authors", "Year", "Dataset", "Model", "id"]).reset_index(drop=True)
        return out

    grouped = df_nonan.groupby(g)[metric]
    if agg == "median":
        values = grouped.median()
        spread = df_nonan.groupby(g)[metric].apply(lambda s: (s.quantile(0.75) - s.quantile(0.25)) / 2)
    else:
        values = grouped.mean()
        spread = grouped.std()

    out = values.rename("value").to_frame()
    out["err"] = spread.fillna(0)
    meta_cols = [c for c in ["Title", "Authors", "Year", "Dataset", "Model", "id"] if c in df_nonan.columns]
    # attach first occurrence meta
    out = out.join(df_nonan.groupby(g)[meta_cols].first(), how="left")
    return out.reset_index(names=[g])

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

# Removed dynamic chart insertion; the static graph is updated by render_benchmark_chart


# -----------------------
# Main benchmark figure (aggregated rankings) and export store
# -----------------------
@app.callback(
    Output("benchmark-figure", "figure"),
    Output("benchmark-export-store", "data"),
    Output("benchmark-table-area", "children"),
    Input("benchmark-viz-type", "value"),
    Input("benchmark-metric", "value"),
    Input("benchmark-agg", "value"),
    Input("benchmark-label-mode", "value"),
    Input("benchmark-sort-order", "value"),
    Input("benchmark-topk", "value"),
    Input("benchmark-horizontal", "value"),
    Input("benchmark-errorbars", "value"),
    Input("benchmark-year-filter", "value"),
    Input("benchmark-ml-filter", "value"),
    Input("benchmark-taxa-filter", "value"),
    Input("benchmark-study-selection", "value"),
    Input("benchmark-heatmap-xdim", "value"),
    prevent_initial_call=False
)
def render_benchmark_chart(viz_type, metric, agg, label_mode, order, topk, horiz, errbars,
                           year_filter, ml_filter, taxa_filter, selected_studies, heatmap_xdim):
    try:
        df = prepare_quality_data()
        df = ensure_cols(df, ["Title", "Authors", "Year", "Dataset", "Model", "id"])  # guard columns

        # Apply filters
        df_f = df.copy()
        if year_filter != "all":
            df_f = df_f[df_f["Year"] == year_filter]
        if ml_filter != "all":
            df_f = df_f[df_f["ML Algorithm Category"] == ml_filter]
        if taxa_filter != "all":
            df_f = df_f[df_f["Taxa Order List"] == taxa_filter]

        export_df = pd.DataFrame()

        # For charts that require a single metric, pick a safe metric if "all" or invalid was chosen
        def pick_metric(default_order: list[str]) -> str | None:
            for m in default_order:
                if m in df_f.columns:
                    return m
            return None

        if viz_type == "heatmap":
            # enforce single metric for heatmap
            use_metric = metric if metric in QUALITY_METRICS else pick_metric(QUALITY_METRICS)
            if not use_metric:
                empty_fig = create_no_data_figure("No quality metrics available for heatmap")
                return empty_fig, {"columns": [], "data": []}, None
            fig, export_df = build_heatmap(df_f, label_mode, heatmap_xdim, use_metric, agg)
            payload = {"columns": list(export_df.columns), "data": export_df.to_dict("records")}
            return fig, payload, None
        elif viz_type == "radar":
            fig = create_radar_chart(df_f, selected_studies)
            if selected_studies:
                export_df = df_f[df_f['id'].isin(selected_studies)][['id', 'Title'] + QUALITY_METRICS]
            payload = {"columns": list(export_df.columns), "data": export_df.to_dict("records")}
            return fig, payload, None
        elif viz_type == "trends":
            # trends: allow "all" to show multiple lines; otherwise single metric
            chosen = metric if metric in QUALITY_METRICS else "all"
            fig = create_trends_chart(df_f, chosen)
            if chosen == "all":
                export_df = df_f.groupby('Year')[QUALITY_METRICS].mean().reset_index()
            else:
                export_df = df_f.groupby('Year')[[chosen]].mean().reset_index()
            payload = {"columns": list(export_df.columns), "data": export_df.to_dict("records")}
            return fig, payload, None
        elif viz_type == "comparative":
            # comparative: if metric is "all", use Overall_Quality; else use selected metric
            m = 'Overall_Quality' if metric not in QUALITY_METRICS else metric
            fig = create_comparative_chart(df_f, m)
            if m in df_f.columns:
                export_df = df_f[['ML Algorithm Category', m]].dropna()
            payload = {"columns": list(export_df.columns) if not export_df.empty else ['ML Algorithm Category', m] if m in df_f.columns else [],
                       "data": export_df.to_dict("records")}
            return fig, payload, None
        elif viz_type == "rankings_viz":
            fig = create_rankings_chart(df_f, label_mode)
            # Build export from the same aggregated-by-study data used in the chart
            ranked = ensure_cols(df_f.copy(), ["Title", "Authors", "Year", "Dataset", "Model", "id"])\
                .dropna(subset=['Overall_Quality'])
            if ranked.empty:
                return fig, {"columns": [], "data": []}, None
            grouped = ranked.groupby('id', as_index=False).agg({
                'Overall_Quality': 'mean',
                'Title': 'first',
                'Authors': 'first',
                'Year': 'first',
                'Dataset': 'first',
                'Model': 'first'
            })
            grouped = grouped.sort_values('Overall_Quality', ascending=False).head(15)
            grouped["label"] = grouped.apply(lambda r: make_label(r, label_mode), axis=1)
            export_df = grouped[['label', 'id', 'Title', 'Overall_Quality']]
            payload = {"columns": list(export_df.columns), "data": export_df.to_dict("records")}
            return fig, payload, None
        elif viz_type == "gaps_viz":
            fig = create_gaps_chart(df_f)
            gaps = []
            total = len(df_f)
            for m in QUALITY_METRICS:
                if m in df_f.columns:
                    avail = df_f[m].notna().sum()
                    miss = df_f[m].isna().sum()
                    avg = df_f[m].mean() if avail > 0 else np.nan
                    gaps.append({
                        'Metric': m,
                        'Available_Studies': avail,
                        'Missing_Studies': miss,
                        'Coverage_Percentage': round((avail/total)*100, 1) if total else 0,
                        'Average_Score': round(avg, 3) if pd.notna(avg) else 'N/A'
                    })
            export_df = pd.DataFrame(gaps)
            payload = {"columns": list(export_df.columns), "data": export_df.to_dict("records")}
            return fig, payload, None

        # Default bar/rankings figure requires a single metric
        use_metric = metric if metric in QUALITY_METRICS else pick_metric(QUALITY_METRICS)
        if not use_metric:
            empty_fig = create_no_data_figure("No quality metrics available")
            return empty_fig, {"columns": [], "data": []}, None
        # Default group-by is Study (id)
        data = aggregate_benchmark(df_f, "Study", use_metric, agg)
        if not data.empty:
            data["label"] = data.apply(lambda r: make_label(r, label_mode), axis=1)
        else:
            data["label"] = []

        # sort and top-k
        ascending = (order == "asc")
        data = data.sort_values("value", ascending=ascending)
        if topk is not None:
            try:
                k = int(topk)
            except Exception:
                k = 20
            data = data.head(k)

        fig = go.Figure()
        show_err = ("on" in (errbars or [])) and ("err" in data.columns)
        error_kw = dict(type="data", array=data["err"]) if show_err else None

        if "on" in (horiz or []):
            fig.add_trace(go.Bar(x=data["value"], y=data["label"], orientation="h", error_x=error_kw))
            hovertemplate = (
                "<b>%{customdata[0]}</b><br>" +
                f"{use_metric}: %{{x:.3f}}<br>" +
                "Authors: %{customdata[1]}<br>" +
                "Year: %{customdata[2]}<br>" +
                "Dataset: %{customdata[3]}<br>" +
                "Model: %{customdata[4]}<extra></extra>"
            )
            fig.update_layout(yaxis=dict(automargin=True))
        else:
            fig.add_trace(go.Bar(x=data["label"], y=data["value"], error_y=error_kw))
            hovertemplate = (
                "<b>%{customdata[0]}</b><br>" +
                f"{use_metric}: %{{y:.3f}}<br>" +
                "Authors: %{customdata[1]}<br>" +
                "Year: %{customdata[2]}<br>" +
                "Dataset: %{customdata[3]}<br>" +
                "Model: %{customdata[4]}<extra></extra>"
            )
            fig.update_xaxes(tickangle=45, automargin=True)

        # hovers
        custom_cols = ["Title", "Authors", "Year", "Dataset", "Model"]
        for c in custom_cols:
            if c not in data.columns:
                data[c] = ""
        fig.update_traces(hovertemplate=hovertemplate, customdata=data[custom_cols].values)

        fig.update_layout(
            title=f"{use_metric} — {agg.title()} by Study",
            paper_bgcolor="white",
            plot_bgcolor="white",
            margin=dict(l=140, r=40, t=60, b=60)
        )
        fig.update_yaxes(automargin=True)

        export_payload = {"columns": list(data.columns), "data": data.to_dict("records")}

        if data.empty:
            empty_fig = create_no_data_figure("No data available for the selected settings")
            return empty_fig, export_payload, None

        # Optional summary removed for simplicity; can be reintroduced as needed
        return fig, export_payload, None
    except Exception as e:
        fig = create_no_data_figure(f"Error: {e}")
        return fig, {"columns": [], "data": []}, None


# -----------------------
# CSV export callback
# -----------------------
@app.callback(
    Output("download-benchmark-csv", "data"),
    Input("btn-benchmark-csv", "n_clicks"),
    State("benchmark-export-store", "data"),
    prevent_initial_call=True
)
def download_benchmark_csv(n, payload):
    import pandas as pd
    if not payload or not payload.get("columns"):
        return {"content": "No data", "filename": "benchmark.csv", "type": "text/csv"}
    df = pd.DataFrame(payload["data"], columns=payload["columns"])
    return {"content": df.to_csv(index=False), "filename": "benchmark.csv", "type": "text/csv"}

## Obsolete dynamic table callback removed; table content is provided by main render_benchmark_chart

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

def build_heatmap(df: pd.DataFrame, label_mode: str, xdim: str | None, metric: str, agg: str):
    """Build a heatmap figure.
    Rows: label (from label_mode)
    Cols: safe x dimension (ML Algorithm Category, Dataset, Model, or Year)
    Values: selected metric aggregated per (label, xdim)
    Returns: (figure, export_dataframe)
    """
    # Determine xdim fallback chain
    candidates = [xdim] if xdim else []
    for c in ["ML Algorithm Category", "Dataset", "Model", "Year"]:
        if c not in candidates:
            candidates.append(c)
    # Ensure required columns exist
    df = ensure_cols(df.copy(), ["Title", "Authors", "Year", "Dataset", "Model", "ML Algorithm Category", "id"])
    # Coerce metric
    if metric not in df.columns:
        return create_no_data_figure("Selected metric not available"), pd.DataFrame(columns=["label", "column", "value"])
    df[metric] = pd.to_numeric(df[metric], errors="coerce")
    df = df.dropna(subset=[metric])
    if df.empty:
        return create_no_data_figure("No data available for heatmap"), pd.DataFrame(columns=["label", "column", "value"])
    # build labels
    df["label"] = df.apply(lambda r: make_label(r, label_mode), axis=1)
    # pick a valid xdim
    xcol = None
    for col in candidates:
        if col in df.columns and df[col].notna().any():
            xcol = col
            break
    if xcol is None:
        return create_no_data_figure("No valid X dimension for heatmap"), pd.DataFrame(columns=["label", "column", "value"])
    # aggregate per (label, xcol)
    grp = df.groupby(["label", xcol])[metric]
    if agg == "median":
        vals = grp.median()
    else:
        vals = grp.mean()
    wide = vals.unstack()  # defaults to NaN for missing
    # limit rows and sort for stability
    wide = wide.sort_index().head(40)
    # export long form
    export_df = wide.reset_index().rename_axis(None, axis=1)
    # Build figure
    fig = go.Figure(data=go.Heatmap(
        z=wide.values,
        x=[str(c) for c in wide.columns],
        y=wide.index.tolist(),
        colorscale="Viridis",
        zmin=0,
        zmax=1,
        hovertemplate='Label: %{y}<br>' + f'{xcol}: %{{x}}<br>{metric}: %{{z:.3f}}<extra></extra>'
    ))
    fig.update_layout(
        title=f"{metric} — {agg.title()} heatmap by {xcol}",
        xaxis_title=str(xcol),
        yaxis_title="",
        height=600,
        margin=dict(l=220, r=40, t=60, b=60),
        plot_bgcolor="white",
        paper_bgcolor="white"
    )
    fig.update_yaxes(automargin=True)
    return fig, export_df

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

def create_rankings_chart(data, label_mode: str):
    """Create rankings visualization aggregated by study (id)."""
    df = ensure_cols(data.copy(), ["Title","Authors","Year","Dataset","Model","id"])\
        .dropna(subset=['Overall_Quality'])
    if df.empty:
        return create_no_data_figure("No studies with overall quality scores")

    grouped = df.groupby('id', as_index=False).agg({
        'Overall_Quality': 'mean',
        'Title': 'first',
        'Authors': 'first',
        'Year': 'first',
        'Dataset': 'first',
        'Model': 'first'
    })
    grouped = grouped.sort_values('Overall_Quality', ascending=False).head(15)

    # Labels from aggregated meta
    study_labels = [make_label(row, label_mode) for _, row in grouped.iterrows()]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=grouped['Overall_Quality'],
        y=study_labels,
        orientation='h',
        marker_color='lightblue',
        text=grouped['Overall_Quality'].round(3),
        textposition='auto'
    ))

    fig.update_layout(
        title="Top 15 Studies by Overall Quality Score",
        xaxis_title="Overall Quality Score",
        yaxis_title="",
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

# Client-side callback to download PNG for benchmark figure
app.clientside_callback(
        """
        function(n){
            if(!n){ return window.dash_clientside.no_update; }
            const g = document.getElementById('benchmark-figure');
            if(!g){ return window.dash_clientside.no_update; }
            const plot = g.querySelector('.js-plotly-plot') || g;
            if(!plot || !plot._fullLayout){ return window.dash_clientside.no_update; }
            try { Plotly.downloadImage(plot, {format: 'png', filename: 'benchmark'}); } catch(e) {}
            return false;
        }
        """,
        Output('benchmark-png-dummy','children'),
        Input('btn-benchmark-png','n_clicks')
)
