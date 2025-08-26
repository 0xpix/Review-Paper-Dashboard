import pandas as pd
from dash import Input, Output, State
from src.app.components.taxa_tab_components.layout import taxa_selection_page
from src.app.components.taxa_tab_components.analytics_components import filter_data_by_taxon
from src.app.components.taxa_tab_components.visualization_components import *
from src.app.components.taxa_tab_components.benchmark_components import *
from src.app.components.taxa_tab_components.species_enrichment import build_species_table_rows, STATUS_COLOR, lookup_common_name, enrich_taxa_dataframe
from src.app.components.data.data_processing import get_processed_data, get_filter_options

def register_callbacks(app):
    @app.callback(
        Output("page-content", "children"),
        Input("url", "pathname")
    )
    def display_page(pathname):
        if pathname == "/":
            from src.app.components.main import home_page
            return home_page()
        elif pathname == "/taxa":
            return taxa_selection_page()
        elif pathname and pathname.startswith("/taxa/"):
            taxon_name = pathname[len("/taxa/"):]
            # Validate taxon_name
            filter_options = get_filter_options()
            taxa_options = [opt['value'] for opt in filter_options.get('taxa_options', []) if opt['value'] != 'all']
            if taxon_name in taxa_options:
                # --- Taxa Analytics Page Layout ---
                import numpy as np
                df, analytics_df, n_studies = filter_data_by_taxon(get_processed_data(), taxon_name)
                # Map Visualization
                map_fig = None
                country_counts = None
                accent = "#A3B18A"
                missing_region = False
                if not df.empty and "Country" in df.columns:
                    country_counts = df["Country"].value_counts().reset_index()
                    country_counts.columns = ["Country", "Studies"]
                    n_missing = df["Country"].isna().sum() + (df["Country"] == "").sum() + (df["Country"].str.lower() == "unknown").sum()
                    missing_region = n_missing > 0
                    if not country_counts.empty and country_counts["Country"].nunique() > 0:
                        map_fig = create_map_figure(country_counts)
                # Top Countries Table
                top_countries = country_counts.head(5) if country_counts is not None else None
                top_countries_table = None
                if top_countries is not None:
                    from dash import html
                    top_countries_table = html.Table([
                        html.Thead(html.Tr([html.Th("Country"), html.Th("Studies Collected")])),
                        html.Tbody([
                            html.Tr([html.Td(row.Country), html.Td(row.Studies)])
                            for row in top_countries.itertuples()
                        ])
                    ], className="top-countries-table")
                else:
                    from dash import html
                    top_countries_table = html.Table([
                        html.Tr([html.Td("No data", colSpan=2)])
                    ], className="top-countries-table")
                # Enrich dataframe (common_name, pathogens, provenance/cache) without touching other tabs
                try:
                    analytics_df = enrich_taxa_dataframe(analytics_df, taxon_name)
                except Exception:
                    pass
                # Species Enriched Table
                species_table = None
                if not analytics_df.empty and "Species" in analytics_df.columns:
                    from dash import html
                    from dash import dcc
                    from dash import dash_table
                    table_rows = build_species_table_rows(analytics_df, taxon_name)
                    if len(table_rows) > 0:
                        # Build dropdown filter options
                        roles = sorted({r for r in (row.get("Ecological Role", "") for row in table_rows) if r})
                        statuses = sorted({s for s in (row.get("Conservation Status", "") for row in table_rows) if s})
                        status_style_conditions = []
                        for status in statuses:
                            color = STATUS_COLOR.get(status, "#374151")
                            status_style_conditions.append({
                                "if": {"filter_query": f"{{Conservation Status}} = '{status}'", "column_id": "Conservation Status"},
                                "color": color,
                                "fontWeight": "600"
                            })
                        species_table = html.Div([
                            dcc.Store(id="species-table-source", data=table_rows),
                            html.Div([
                                html.Div([
                                    html.Label("Filter by Ecological Role"),
                                    dcc.Dropdown(
                                        id="role-filter",
                                        options=[{"label": "All Roles", "value": "all"}] + [{"label": r, "value": r} for r in roles],  # type: ignore[arg-type]
                                        value="all",
                                        clearable=False,
                                        style={"minWidth": "240px"}
                                    )
                                ], className="filter-item"),
                                html.Div([
                                    html.Label("Filter by Conservation Status"),
                                    dcc.Dropdown(
                                        id="status-filter",
                                        options=[{"label": "All Status", "value": "all"}] + [{"label": s, "value": s} for s in statuses],  # type: ignore[arg-type]
                                        value="all",
                                        clearable=False,
                                        style={"minWidth": "240px"}
                                    )
                                ], className="filter-item"),
                            ], className="filters-row", style={"display": "flex", "gap": "12px", "flexWrap": "wrap", "marginBottom": "12px"}),
                dash_table.DataTable(
                                id="species-table",
                                columns=[
                                    {"name": "Scientific Name", "id": "Scientific Name"},
                                    {"name": "Common Name", "id": "Common Name"},
                                    {"name": "Order (Latin + Common)", "id": "Order (Latin + Common)"},
                                    {"name": "Ecological Role", "id": "Ecological Role"},
                                    {"name": "Conservation Status", "id": "Conservation Status"},
                    {"name": "Known Human Pathogens", "id": "Known Human Pathogens"},
                    {"name": "Provenance", "id": "Provenance", "presentation": "markdown"},
                                ],
                                data=table_rows,  # type: ignore[arg-type]
                                sort_action="native",
                                filter_action="native",
                                page_size=10,
                                style_table={"overflowX": "auto"},
                                style_cell={"padding": "10px", "whiteSpace": "normal", "height": "auto"},
                                style_header={"backgroundColor": "#f3f4f6", "fontWeight": "700"},
                                style_data_conditional=status_style_conditions,
                            )
            , html.Small("Pathogen list is non-exhaustive; indicative only.", className="muted", style={"display": "block", "marginTop": "8px", "color": "#6b7280"})
            ], className="species-table-block")
                # Year Range Highlight
                year_range = None
                if not analytics_df.empty and "Year" in analytics_df.columns:
                    years = analytics_df["Year"].dropna().astype(int)
                    if not years.empty:
                        year_range = f"{years.min()} – {years.max()}"
                # ML Category Bar Chart & Donut
                ml_cat_fig = None
                ml_cat_donut = None
                if not analytics_df.empty and "ML Algorithm Category" in analytics_df.columns:
                    ml_cat_counts = analytics_df["ML Algorithm Category"].value_counts().reset_index()
                    ml_cat_counts.columns = ["ML Category", "Count"]
                    ml_cat_fig = create_ml_cat_bar_chart(ml_cat_counts)
                    ml_cat_donut = create_ml_cat_donut_chart(ml_cat_counts)
                # ML Method Pie Chart
                ml_method_fig = None
                if not analytics_df.empty and "ML Algorithm Specific" in analytics_df.columns:
                    ml_method_counts = analytics_df["ML Algorithm Specific"].value_counts().reset_index()
                    ml_method_counts.columns = ["ML Method", "Count"]
                    if len(ml_method_counts) > 10:
                        top_methods = ml_method_counts.iloc[:10]
                        other_count = ml_method_counts.iloc[10:]["Count"].sum()
                        ml_method_counts = pd.concat([
                            top_methods,
                            pd.DataFrame([{"ML Method": "Other", "Count": other_count}])
                        ], ignore_index=True)
                    ml_method_fig = create_ml_method_pie_chart(ml_method_counts)
                # Year Trend Line Chart
                year_fig = None
                if not analytics_df.empty and "Year" in analytics_df.columns:
                    year_counts = analytics_df["Year"].value_counts().sort_index().reset_index()
                    year_counts.columns = ["Year", "Studies"]
                    if year_counts["Studies"].sum() > 1:
                        year_fig = create_year_trend_line(year_counts)
                # Top Journals Bar Chart
                journal_fig = None
                if not analytics_df.empty and "Journal" in analytics_df.columns:
                    journal_counts = analytics_df["Journal"].value_counts().reset_index()
                    journal_counts.columns = ["Journal", "Count"]
                    if len(journal_counts) > 0:
                        journal_fig = create_journal_bar_chart(journal_counts)
                # Benchmark Summary Table & Chart
                benchmark_metrics = ["Accuracy", "F1 Score", "Precision", "Recall", "Specificity", "UAR"]
                summary_stats = []
                benchmark_chart_data = {"Metric": [], "Mean": [], "Min": [], "Max": [],  "Count": []}
                for metric in benchmark_metrics:
                    if metric in analytics_df.columns:
                        vals = pd.to_numeric(analytics_df[metric], errors="coerce")
                        vals = vals.dropna()
                        if not vals.empty:
                            mean = np.nanmean(vals)
                            # std = np.nanstd(vals)
                            minv = np.nanmin(vals)
                            maxv = np.nanmax(vals)
                            count = vals.count()
                            from dash import html
                            summary_stats.append(
                                html.Tr([
                                    html.Td(metric, style={"padding": "8px 12px"}),
                                    html.Td(f"{mean:.3f}", style={"padding": "8px 8px", "textAlign": "center"}),
                                    # html.Td(f"{std:.3f}", style={"padding": "8px 8px", "textAlign": "center"}),
                                    html.Td(f"{minv:.3f}", style={"padding": "8px 8px", "textAlign": "center"}),
                                    html.Td(f"{maxv:.3f}", style={"padding": "8px 8px", "textAlign": "center"}),
                                    html.Td(f"{count}", style={"padding": "8px 8px", "textAlign": "center"}),
                                ])
                            )
                            benchmark_chart_data["Metric"].append(metric)
                            benchmark_chart_data["Mean"].append(mean)
                            # benchmark_chart_data["Std"].append(std)
                            benchmark_chart_data["Min"].append(minv)
                            benchmark_chart_data["Max"].append(maxv)
                            benchmark_chart_data["Count"].append(count)
                benchmark_fig = create_benchmark_bar_chart(benchmark_chart_data)
                from dash import html, dcc
                return html.Div([
                    html.Div([
                        html.Div([
                            dcc.Link("← Taxa", href="/taxa", className="breadcrumb-link"),
                            html.Span(f"/ {taxon_name}", className="breadcrumb-current")
                        ], className="breadcrumb"),
                        html.H2(f"{taxon_name} Studies", className="taxa-title"),
                        html.P(f"Showing {n_studies} studies for {taxon_name}." + (f"  Years: {year_range}" if year_range else ""), className="taxa-desc"),
                        html.Div([
                            html.H4("Regions Where Studies Were Conducted", className="section-title", style={"marginBottom": "0.7em"}),
                            html.Div([
                                dcc.Graph(
                                    figure=map_fig,
                                    config={"displayModeBar": True, "scrollZoom": True},
                                    style={
                                        "height": "480px",
                                        "width": "100%",
                                        "background": "#fff",
                                        "borderRadius": "18px",
                                        "padding": "0.5em 0.5em 0.5em 0.5em",
                                        "margin": "0 auto"
                                    }
                                ) if map_fig else None,
                                (None if map_fig or (missing_region and country_counts is not None and country_counts["Country"].nunique() > 0) else html.Div("No country data available.", className="section-placeholder")),
                            ], style={"background": "#fff", "borderRadius": "18px", "boxShadow": "0 4px 32px rgba(0,0,0,0.07)", "padding": "1.5em 1.5em 1.2em 1.5em", "marginBottom": "2.2em"}),
                            html.Div("Note: Map counts are for studies collected from each region. All analytics below use unique studies only.", className="section-note", style={"fontSize": "1.04em", "color": "#6b7280", "marginTop": "8px", "marginLeft": "2px"})
                        ], className="section-block"),
                        html.Div([
                            html.H4("Top Countries", className="section-title"),
                            top_countries_table
                        ], className="section-block"),
                        html.Div([
                            html.H4("Species in Studies", className="section-title"),
                            species_table if species_table else html.Div("No species data available.", className="section-placeholder")
                        ], className="section-block"),
                        html.Div([
                            html.H4("Analytics", className="section-title"),
                            html.Div([
                                dcc.Graph(figure=ml_cat_fig, config={"displayModeBar": False}) if ml_cat_fig else None,
                                dcc.Graph(figure=ml_cat_donut, config={"displayModeBar": False}) if ml_cat_donut else None,
                                dcc.Graph(figure=ml_method_fig, config={"displayModeBar": False}) if ml_method_fig else None,
                                dcc.Graph(figure=journal_fig, config={"displayModeBar": False}) if journal_fig else None,
                                dcc.Graph(figure=year_fig, config={"displayModeBar": False}) if year_fig else None,
                            ], style={"display": "grid", "gridTemplateColumns": "repeat(auto-fit, minmax(260px, 1fr))", "gap": "18px"})
                        ], className="section-block"),
                        html.Div([
                            html.H4("Benchmark Summary", className="section-title"),
                            (dcc.Graph(figure=benchmark_fig, config={"displayModeBar": False}) if benchmark_fig else None),
                            create_benchmark_summary_table(summary_stats)
                        ], className="section-block"),
                        html.Div([
                            html.H4("Papers", className="section-title"),
                            html.Ul([
                                html.Li([
                                    html.A(
                                        row['Title'],
                                        href=row.get('DOI/Link', '#'),
                                        target="_blank",
                                        title=(
                                            ', '.join(str(r.Country) for r in df[df['Title'] == row['Title']].itertuples() if hasattr(r, 'Country') and pd.notna(r.Country))
                                            if 'Country' in df.columns else ''
                                        )
                                    )
                                ]) for _, row in analytics_df.iterrows()
                            ], className="papers-list")
                        ], className="section-block")
                    ], className="taxa-analytics-container")
                ], className="page-bg")
            else:
                from src.app.components.main import not_found_page
                return not_found_page()
        elif pathname == "/visualizations":
            from src.app.components.vizualization_tab_components.layout import layout as dashboard_layout
            return dashboard_layout
        else:
            from src.app.components.main import not_found_page
            return not_found_page()

    # Filter species table using dropdowns
    @app.callback(
        Output("species-table", "data"),
        Input("role-filter", "value"),
        Input("status-filter", "value"),
        State("species-table-source", "data"),
        prevent_initial_call=True,
    )
    def filter_species_table(role_value, status_value, all_rows):
        import re
        if not all_rows:
            return []
        rows = list(all_rows)
        if role_value and role_value != "all":
            pattern = re.compile(re.escape(role_value), re.IGNORECASE)
            rows = [r for r in rows if pattern.search(r.get("Ecological Role", ""))]
        if status_value and status_value != "all":
            rows = [r for r in rows if r.get("Conservation Status", "") == status_value]
        return rows
