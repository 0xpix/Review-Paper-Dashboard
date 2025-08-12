from dash import Input, Output, State, html, dcc, no_update
import plotly.graph_objects as go
from src.app.app import app
from src.app.components.data.data_processing import get_processed_data
import src.app.components.vizualization_tab_components.tabs as tabs
import src.app.components.vizualization_tab_components.benchmark_components as benchmark
import pandas as pd


# Select the sidebar tabs
@app.callback(
    Output("sidebar-tab-content", "children"),
    [Input("sidebar-tabs", "value")]
)
def render_tab_content(active_tab):
    """Render content based on active tab"""
    if active_tab == "filters":
        return tabs.visualization_filters
    elif active_tab == "charts":
        return tabs.charts_content
    elif active_tab == "benchmark":
        return benchmark.benchmark_filters
    else:
        return html.Div("Select a tab")


# Select the main content (right side) based on active tab
@app.callback(
    Output("main-content", "children"),
    [Input("sidebar-tabs", "value")]
)
def render_main_content(active_tab):
    """Render main content area based on active tab"""
    if active_tab == "filters":
        # Show map and legend for filters tab
        return html.Div([
            html.Div(id="choropleth-map-loading", style={"padding": "0px", "margin": "0px"}),
            dcc.Loading(
                id="loading-legend",
                type="circle",
                children=[html.Div(id="legend-content", className="legend-content")],
            )
        ], style={"padding": "0px", "margin": "0px"})
    elif active_tab == "charts":
        # Show charts for charts tab
        return html.Div([
            dcc.Loading(
                id="loading-chart",
                type="circle",
                children=[
                    html.Div([
                        dcc.Graph(
                            id="main-chart",
                            className="main-chart",
                            config={"displayModeBar": True},
                            style={'height': '700px'}
                        ),
                        dcc.Store(id="chart-export-store"),
                        dcc.Download(id="download-chart-csv"),
                        html.Div([
                            html.Button("Download PNG", id="btn-chart-png", n_clicks=0, className="linklike"),
                            html.Button("Download CSV", id="btn-chart-csv", n_clicks=0, className="linklike", style={"marginLeft": "8px"})
                        ], style={"marginTop": "10px"}),
                        html.Div(id="png-dummy", style={"display":"none"}),
                        html.Div(id="charts-kpis", className="kpi-grid")
                    ])
                ]
            )
        ])
    elif active_tab == "benchmark":
        # Show benchmark content
        return benchmark.benchmark_content
    else:
        return html.Div("Select a tab")
def _filter_for_charts(df: pd.DataFrame, year_v, ml_v, region_v, taxa_v) -> pd.DataFrame:
    """Apply Charts tab filters to dataframe."""
    if df is None or df.empty:
        return df
    out = df.copy()
    if year_v not in (None, "all"):
        out = out[out["Year"] == year_v]
    if ml_v not in (None, "all"):
        out = out[out["ML Algorithm Category"] == ml_v]
    if region_v not in (None, "all"):
        out = out[out["Region Broad"] == region_v]
    if taxa_v not in (None, "all"):
        out = out[out["Taxa Order List"] == taxa_v]
    return out


def _build_time_trend_df(df: pd.DataFrame, agg_mode: str, smooth: bool, cumulative: bool, ma_window: int = 7) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame(columns=["Year", "count"])  # empty
    counts = df.groupby('Year').size().reset_index(name='count').sort_values('Year')
    counts['count'] = counts['count'].astype(int)
    if agg_mode == 'share':
        total = counts['count'].sum()
        counts['share'] = (counts['count'] / total * 100.0) if total > 0 else 0
    if cumulative:
        if agg_mode == 'share':
            counts['cum_share'] = counts['share'].cumsum()
        else:
            counts['cum_count'] = counts['count'].cumsum()
    if smooth:
        window = max(int(ma_window or 7), 1)
        if agg_mode == 'share':
            counts['ma'] = counts['share'].rolling(window, min_periods=1, center=False).mean()
        else:
            counts['ma'] = counts['count'].rolling(window, min_periods=1, center=False).mean()
    return counts


