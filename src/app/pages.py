from dash import dcc, html, Input, Output
from src.app.components.data_processing import processed_data, filter_options

# --- Taxa image/icon mapping (add your own images to assets/taxa/)
TAXA_IMAGES = {
    "Artiodactyls": "/assets/images/Artiodactyls.png",
    "Carnivora": "/assets/images/Carnivora.png",
    "Chiroptera": "/assets/images/Chiroptera.png",
    "Primates": "/assets/images/Primates.png",
    "Proboscideans": "/assets/images/Proboscideans.png",
    "Rodentia": "/assets/images/Rodentia.png",
    "Treeshrew": "/assets/images/Treeshrew.png",
}

# Pastel color mapping for taxa
TAXA_COLORS = {
    "Artiodactyls": "#D6B18A",
    "Carnivora": "#8E6E6E",
    "Chiroptera": "#6C7A89",
    "Primates": "#A3B18A",
    "Proboscideans": "#A0C4FF",
    "Rodentia": "#CBAACB",
    "Treeshrew": "#E6B89C"
}

# --- Home Page Layout ---
def home_page():
    return html.Div([
        html.Div([
            html.H1("Review Paper Dashboard", className="home-title"),
            html.P("A visual exploration of ML studies by taxa and analytics.", className="home-desc"),
            html.Div([
                dcc.Link([
                    html.Div([
                        html.Div("🔬", className="home-card-icon"),
                        html.H3("Explore by Taxa", className="home-card-title"),
                        html.P("Browse studies by animal order.", className="home-card-desc")
                    ], className="home-card")
                ], href="/taxa", className="home-link"),
                dcc.Link([
                    html.Div([
                        html.Div("📊", className="home-card-icon"),
                        html.H3("Explore Visualizations", className="home-card-title"),
                        html.P("See global analytics and trends.", className="home-card-desc")
                    ], className="home-card")
                ], href="/visualizations", className="home-link")
            ], className="home-card-row")
        ], className="home-container")
    ], className="page-bg")

# --- Taxa Selection Page Layout ---
def taxa_selection_page():
    taxa_options = filter_options.get('taxa_options', [])
    taxa_names = [opt['value'] for opt in taxa_options if opt['value'] != 'all']
    # Remove duplicates and sort
    taxa_names = sorted(set(taxa_names))
    cards = []
    for taxa in taxa_names:
        img_src = TAXA_IMAGES.get(taxa, "/assets/taxa/default.png")
        color = TAXA_COLORS.get(taxa, "#e5e7eb")
        hover_rgba = color + "1A" if len(color) == 7 else color  # 10% opacity for hover
        cards.append(
            dcc.Link([
                html.Div([
                    html.Div([
                        html.Img(src=img_src, className="taxa-card-img", alt=taxa, style={}),
                    ], className="taxa-card-img-ring", style={"background": color}),
                    html.Div(taxa, className="taxa-card-title")
                ], className="taxa-card", style={"--taxa-accent": color, "--taxa-hover": hover_rgba})
            ], href=f"/taxa/{taxa}", className="taxa-link")
        )
    return html.Div([
        html.Div([
            html.Div([
                dcc.Link("← Home", href="/", className="breadcrumb-link"),
                html.Span("/ Explore by Taxa", className="breadcrumb-current")
            ], className="breadcrumb"),
            html.H2("Explore by Taxa", className="taxa-title"),
            html.P("Select a taxa order to view studies and analytics.", className="taxa-desc"),
            html.Div(cards, className="taxa-card-grid")
        ], className="taxa-container")
    ], className="page-bg")

