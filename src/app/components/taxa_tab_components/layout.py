from dash import dcc, html
from src.app.components.data.data_processing import get_filter_options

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

def taxa_selection_page():
    filter_options = get_filter_options()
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