def _value_and_title_suffix(agg_mode: str, smooth: bool, cumulative: bool):
    parts = []
    if agg_mode == 'share':
        parts.append('share')
    if smooth:
        parts.append('smoothed')
    if cumulative:
        parts.append('cumulative')
    suffix = ' — ' + ', '.join(parts) if parts else ''
    return suffix


def create_time_trend_chart(data: pd.DataFrame, agg_mode: str, smooth: bool, cumulative: bool, y_scale: str, ma_window: int = 7, trendline: bool = False) -> go.Figure:
    """Create enhanced studies over time line chart with options."""
    if data is None or data.empty:
        return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5, showarrow=False)

    df = _build_time_trend_df(data, agg_mode, smooth, cumulative, ma_window)
    if df.empty:
        return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5, showarrow=False)

    # Decide y field
    if cumulative and agg_mode == 'share':
        y_field = 'cum_share'
        y_title = 'Cumulative Share (%)'
    elif cumulative and agg_mode != 'share':
        y_field = 'cum_count'
        y_title = 'Cumulative Studies'
    elif not cumulative and agg_mode == 'share':
        y_field = 'share'
        y_title = 'Share (%)'
    else:
        y_field = 'count'
        y_title = 'Number of Studies'

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df['Year'],
        y=df[y_field],
        mode='lines+markers',
        name='Series',
        line=dict(color='#007bff', width=3),
        marker=dict(size=7, color='#007bff'),
        hovertemplate=(
            'Year: %{x}<br>' +
            (f"{y_title}: %{{y:.2f}}" if 'Share' in y_title else f"{y_title}: %{{y:,}}") +
            '<extra></extra>'
        )
    ))

    if smooth and 'ma' in df.columns and not df['ma'].isna().all():
        fig.add_trace(
            go.Scatter(
                x=df['Year'],
                y=df['ma'],
                mode='lines',
                name=f'{ma_window}-yr MA',
                line=dict(color='#ff7f0e', width=2, dash='dash'),
                hovertemplate=(
                    'Year: %{x}<br>' +
                    (f"{ma_window}-yr MA (Share %): %{{y:.2f}}" if agg_mode == 'share' else f"{ma_window}-yr MA (Count): %{{y:.2f}}") +
                    '<extra></extra>'
                )
            )
        )

    # Optionally add trendline (OLS) on the primary series
    if trendline and not df.empty:
        try:
            import numpy as np
            x = np.array(df['Year'], dtype=float)
            y = np.array(df[y_field], dtype=float)
            if len(x) >= 2:
                m, b = np.polyfit(x, y, 1)
                y_fit = m * x + b
                fig.add_trace(
                    go.Scatter(
                        x=df['Year'],
                        y=y_fit,
                        mode='lines',
                        name='Trendline',
                        line=dict(color='#2ca02c', width=2, dash='dot'),
                        hovertemplate='Year: %{x}<br>Trend: %{y:.2f}<extra></extra>'
                    )
                )
                trend_suffix = f", trend {m:+.2f}/yr"
            else:
                trend_suffix = ""
        except Exception:
            trend_suffix = ""
    else:
        trend_suffix = ""

    # Build dynamic suffix including MA window when smoothing is on
    parts = []
    if agg_mode == 'share':
        parts.append('share')
    if smooth:
        parts.append(f'smoothed ({ma_window}y)')
    if cumulative:
        parts.append('cumulative')
    suffix = (' — ' + ', '.join(parts)) if parts else ''

    fig.update_layout(
        title=f"Studies Over Time{suffix}{trend_suffix}",
        xaxis_title="Year",
        yaxis_title=y_title,
        margin=dict(l=60, r=40, t=60, b=60),
        height=600,
        font=dict(size=14),
        showlegend=True,
        plot_bgcolor='white',
        paper_bgcolor='white'
    )
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray', type='category')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray', type=y_scale or 'linear')
    return fig