# --- Taxa Analytics Page Layout ---
def taxa_analytics_page(taxon_name):
    import plotly.express as px
    import numpy as np
    import pandas as pd
    # Filter processed_data for this taxon (exploded for map)
    df = processed_data[processed_data["Taxa Order List"] == taxon_name]
    # Deduplicated for analytics (by Title, fallback to DOI/Link if needed)
    if "Title" in df.columns:
        analytics_df = df.drop_duplicates(subset="Title")
    elif "DOI/Link" in df.columns:
        analytics_df = df.drop_duplicates(subset="DOI/Link")
    else:
        analytics_df = df.copy()
    n_studies = len(analytics_df)

    # --- Map Visualization (Minimalist Redesign) ---
    map_fig = None
    country_counts = None
    accent = TAXA_COLORS.get(taxon_name, "#A3B18A")
    missing_region = False
    if not df.empty and "Country" in df.columns:
        country_counts = df["Country"].value_counts().reset_index()
        country_counts.columns = ["Country", "Studies"]
        # Check for missing/blank/unknown regions
        n_missing = df["Country"].isna().sum() + (df["Country"] == "").sum() + (df["Country"].str.lower() == "unknown").sum()
        missing_region = n_missing > 0
        if not country_counts.empty and country_counts["Country"].nunique() > 0:
            map_fig = px.choropleth(
                country_counts,
                locations="Country",
                locationmode="country names",
                color="Studies",
                color_continuous_scale=px.colors.sequential.Plasma,
                hover_name="Country",
                hover_data={"Studies": True, "Country": False},
            )
            map_fig.update_geos(
                showcountries=True, countrycolor="#e5e7eb",
                showcoastlines=False, showframe=False, bgcolor="#f9fafb"
            )
            map_fig.update_layout(
                margin={"r":0,"t":0,"l":0,"b":0},
                height=480,
                coloraxis_colorbar=dict(
                    title={
                        "text": "Studies Collected",
                        "side": "right",
                        "font": {"color": "#6b7280", "size": 14}
                    },
                    thickness=14,
                    len=0.5,
                    bgcolor="#fff",
                    outlinewidth=0,
                    tickfont=dict(color="#6b7280", size=13),
                    xpad=8,
                ),
                plot_bgcolor="#f9fafb",
                paper_bgcolor="#f9fafb",
                font=dict(family="Inter, Arial", color="#23272f", size=15),
                showlegend=False,
                dragmode="zoom",
            )
            map_fig.update_traces(marker_line_width=0.7, marker_line_color="#e5e7eb")

    # --- Top Countries Table ---
    top_countries = country_counts.head(5) if country_counts is not None else None
    top_countries_table = html.Table([
        html.Thead(html.Tr([html.Th("Country"), html.Th("Studies Collected")])) ,
        html.Tbody([
            html.Tr([html.Td(row.Country), html.Td(row.Studies)])
            for row in top_countries.itertuples()
        ]) if top_countries is not None else html.Tr([html.Td("No data", colSpan=2)])
    ], className="top-countries-table")

    # --- Species List ---
    species_list = None
    if not analytics_df.empty and "Species" in analytics_df.columns:
        species = analytics_df["Species"].dropna().unique()
        if len(species) > 0:
            species_list = html.Ul([html.Li(s) for s in species], className="species-list")

    # --- Year Range Highlight ---
    year_range = None
    if not analytics_df.empty and "Year" in analytics_df.columns:
        years = analytics_df["Year"].dropna().astype(int)
        if not years.empty:
            year_range = f"{years.min()} – {years.max()}"

    # --- ML Category Bar Chart & Donut ---
    ml_cat_fig = None
    ml_cat_donut = None
    if not analytics_df.empty and "ML Algorithm Category" in analytics_df.columns:
        ml_cat_counts = analytics_df["ML Algorithm Category"].value_counts().reset_index()
        ml_cat_counts.columns = ["ML Category", "Count"]
        ml_cat_fig = px.bar(
            ml_cat_counts,
            x="ML Category",
            y="Count",
            color="ML Category",
            color_discrete_sequence=px.colors.qualitative.Pastel,
            title="ML Categories Used"
        )
        ml_cat_fig.update_layout(showlegend=False, height=260, margin={"l":30,"r":10,"t":40,"b":40})
        # Donut chart for ML categories
        ml_cat_donut = px.pie(
            ml_cat_counts,
            names="ML Category",
            values="Count",
            hole=0.5,
            color_discrete_sequence=px.colors.qualitative.Pastel,
            title="ML Category Distribution"
        )
        ml_cat_donut.update_layout(height=220, margin={"l":10,"r":10,"t":40,"b":10})

    # --- ML Method Pie Chart (limit to top 10, group rest as 'Other') ---
    ml_method_fig = None
    if not analytics_df.empty and "ML Algorithm Specific" in analytics_df.columns:
        ml_method_counts = analytics_df["ML Algorithm Specific"].value_counts().reset_index()
        ml_method_counts.columns = ["ML Method", "Count"]
        if len(ml_method_counts) > 10:
            top_methods = ml_method_counts.iloc[:10]
            other_count = ml_method_counts.iloc[10:]["Count"].sum()
            ml_method_counts = top_methods.append({"ML Method": "Other", "Count": other_count}, ignore_index=True)
        ml_method_fig = px.pie(
            ml_method_counts,
            names="ML Method",
            values="Count",
            color_discrete_sequence=px.colors.qualitative.Pastel,
            title="ML Methods Used"
        )
        ml_method_fig.update_layout(height=260, margin={"l":10,"r":10,"t":40,"b":10})

    # --- Year Trend Line Chart (only if >1 study) ---
    year_fig = None
    if not analytics_df.empty and "Year" in analytics_df.columns:
        year_counts = analytics_df["Year"].value_counts().sort_index().reset_index()
        year_counts.columns = ["Year", "Studies"]
        if year_counts["Studies"].sum() > 1:
            year_fig = px.line(
                year_counts,
                x="Year",
                y="Studies",
                markers=True,
                title="Studies Over Time"
            )
            year_fig.update_traces(line_color="#A3B18A")
            year_fig.update_layout(height=220, margin={"l":30,"r":10,"t":40,"b":40})

    # --- Top Journals Bar Chart ---
    journal_fig = None
    if not analytics_df.empty and "Journal" in analytics_df.columns:
        journal_counts = analytics_df["Journal"].value_counts().reset_index()
        journal_counts.columns = ["Journal", "Count"]
        if len(journal_counts) > 0:
            journal_fig = px.bar(
                journal_counts.head(10),
                x="Journal",
                y="Count",
                color="Journal",
                color_discrete_sequence=px.colors.qualitative.Pastel,
                title="Top Journals"
            )
            journal_fig.update_layout(showlegend=False, height=220, margin={"l":30,"r":10,"t":40,"b":40})

    # --- Benchmark Summary Table & Chart ---
    benchmark_metrics = ["Accuracy", "F1 Score", "Precision", "Recall", "Specificity", "UAR"]
    summary_stats = []
    benchmark_chart_data = {"Metric": [], "Mean": [], "Std": [], "Min": [], "Max": [], "Median": [], "Count": []}
    for metric in benchmark_metrics:
        if metric in analytics_df.columns:
            vals = pd.to_numeric(analytics_df[metric], errors="coerce")
            vals = vals.dropna()
            if not vals.empty:
                mean = np.nanmean(vals)
                std = np.nanstd(vals)
                minv = np.nanmin(vals)
                maxv = np.nanmax(vals)
                median = np.nanmedian(vals)
                count = vals.count()
                summary_stats.append(
                    html.Tr([
                        html.Td(metric, style={"padding": "8px 12px"}),
                        html.Td(f"{mean:.3f}", style={"padding": "8px 8px", "textAlign": "center"}),
                        html.Td(f"{std:.3f}", style={"padding": "8px 8px", "textAlign": "center"}),
                        html.Td(f"{minv:.3f}", style={"padding": "8px 8px", "textAlign": "center"}),
                        html.Td(f"{maxv:.3f}", style={"padding": "8px 8px", "textAlign": "center"}),
                        html.Td(f"{median:.3f}", style={"padding": "8px 8px", "textAlign": "center"}),
                        html.Td(f"{count}", style={"padding": "8px 8px", "textAlign": "center"}),
                    ])
                )
                benchmark_chart_data["Metric"].append(metric)
                benchmark_chart_data["Mean"].append(mean)
                benchmark_chart_data["Std"].append(std)
                benchmark_chart_data["Min"].append(minv)
                benchmark_chart_data["Max"].append(maxv)
                benchmark_chart_data["Median"].append(median)
                benchmark_chart_data["Count"].append(count)

    # Optional: Benchmark summary bar chart (mean for each metric)
    benchmark_fig = None
    if len(benchmark_chart_data["Metric"]) > 0:
        import plotly.graph_objects as go
        benchmark_fig = go.Figure()
        benchmark_fig.add_trace(go.Bar(
            x=benchmark_chart_data["Metric"],
            y=benchmark_chart_data["Mean"],
            error_y=dict(type='data', array=benchmark_chart_data["Std"]),
            marker_color="#A3B18A",
            name="Mean ± Std"
        ))
        benchmark_fig.update_layout(
            title="Benchmark Metrics (Mean ± Std)",
            yaxis_title="Score",
            height=220,
            margin={"l":30,"r":10,"t":40,"b":40},
            plot_bgcolor="#f9fafb",
            paper_bgcolor="#f9fafb",
        )

    return html.Div([
        html.Div([
            html.Div([
                dcc.Link("← Taxa", href="/taxa", className="breadcrumb-link"),
                html.Span(f"/ {taxon_name}", className="breadcrumb-current")
            ], className="breadcrumb"),
            html.H2(f"{taxon_name} Studies", className="taxa-title"),
            html.P(f"Showing {n_studies} studies for {taxon_name}." + (f"  Years: {year_range}" if year_range else ""), className="taxa-desc"),

            # --- Map Visualization ---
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

            # --- Top Countries Table ---
            html.Div([
                html.H4("Top Countries", className="section-title"),
                top_countries_table
            ], className="section-block"),

            # --- Species List ---
            html.Div([
                html.H4("Species in Studies", className="section-title"),
                species_list if species_list else html.Div("No species data available.", className="section-placeholder")
            ], className="section-block"),

            # --- Charts ---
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

            # --- Benchmark Summary ---
            html.Div([
                html.H4("Benchmark Summary", className="section-title"),
                (dcc.Graph(figure=benchmark_fig, config={"displayModeBar": False}) if benchmark_fig else None),
                html.Table([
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
                    html.Tbody(summary_stats if summary_stats else [html.Tr([html.Td("No benchmark data available.", colSpan=7)])])
                ], className="benchmark-table")
            ], className="section-block"),

            # --- Papers List ---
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

# --- Visualizations Page (reuse existing layout) ---
def visualizations_page():
    # Import the main dashboard layout for visualizations
    from src.app.layout import layout as dashboard_layout
    return dashboard_layout

# --- 404 Page ---
def not_found_page():
    return html.Div([
        html.H2("404 - Page Not Found", className="notfound-title"),
        dcc.Link("Go Home", href="/", className="notfound-link")
    ], className="notfound-container page-bg")

# --- Main App Layout with Routing ---
def serve_layout():
    return html.Div([
        dcc.Location(id="url", refresh=False),
        html.Div(id="page-content")
    ])

# --- Register callbacks for routing ---
def register_callbacks(app):
    @app.callback(
        Output("page-content", "children"),
        Input("url", "pathname")
    )
    def display_page(pathname):
        if pathname == "/":
            return home_page()
        elif pathname == "/taxa":
            return taxa_selection_page()
        elif pathname and pathname.startswith("/taxa/"):
            taxon_name = pathname[len("/taxa/"):]
            # Validate taxon_name
            taxa_options = [opt['value'] for opt in filter_options.get('taxa_options', []) if opt['value'] != 'all']
            if taxon_name in taxa_options:
                return taxa_analytics_page(taxon_name)
            else:
                return not_found_page()
        elif pathname == "/visualizations":
            return visualizations_page()
        else:
            return not_found_page()
