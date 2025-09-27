import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output, State
import pandas as pd
import numpy as np

from src.app.components.data.data_processing import get_processed_data
from src.app.components.taxa_tab_components.layout import taxa_selection_page, TAXA_IMAGES, TAXA_COLORS
from src.app.components.data.data_processing import get_filter_options
from src.app.components.taxa_tab_components.analytics_components import filter_data_by_taxon
from src.app.components.taxa_tab_components.visualization_components import (
    create_map_figure,
    create_ml_cat_bar_chart,
    create_ml_cat_donut_chart,
    create_ml_method_pie_chart,
    create_year_trend_line,
    create_journal_bar_chart,
)
from src.app.components.taxa_tab_components.benchmark_components import (
    create_benchmark_bar_chart,
    create_benchmark_summary_table,
)
from src.app.components.taxa_tab_components.species_enrichment import (
    build_species_table_rows,
    enrich_taxa_dataframe,
)
from src.app.components.data.species_expansion import explode_species


def register_callbacks(app):
    @app.callback(Output("page-content", "children"), Input("url", "pathname"), State("url", "search"))
    def display_page(pathname: str, search_query: str | None = None):
        processed_data = get_processed_data()

        # Home
        if pathname in (None, "/"):
            from src.app.components.main import home_page
            return home_page()

        # Taxa selection page
        if pathname == "/taxa":
            return taxa_selection_page()

        # Taxa detail page
        if pathname and pathname.startswith("/taxa/"):
            taxon_name = pathname.split("/taxa/", 1)[1]
            # Counting mode via query string: ?count=species|paper
            counting_mode = "paper"
            try:
                from urllib.parse import parse_qs
                qs = parse_qs((search_query or "").lstrip("?"))
                cm = (qs.get("count", ["paper"]) or ["paper"])[0]
                if cm in {"paper", "species"}:
                    counting_mode = cm
            except Exception:
                counting_mode = "paper"

            # Filter data by selected taxon
            df, analytics_df, n_studies = filter_data_by_taxon(processed_data, taxon_name, counting_mode)

            # Map and top countries
            country_counts = None
            top_countries_table = None
            map_fig = None
            missing_region = False
            if not df.empty and "Country" in df.columns:
                missing_region = df["Country"].isin(["No country data available"]).any()
                mappable = df[df["Country"].notna() & (df["Country"] != "No country data available")]
                if not mappable.empty:
                    # Robust counts across pandas versions (avoid value_counts naming quirks)
                    country_counts = (
                        mappable.groupby("Country").size().reset_index(name="Studies").sort_values("Studies", ascending=False)
                    )
                    map_fig = create_map_figure(country_counts)
                    top_countries = country_counts.head(5)
                    if not top_countries.empty:
                        top_countries_table = html.Table([
                            html.Thead(html.Tr([html.Th("Country"), html.Th("Studies Collected")])),
                            html.Tbody([
                                html.Tr([html.Td(str(row.Country)), html.Td(str(row.Studies))])
                                for row in top_countries.itertuples()
                            ]),
                        ], className="top-countries-table")
                if top_countries_table is None:
                    top_countries_table = html.Table([
                        html.Tr([html.Td("No country data available", colSpan=2)])
                    ], className="top-countries-table")
            else:
                top_countries_table = html.Table([
                    html.Tr([html.Td("No country data available", colSpan=2)])
                ], className="top-countries-table")

            # Enrich dataframe to populate cache (non-destructive)
            try:
                analytics_df = enrich_taxa_dataframe(analytics_df, taxon_name)
            except Exception:
                pass

            # Species enriched table (only when named species exist)
            species_table = None
            if not analytics_df.empty and ("Species" in analytics_df.columns or "Species List" in analytics_df.columns):
                # Use exploded species to list specific species even in per-paper mode
                try:
                    species_df = explode_species(analytics_df)
                except Exception:
                    species_df = analytics_df
                base_col = "Species" if "Species" in species_df.columns else "Species List"
                svals = species_df[base_col].astype(str).str.strip().str.lower()
                specific_df = species_df[~svals.isin({"", "multiple", "not specified", "—"})]
                if not specific_df.empty:
                    table_rows = build_species_table_rows(specific_df, taxon_name)
                    if table_rows:
                        species_table = html.Div([
                            dash_table.DataTable(
                                id="species-table",
                                columns=[
                                    {"name": "Scientific Name", "id": "Scientific Name"},
                                    {"name": "Common Name", "id": "Common Name"},
                                    {"name": "Known Human Pathogens", "id": "Known Human Pathogens"},
                                ],
                                data=table_rows,  # type: ignore[arg-type]
                                sort_action="native",
                                filter_action="none",
                                page_size=10,
                                style_table={"overflowX": "auto"},
                                style_cell={"padding": "10px", "whiteSpace": "normal", "height": "auto"},
                                style_header={"backgroundColor": "#f3f4f6", "fontWeight": "700"},
                            ),
                            html.Small(
                                "Pathogen list is non-exhaustive; indicative only.",
                                className="muted",
                                style={"display": "block", "marginTop": "8px", "color": "#6b7280"},
                            ),
                        ], className="species-table-block")

            # Year range
            year_range = None
            if not analytics_df.empty and "Year" in analytics_df.columns:
                years = pd.to_numeric(analytics_df["Year"], errors="coerce").dropna().astype(int)
                if not years.empty:
                    year_range = f"{years.min()} – {years.max()}"

            # ML Category bar and donut
            ml_cat_fig = None
            ml_cat_donut = None
            if not analytics_df.empty and "ML Algorithm Category" in analytics_df.columns:
                ml_cat_counts = analytics_df["ML Algorithm Category"].value_counts().reset_index()
                ml_cat_counts.columns = ["ML Category", "Count"]
                ml_cat_fig = create_ml_cat_bar_chart(ml_cat_counts)
                ml_cat_donut = create_ml_cat_donut_chart(ml_cat_counts)

            # ML Method pie chart
            ml_method_fig = None
            if not analytics_df.empty and "ML Algorithm Specific" in analytics_df.columns:
                methods_series = analytics_df["ML Algorithm Specific"].dropna().astype(str)
                methods = []
                for item in methods_series:
                    parts = [p.strip() for p in item.replace(";", ",").split(",") if p.strip()]
                    methods.extend(parts)
                if methods:
                    s = pd.Series(methods)
                    vc = s.value_counts().reset_index()
                    vc.columns = ["ML Method", "Count"]
                    if len(vc) > 10:
                        top = vc.iloc[:10].copy()
                        other_count = int(vc.iloc[10:]["Count"].sum())
                        vc = pd.concat([top, pd.DataFrame([{"ML Method": "Other", "Count": other_count}])], ignore_index=True)
                    ml_method_fig = create_ml_method_pie_chart(vc)

            # Year trend line
            year_fig = None
            if not analytics_df.empty and "Year" in analytics_df.columns:
                year_counts = (
                    pd.to_numeric(analytics_df["Year"], errors="coerce").dropna().astype(int).value_counts().reset_index()
                )
                year_counts.columns = ["Year", "Studies"]
                year_counts = year_counts.sort_values("Year")
                if year_counts["Studies"].sum() > 1:
                    year_fig = create_year_trend_line(year_counts)

            # Top journals chart
            journal_fig = None
            if not analytics_df.empty and "Journal" in analytics_df.columns:
                journal_counts = analytics_df["Journal"].value_counts().reset_index()
                journal_counts.columns = ["Journal", "Count"]
                if not journal_counts.empty:
                    journal_fig = create_journal_bar_chart(journal_counts)

            # Benchmark summary table and chart
            benchmark_metrics = ["Accuracy", "F1 Score", "Precision", "Recall", "Specificity", "UAR"]
            summary_stats = []
            benchmark_chart_data = {"Metric": [], "Mean": [], "Min": [], "Max": [], "Count": []}
            for metric in benchmark_metrics:
                if metric in analytics_df.columns:
                    vals = pd.to_numeric(analytics_df[metric], errors="coerce").dropna()
                    if not vals.empty:
                        mean = float(np.nanmean(vals))
                        minv = float(np.nanmin(vals))
                        maxv = float(np.nanmax(vals))
                        count = int(vals.count())
                        summary_stats.append(
                            html.Tr([
                                html.Td(metric, style={"padding": "8px 12px"}),
                                html.Td(f"{mean:.3f}", style={"padding": "8px 8px", "textAlign": "center"}),
                                html.Td(f"{minv:.3f}", style={"padding": "8px 8px", "textAlign": "center"}),
                                html.Td(f"{maxv:.3f}", style={"padding": "8px 8px", "textAlign": "center"}),
                                html.Td(f"{count}", style={"padding": "8px 8px", "textAlign": "center"}),
                            ])
                        )
                        benchmark_chart_data["Metric"].append(metric)
                        benchmark_chart_data["Mean"].append(mean)
                        benchmark_chart_data["Min"].append(minv)
                        benchmark_chart_data["Max"].append(maxv)
                        benchmark_chart_data["Count"].append(count)
            benchmark_fig = create_benchmark_bar_chart(benchmark_chart_data)

            # Render taxa detail page
            return html.Div([
                html.Div([
                    html.Div([
                        dcc.Link("← Taxa", href=f"/taxa{search_query or ''}", className="breadcrumb-link"),
                        html.Span(f"/ {taxon_name}", className="breadcrumb-current"),
                    ], className="breadcrumb"),
                    html.H2(f"{taxon_name} Studies", className="taxa-title"),
                    html.P(
                        f"Showing {n_studies} studies for {taxon_name}." + (f"  Years: {year_range}" if year_range else ""),
                        className="taxa-desc",
                    ),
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
                                    "margin": "0 auto",
                                },
                            )
                            if map_fig
                            else None,
                            (
                                None
                                if map_fig or (missing_region and country_counts is not None and country_counts["Country"].nunique() > 0)
                                else html.Div("No country data available.", className="section-placeholder")
                            ),
                        ], style={
                            "background": "#fff",
                            "borderRadius": "18px",
                            "boxShadow": "0 4px 32px rgba(0,0,0,0.07)",
                            "padding": "1.5em 1.5em 1.2em 1.5em",
                            "marginBottom": "2.2em",
                        }),
                        html.Div(
                            "Note: Map counts are for studies collected from each region. All analytics below use unique studies only.",
                            className="section-note",
                            style={"fontSize": "1.04em", "color": "#6b7280", "marginTop": "8px", "marginLeft": "2px"},
                        ),
                    ], className="section-block"),
                    html.Div([
                        html.H4("Top Countries", className="section-title"),
                        top_countries_table,
                    ], className="section-block"),
                    html.Div([
                        html.H4("Species in Studies", className="section-title"),
                        species_table if species_table else html.Div("No specific species data available.", className="section-placeholder"),
                    ], className="section-block"),
                    html.Div([
                        html.H4("Analytics", className="section-title"),
                        html.Div([
                            dcc.Graph(figure=ml_cat_fig, config={"displayModeBar": False}) if ml_cat_fig else None,
                            dcc.Graph(figure=ml_cat_donut, config={"displayModeBar": False}) if ml_cat_donut else None,
                            dcc.Graph(figure=ml_method_fig, config={"displayModeBar": False}) if ml_method_fig else None,
                            dcc.Graph(figure=journal_fig, config={"displayModeBar": False}) if journal_fig else None,
                            dcc.Graph(figure=year_fig, config={"displayModeBar": False}) if year_fig else None,
                        ], style={"display": "grid", "gridTemplateColumns": "repeat(auto-fit, minmax(260px, 1fr))", "gap": "18px"}),
                    ], className="section-block"),
                    html.Div([
                        html.H4("Benchmark Summary", className="section-title"),
                        (dcc.Graph(figure=benchmark_fig, config={"displayModeBar": False}) if benchmark_fig else None),
                        create_benchmark_summary_table(summary_stats),
                    ], className="section-block"),
                    html.Div([
                        html.H4("Papers", className="section-title"),
                        html.Ul([
                            html.Li([
                                html.A(
                                    row["Title"],
                                    href=row.get("DOI/Link", "#"),
                                    target="_blank",
                                    title=(
                                        ", ".join(
                                            str(r.Country)
                                            for r in df[df["Title"] == row["Title"]].itertuples()
                                            if hasattr(r, "Country") and pd.notna(r.Country)
                                        )
                                        if "Country" in df.columns and "Title" in df.columns
                                        else ""
                                    ),
                                )
                            ])
                            for _, row in analytics_df.iterrows()
                        ], className="papers-list"),
                    ], className="section-block"),
                ], className="taxa-analytics-container"),
            ], className="page-bg")

        # Visualizations page
        if pathname == "/visualizations":
            from src.app.components.vizualization_tab_components.layout import layout as dashboard_layout
            return dashboard_layout

        # Not found
        from src.app.components.main import not_found_page
        return not_found_page()

    # Explore by Taxa: Sort control updates grid and live region
    # Initialize sort dropdown from URL or localStorage
    @app.callback(
        Output("taxa-sort", "value"),
        [Input("url", "search"), Input("taxa-sort-store", "data")],
        State("url", "pathname"),
        prevent_initial_call=False,
    )
    def init_sort_value(search: str, store_data, pathname: str):
        if pathname != "/taxa":
            return dash.no_update
        valid = {"az", "za", "most", "least"}
        value = None
        if search:
            try:
                from urllib.parse import parse_qs
                qs = parse_qs(search.lstrip("?"))
                cand = (qs.get("sort", [None]) or [None])[0]
                if cand in valid:
                    value = cand
            except Exception:
                value = None
        if not value and isinstance(store_data, dict):
            cand = store_data.get("value")
            if cand in valid:
                value = cand
        if value not in valid:
            value = "az"
        return value

    # When sort changes, update URL query and localStorage
    @app.callback(
        [Output("url", "search", allow_duplicate=True), Output("taxa-sort-store", "data", allow_duplicate=True)],
        Input("taxa-sort", "value"),
        State("url", "pathname"),
        prevent_initial_call=True,
    )
    def persist_sort_to_url_and_store(sort_value: str, pathname: str):
        if pathname != "/taxa":
            return dash.no_update, dash.no_update
        valid = {"az", "za", "most", "least"}
        value = sort_value if sort_value in valid else "az"
        search = f"?sort={value}"
        return search, {"value": value}

    # Explore by Taxa: Sort control updates grid and live region
    @app.callback(
        [Output("taxa-card-grid", "children"), Output("taxa-sort-aria", "children")],
        [Input("taxa-sort", "value"), Input("url", "search")],
        State("url", "pathname"),
        prevent_initial_call=False,
    )
    def sort_taxa_grid(sort_value: str, search: str, pathname: str):
        if pathname != "/taxa":
            return dash.no_update, dash.no_update
        # Defaults
        if not sort_value:
            # Fallback to URL search param
            value = None
            if search:
                try:
                    from urllib.parse import parse_qs
                    qs = parse_qs(search.lstrip("?"))
                    cand = (qs.get("sort", [None]) or [None])[0]
                    value = cand
                except Exception:
                    value = None
            sort_value = value or "az"

        processed = get_processed_data()
        # Count unique studies per order (by Title, fallback DOI/Link)
        if "Title" in processed.columns:
            dedup = processed.drop_duplicates(subset="Title")
        elif "DOI/Link" in processed.columns:
            dedup = processed.drop_duplicates(subset="DOI/Link")
        else:
            dedup = processed

        study_counts = (
            dedup.groupby("Taxa Order List").size().to_dict()
            if "Taxa Order List" in dedup.columns
            else {}
        )

        # Taxa list from filter options to ensure consistent set
        filter_opts = get_filter_options()
        taxa_options = filter_opts.get("taxa_options", [])
        taxa_names = [opt["value"] for opt in taxa_options if opt.get("value") and opt["value"] != "all"]
        taxa_names = list(dict.fromkeys(taxa_names))  # preserve order

        # Sorting strategies
        if sort_value == "az":
            ordered = sorted(taxa_names)
            aria = "Sorted by Alphabetical A to Z."
        elif sort_value == "za":
            ordered = sorted(taxa_names, reverse=True)
            aria = "Sorted by Alphabetical Z to A."
        elif sort_value == "most":
            ordered = sorted(
                taxa_names,
                key=lambda t: (-int(study_counts.get(t, 0)), t)
            )
            aria = "Sorted by Most studied first."
        elif sort_value == "least":
            ordered = sorted(
                taxa_names,
                key=lambda t: (int(study_counts.get(t, 0)), t)
            )
            aria = "Sorted by Least studied first."
        else:
            ordered = sorted(taxa_names)
            aria = "Sorted by Alphabetical A to Z."

        # Build cards
        cards = []
        for taxa in ordered:
            img_src = TAXA_IMAGES.get(taxa, "/assets/taxa/default.png")
            color = TAXA_COLORS.get(taxa, "#e5e7eb")
            hover_rgba = color + "1A" if isinstance(color, str) and len(color) == 7 else color
            cards.append(
                dcc.Link([
                    html.Div([
                        html.Div([
                            html.Img(src=img_src, className="taxa-card-img", alt=taxa, style={}),
                        ], className="taxa-card-img-ring", style={"background": color}),
                        html.Div(taxa, className="taxa-card-title")
                    ], className="taxa-card", style={"--taxa-accent": color, "--taxa-hover": hover_rgba})
                ], href=f"/taxa/{taxa}{search or ''}", className="taxa-link")
            )

        return cards, aria