def _bar_shared(df: pd.DataFrame, category_col: str, title: str, agg_mode: str, orientation: str = 'v', top_n: int | None = None) -> go.Figure:
    if df is None or df.empty:
        return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5, showarrow=False)
    counts = df[category_col].value_counts(dropna=False)
    if top_n:
        counts = counts.head(top_n)
    data = counts.reset_index()
    data.columns = [category_col, 'count']
    data[category_col] = data[category_col].astype(str)
    data = data.sort_values('count', ascending=True if orientation == 'h' else False)
    if agg_mode == 'share':
        total = data['count'].sum()
        data['share'] = (data['count'] / total * 100.0).round(2) if total > 0 else 0
    x, y = (data['count'], data[category_col]) if orientation == 'h' else (data[category_col], data['count'])
    text = None
    if agg_mode == 'share':
        text = data['share'].astype(str) + '%'
    else:
        text = data['count']

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=x,
        y=y,
        orientation=orientation,
        marker_color='rgba(31,119,180,0.7)',
        text=text,
        textposition='auto',
        hovertemplate=(
            (f"{category_col}: %{{y}}<br>" if orientation == 'h' else f"{category_col}: %{{x}}<br>") +
            ("Share: %{{text}}" if agg_mode == 'share' else "Count: %{{text}}") +
            '<extra></extra>'
        )
    ))
    fig.update_layout(
        title=title + (" — share" if agg_mode == 'share' else ""),
        xaxis_title=("Count" if orientation == 'h' else category_col),
        yaxis_title=(category_col if orientation == 'h' else "Count"),
        margin=dict(l=120 if orientation == 'h' else 60, r=40, t=60, b=100 if orientation != 'h' else 60),
        height=600,
        font=dict(size=14),
        showlegend=False,
        plot_bgcolor='white',
        paper_bgcolor='white'
    )
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    return fig


def create_ml_categories_chart(data: pd.DataFrame, agg_mode: str) -> go.Figure:
    return _bar_shared(data, 'ML Algorithm Category', 'ML Categories Distribution', agg_mode, orientation='v')


def create_regions_chart(data: pd.DataFrame, agg_mode: str) -> go.Figure:
    """Horizontal bar for readability (instead of pie)."""
    return _bar_shared(data, 'Region Broad', 'Regional Distribution', agg_mode, orientation='h')


def create_taxa_chart(data: pd.DataFrame, agg_mode: str) -> go.Figure:
    return _bar_shared(data, 'Taxa Order List', 'Taxa Distribution (Top 10)', agg_mode, orientation='h', top_n=10)


def create_heatmap_chart(data: pd.DataFrame) -> go.Figure:
    """Create year vs ML category heatmap with zero-filled grid and graceful empty state."""
    if data is None or data.empty:
        return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5, showarrow=False)

    base = data.copy()
    # Ensure all combinations for Year x ML Algorithm Category
    years = sorted(base['Year'].dropna().unique().tolist())
    cats = sorted(base['ML Algorithm Category'].dropna().unique().tolist())
    if not years or not cats:
        return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5, showarrow=False)
    idx = pd.MultiIndex.from_product([years, cats], names=['Year', 'ML Algorithm Category'])
    counts = base.groupby(['Year', 'ML Algorithm Category']).size().reindex(idx, fill_value=0).reset_index(name='count')
    pivot = counts.pivot(index='ML Algorithm Category', columns='Year', values='count').fillna(0)

    fig = go.Figure()
    fig.add_trace(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.astype(str),
        y=pivot.index.astype(str),
        colorscale='Blues',
        showscale=True,
        hovertemplate='Category: %{y}<br>Year: %{x}<br>Count: %{z}<extra></extra>'
    ))
    fig.update_layout(
        title="Studies Heatmap: Year vs ML Category",
        xaxis_title="Year",
        yaxis_title="ML Category",
        margin=dict(l=120, r=40, t=60, b=60),
        height=600,
        font=dict(size=14),
        plot_bgcolor='white',
        paper_bgcolor='white'
    )
    fig.update_xaxes(type='category', showgrid=True, gridwidth=1, gridcolor='lightgray')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    return fig


