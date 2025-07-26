import dash
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc
import pandas as pd
import os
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
    # Filter processed_data for this taxon
    df = processed_data[processed_data["Taxa Order List"] == taxon_name]
    n_studies = len(df)
    # Placeholder: you can add more analytics here
    return html.Div([
        html.Div([
            html.Div([
                dcc.Link("← Taxa", href="/taxa", className="breadcrumb-link"),
                html.Span(f"/ {taxon_name}", className="breadcrumb-current")
            ], className="breadcrumb"),
            html.H2(f"{taxon_name} Studies", className="taxa-title"),
            html.P(f"Showing {n_studies} studies for {taxon_name}.", className="taxa-desc"),
            # --- Map Placeholder ---
            html.Div([
                html.H4("Study Locations", className="section-title"),
                html.Div("[Map visualization here]", className="section-placeholder")
            ], className="section-block"),
            # --- Charts Placeholder ---
            html.Div([
                html.H4("Analytics", className="section-title"),
                html.Div("[Charts for ML categories, methods, year trends]", className="section-placeholder")
            ], className="section-block"),
            # --- Benchmark Placeholder ---
            html.Div([
                html.H4("Benchmark Summary", className="section-title"),
                html.Div("[Benchmark summary: accuracy, F1, etc.]", className="section-placeholder")
            ], className="section-block"),
            # --- Papers List ---
            html.Div([
                html.H4("Papers", className="section-title"),
                html.Ul([
                    html.Li([
                        html.A(row['Title'], href=row.get('DOI/Link', '#'), target="_blank")
                    ]) for _, row in df.iterrows()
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
