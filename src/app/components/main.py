from dash import dcc, html
from src.app.components.taxa_tab_components.routing_callbacks import register_callbacks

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

def serve_layout():
    return html.Div([
        dcc.Location(id="url", refresh=False),
        html.Div(id="page-content")
    ])

def not_found_page():
    return html.Div([
        html.H2("404 - Page Not Found", className="notfound-title"),
        dcc.Link("Go Home", href="/", className="notfound-link")
    ], className="notfound-container page-bg")