@app.callback(
    Output("main-chart", "figure"),
    Output("chart-export-store", "data"),
    Input("sidebar-tabs", "value"),
    Input("chart-type-dropdown", "value"),
    Input("chart-year-filter", "value"),
    Input("chart-ml-filter", "value"),
    Input("chart-region-filter", "value"),
    Input("chart-taxa-filter", "value"),
    Input("chart-agg-mode", "value"),
    Input("chart-smoothing", "value"),
    Input("chart-ma-window", "value"),
    Input("chart-trendline", "value"),
    Input("chart-cumulative", "value"),
    Input("chart-y-scale", "value"),
)
def update_main_chart(active_tab, chart_type, year_v, ml_v, region_v, taxa_v,
                      agg_mode, smoothing, ma_window, trendline, cumulative, y_scale):
    if active_tab != "charts":
        # Always return a payload for export store
        return go.Figure(), {"columns": [], "data": []}

    df = get_processed_data()
    if df is None or df.empty:
        empty_fig = go.Figure().add_annotation(text="No data available", x=0.5, y=0.5, showarrow=False)
        return empty_fig, {"columns": [], "data": []}

    df_filtered = _filter_for_charts(df, year_v, ml_v, region_v, taxa_v)

    # Guard analysis controls based on chart type
    agg_mode = agg_mode or 'count'
    smooth_flag = "ma" in (smoothing or []) if chart_type == 'time_trend' else False
    ma_window = int(ma_window or 7)
    trend_flag = ("ols" in (trendline or [])) if chart_type == 'time_trend' else False
    cum_flag = "cum" in (cumulative or []) if chart_type == 'time_trend' else False
    y_scale = (y_scale or 'linear') if chart_type in ('time_trend', 'ml_categories', 'regions', 'taxa') else 'linear'

    # Always produce an export dataset matching the rendered figure
    export_df = pd.DataFrame()
    fig = go.Figure()
    if chart_type == "time_trend":
        # Build base aggregation
        base = df_filtered.groupby('Year').size().reset_index(name='count').sort_values('Year')
        if agg_mode == 'share':
            total = base['count'].sum()
            base['share'] = (base['count'] / total * 100.0) if total > 0 else 0
        # Smoothing strategy
        n = len(base)
        use_smooth = smooth_flag and n >= 5
        if use_smooth:
            if n < 7:
                # EMA
                def _ema(vals, alpha=0.5):
                    out = []
                    prev = None
                    for v in vals:
                        prev = v if prev is None else alpha * v + (1 - alpha) * prev
                        out.append(prev)
                    return out
                target = 'share' if agg_mode == 'share' else 'count'
                base['ema'] = _ema(base[target].astype(float).tolist(), alpha=0.5)
            else:
                w = max(3, min(int(ma_window or 7), n))
                target = 'share' if agg_mode == 'share' else 'count'
                base['ma'] = base[target].rolling(window=w, min_periods=3).mean()
        # Cumulative
        if cum_flag:
            if agg_mode == 'share':
                base['cum_share'] = base['share'].cumsum()
            else:
                base['cum_count'] = base['count'].cumsum()
        # Choose display series
        if cum_flag and agg_mode == 'share':
            y_field = 'cum_share'; y_title = 'Cumulative Share (%)'
        elif cum_flag and agg_mode != 'share':
            y_field = 'cum_count'; y_title = 'Cumulative Studies'
        elif not cum_flag and agg_mode == 'share':
            y_field = 'share'; y_title = 'Share (%)'
        else:
            y_field = 'count'; y_title = 'Number of Studies'

        # Build figure
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=base['Year'], y=base[y_field], mode='lines+markers', name='Series',
            line=dict(color='#007bff', width=3), marker=dict(size=7, color='#007bff'),
            hovertemplate=(
                'Year: %{x}<br>' + (f"{y_title}: %{{y:.2f}}" if 'Share' in y_title else f"{y_title}: %{{y:,}}") + '<extra></extra>'
            )
        ))
        # Smoothed overlay
        if smooth_flag and n >= 5:
            if n < 7 and 'ema' in base.columns:
                fig.add_trace(go.Scatter(
                    x=base['Year'], y=base['ema'], mode='lines', name='EMA (α=0.5)',
                    line=dict(color='#ff7f0e', width=2, dash='dash'),
                    hovertemplate='Year: %{x}<br>EMA: %{y:.2f}<extra></extra>'
                ))
            elif 'ma' in base.columns:
                fig.add_trace(go.Scatter(
                    x=base['Year'], y=base['ma'], mode='lines', name=f'{max(3, min(int(ma_window or 7), n))}-yr MA',
                    line=dict(color='#ff7f0e', width=2, dash='dash'),
                    hovertemplate='Year: %{x}<br>MA: %{y:.2f}<extra></extra>'
                ))
        # Trendline
        trend_suffix = ''
        if trend_flag and n >= 2:
            try:
                import numpy as np
                xs = base['Year'].astype(float).to_numpy()
                ys = base[y_field].astype(float).to_numpy()
                m, b = np.polyfit(xs, ys, 1)
                fig.add_trace(go.Scatter(x=base['Year'], y=m*xs+b, mode='lines', name='Trend',
                                         line=dict(color='#2ca02c', width=2, dash='dot'),
                                         hovertemplate='Year: %{x}<br>Trend: %{y:.2f}<extra></extra>'))
                trend_suffix = f", trend (Δ≈{m:.2f}/yr)"
            except Exception:
                trend_suffix = ''

        # Title suffix
        parts = []
        if agg_mode == 'share': parts.append('share')
        if smooth_flag and n >= 5:
            parts.append('smoothed (EMA)' if n < 7 else f'smoothed ({max(3, min(int(ma_window or 7), n))}y)')
        if cum_flag: parts.append('cumulative')
        suffix = (' — ' + ', '.join(parts)) if parts else ''
        fig.update_layout(
            title=f"Studies Over Time{suffix}{trend_suffix}",
            xaxis_title='Year', yaxis_title=y_title, height=600, margin=dict(l=60, r=40, t=60, b=60),
            font=dict(size=14), showlegend=True, plot_bgcolor='white', paper_bgcolor='white')
        fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray', type='category')
        fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray', type=y_scale or 'linear')
        export_df = base.copy()
    elif chart_type == "ml_categories":
        fig = create_ml_categories_chart(df_filtered, agg_mode)
        counts = df_filtered['ML Algorithm Category'].value_counts().rename_axis('ML Category').reset_index(name='count')
        if agg_mode == 'share':
            total = counts['count'].sum(); counts['share'] = (counts['count']/total*100.0).round(2) if total>0 else 0
        export_df = counts
    elif chart_type == "regions":
        fig = create_regions_chart(df_filtered, agg_mode)
        counts = df_filtered['Region Broad'].value_counts().rename_axis('Region').reset_index(name='count')
        if agg_mode == 'share':
            total = counts['count'].sum(); counts['share'] = (counts['count']/total*100.0).round(2) if total>0 else 0
        export_df = counts
    elif chart_type == "taxa":
        fig = create_taxa_chart(df_filtered, agg_mode)
        counts = df_filtered['Taxa Order List'].value_counts().rename_axis('Taxa').reset_index(name='count')
        if agg_mode == 'share':
            total = counts['count'].sum(); counts['share'] = (counts['count']/total*100.0).round(2) if total>0 else 0
        export_df = counts
    elif chart_type == "heatmap":
        fig = create_heatmap_chart(df_filtered)
        export_df = df_filtered.groupby(["Year","ML Algorithm Category"]).size().rename('count').reset_index()
    else:
        fig = go.Figure()
        export_df = pd.DataFrame()

    payload = {"columns": list(export_df.columns), "data": export_df.to_dict("records")}
    return fig, payload


