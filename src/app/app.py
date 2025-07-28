
import dash
import dash_bootstrap_components as dbc
from src.app.cache_config import cache

import src.app.components.main as main
from src.app.components.taxa_tab_components.routing_callbacks import register_callbacks

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP], suppress_callback_exceptions=True)
app.title = "Paper Review Dashboard"
server = app.server  # Needed for deployment

# Initialize cache with the Flask server
cache.init_app(app.server)

# Use the multipage layout
app.layout = main.serve_layout

# Register routing callbacks
register_callbacks(app)