# Visibility toggles for Charts tab controls using className (collapses gaps)
@app.callback(
    Output("chart-year-filter-wrap", "className"),
    Output("chart-ml-filter-wrap", "className"),
    Output("chart-region-filter-wrap", "className"),
    Output("chart-taxa-filter-wrap", "className"),
    Output("analysis-agg-wrap", "className"),
    Output("analysis-smooth-wrap", "className"),
    Output("analysis-ma-window-wrap", "className"),
    Output("analysis-trend-wrap", "className"),
    Output("analysis-cum-wrap", "className"),
    Output("analysis-yscale-wrap", "className"),
    Input("chart-type-dropdown", "value"),
)
def toggle_chart_controls(chart_type):
    def show(b):
        return "sidebar-group" if b else "sidebar-group hidden"
    if chart_type == "time_trend":
        return (
            show(False),  # year filter hidden for time_trend
            show(True),
            show(True),
            show(True),
            show(True),   # agg
            show(True),   # smoothing
            show(True),   # ma window
            show(True),   # trendline
            show(True),   # cumulative
            show(True),   # y-scale
        )
    elif chart_type == "ml_categories":
        return (
            show(True),
            show(False),  # ml filter hidden (category is the x-axis)
            show(True),
            show(True),
            show(True),   # agg
            show(False),  # smoothing off
            show(False),  # ma window off
            show(False),  # trendline off
            show(False),  # cumulative off
            show(True),   # y-scale on (for count/share axis)
        )
    elif chart_type == "regions":
        return (
            show(True),
            show(True),
            show(False),  # region filter hidden (category is the y-axis)
            show(True),
            show(True),   # agg
            show(False),  # smoothing off
            show(False),  # ma window off
            show(False),  # trendline off
            show(False),  # cumulative off
            show(True),   # y-scale on
        )
    elif chart_type == "taxa":
        return (
            show(True),
            show(True),
            show(True),
            show(False),  # taxa filter hidden (category is the y-axis)
            show(True),   # agg
            show(False),  # smoothing off
            show(False),  # ma window off
            show(False),  # trendline off
            show(False),  # cumulative off
            show(True),   # y-scale on
        )
    elif chart_type == "heatmap":
        return (
            show(False),  # year filter hidden (all years on axis)
            show(False),  # ml filter hidden (all categories on axis)
            show(True),
            show(True),
            show(False),  # agg off
            show(False),  # smoothing off
            show(False),  # ma window off
            show(False),  # trendline off
            show(False),  # cumulative off
            show(False),  # y-scale off
        )
    return ("sidebar-group",) * 10


# KPI cards under the chart
from dash import html as dhtml


@app.callback(
    Output("charts-kpis", "children"),
    Input("sidebar-tabs", "value"),
    Input("chart-type-dropdown", "value"),
    Input("chart-year-filter", "value"),
    Input("chart-ml-filter", "value"),
    Input("chart-region-filter", "value"),
    Input("chart-taxa-filter", "value"),
    Input("chart-agg-mode", "value"),
)
def render_kpis(active_tab, chart_type, year_v, ml_v, region_v, taxa_v, agg):
    if active_tab != "charts":
        return []
    df = get_processed_data()
    if df is None or df.empty:
        return [kpi("No data", "—")]
    df_f = _filter_for_charts(df, year_v, ml_v, region_v, taxa_v)
    if df_f is None or df_f.empty:
        return [kpi("No data in selection", "—")]

    cards = []
    if chart_type == "time_trend":
        total = len(df_f)
        yearly = df_f.groupby("Year").size().sort_index()
        first, last = int(yearly.index.min()), int(yearly.index.max())
        if len(yearly) > 1 and (last - first) >= 1 and yearly.iloc[0] > 0:
            cagr = ((yearly.iloc[-1] / yearly.iloc[0]) ** (1 / (last - first)) - 1) * 100
        else:
            cagr = 0.0
        if len(yearly) > 1 and yearly.iloc[-2] > 0:
            yoy = ((yearly.iloc[-1] - yearly.iloc[-2]) / yearly.iloc[-2]) * 100
        else:
            yoy = 0.0
        peak_year = int(yearly.idxmax())
        cards += [
            kpi("Total studies", f"{total:,}"),
            kpi("Peak year", str(peak_year)),
            kpi("CAGR", f"{cagr:.1f}%"),
            kpi("Last YoY", f"{yoy:+.1f}%"),
        ]
    elif chart_type in ("ml_categories", "regions", "taxa"):
        if chart_type == "ml_categories":
            series = df_f["ML Algorithm Category"].value_counts()
        elif chart_type == "regions":
            series = df_f["Region Broad"].value_counts()
        else:
            series = df_f["Taxa Order List"].value_counts()
        share = (series.iloc[0] / series.sum()) * 100 if series.sum() > 0 else 0
        p = series / series.sum() if series.sum() > 0 else series
        # Shannon H'
        import math
        shannon = -float(sum((pi * math.log(pi)) for pi in p if pi > 0)) if series.sum() > 0 else 0.0
        hhi = float((p ** 2).sum()) if series.sum() > 0 else 0.0
        cards += [
            kpi("Top class share", f"{share:.1f}%"),
            kpi("Classes", f"{len(series)}"),
            kpi("Shannon H′", f"{shannon:.2f}"),
            kpi("HHI", f"{hhi:.2f}"),
        ]
    elif chart_type == "heatmap":
        pivot = df_f.pivot_table(index="ML Algorithm Category", columns="Year", aggfunc="size", fill_value=0)
        sparsity = 1 - float((pivot.values > 0).mean()) if pivot.size else 0.0
        densest = int(pivot.values.max()) if pivot.size else 0
        cards += [
            kpi("Matrix cells", f"{pivot.size:,}"),
            kpi("Sparsity", f"{sparsity:.0%}"),
            kpi("Max cell count", f"{densest}"),
            kpi("Years × Categories", f"{len(pivot.columns)} × {len(pivot.index)}"),
        ]
    return cards


def kpi(title: str, value: str):
    return dhtml.Div([
        dhtml.Div(title, className="kpi-title"),
        dhtml.Div(value, className="kpi-value"),
    ], className="kpi-card")


# Disable smoothing and show note when not enough data; note EMA vs MA behavior
@app.callback(
    Output('chart-smoothing', 'disabled'),
    Output('smoothing-note', 'children'),
    Input('sidebar-tabs', 'value'),
    Input('chart-type-dropdown', 'value'),
    Input('chart-year-filter', 'value'),
    Input('chart-ml-filter', 'value'),
    Input('chart-region-filter', 'value'),
    Input('chart-taxa-filter', 'value'),
)
def smoothing_state(active_tab, chart_type, year_v, ml_v, region_v, taxa_v):
    if active_tab != 'charts' or chart_type != 'time_trend':
        return False, ''
    df = get_processed_data()
    if df is None or df.empty:
        return True, 'No data'
    df_f = _filter_for_charts(df, year_v, ml_v, region_v, taxa_v)
    years = sorted(df_f['Year'].dropna().unique().tolist()) if df_f is not None and not df_f.empty else []
    n = len(years)
    if n < 5:
        return True, 'Smoothing disabled: not enough data'
    if n < 7:
        return False, 'EMA will be used (n<7)'
    return False, ''


# Reset hidden filters when chart type changes (prevent hidden filter values from affecting data)
@app.callback(
    Output("chart-year-filter", "value"),
    Output("chart-ml-filter", "value"),
    Output("chart-region-filter", "value"),
    Output("chart-taxa-filter", "value"),
    Input("chart-type-dropdown", "value"),
    prevent_initial_call=True
)
def reset_hidden_filters(chart_type):
    y, ml, r, t = "all", "all", "all", "all"
    # Only preserve visible ones for selected chart
    if chart_type == "time_trend":
        r, ml, t = no_update, no_update, no_update
    elif chart_type == "ml_categories":
        y, r, t = no_update, no_update, no_update
    elif chart_type == "regions":
        y, ml, t = no_update, no_update, no_update
    elif chart_type == "taxa":
        y, ml, r = no_update, no_update, no_update
    elif chart_type == "heatmap":
        r, t = no_update, no_update
    return y, ml, r, t


def _build_dataset_for_download(df_filtered: pd.DataFrame, chart_type: str, agg_mode: str, smoothing: bool, cumulative: bool, ma_window: int = 7) -> pd.DataFrame:
    if df_filtered is None:
        return pd.DataFrame()
    if chart_type == 'time_trend':
        out = _build_time_trend_df(df_filtered, agg_mode, smoothing, cumulative, ma_window)
        return out
    if chart_type == 'ml_categories':
        counts = df_filtered['ML Algorithm Category'].value_counts().reset_index()
        counts.columns = ['ML Algorithm Category', 'count']
        if agg_mode == 'share':
            total = counts['count'].sum()
            counts['share'] = (counts['count'] / total * 100.0).round(2) if total > 0 else 0
        return counts
    if chart_type == 'regions':
        counts = df_filtered['Region Broad'].value_counts().reset_index()
        counts.columns = ['Region Broad', 'count']
        if agg_mode == 'share':
            total = counts['count'].sum()
            counts['share'] = (counts['count'] / total * 100.0).round(2) if total > 0 else 0
        return counts
    if chart_type == 'taxa':
        counts = df_filtered['Taxa Order List'].value_counts().head(10).reset_index()
        counts.columns = ['Taxa Order List', 'count']
        if agg_mode == 'share':
            total = counts['count'].sum()
            counts['share'] = (counts['count'] / total * 100.0).round(2) if total > 0 else 0
        return counts
    if chart_type == 'heatmap':
        years = sorted(df_filtered['Year'].dropna().unique().tolist())
        cats = sorted(df_filtered['ML Algorithm Category'].dropna().unique().tolist())
        if not years or not cats:
            return pd.DataFrame()
        idx = pd.MultiIndex.from_product([years, cats], names=['Year', 'ML Algorithm Category'])
        counts = df_filtered.groupby(['Year', 'ML Algorithm Category']).size().reindex(idx, fill_value=0).reset_index(name='count')
        return counts
    return pd.DataFrame()


@app.callback(
    Output('download-chart-csv', 'data'),
    Input('btn-chart-csv', 'n_clicks'),
    State('chart-export-store', 'data'),
    prevent_initial_call=True
)
def download_chart_csv(n_clicks, payload):
    if not n_clicks:
        return no_update
    import pandas as pd
    if not payload or not payload.get('columns'):
        # Provide a tiny CSV to avoid blank download issues
        return {"content": "", "filename": "\"chart.csv\"", "type": "text/csv"}
    df = pd.DataFrame(payload['data'], columns=payload['columns'])
    csv_text = df.to_csv(index=False)
    return {"content": csv_text, "filename": "\"chart.csv\"", "type": "text/csv"}


# Client-side callback to download PNG using Plotly.downloadImage
app.clientside_callback(
    """
    function(n, chartType){ return window.dash_clientside.charts.downloadPNG(n, chartType); }
    """,
    Output('png-dummy','children'),
    Input('btn-chart-png','n_clicks'),
    State('chart-type-dropdown','value')
)
