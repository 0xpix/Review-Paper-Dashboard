import dash
import dash_bootstrap_components as dbc

import src.app.pages as pages

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP], suppress_callback_exceptions=True)
app.title = "Paper Review Dashboard"
server = app.server  # Needed for deployment

# Use the multipage layout
app.layout = pages.serve_layout

# Register routing callbacks
pages.register_callbacks(app)
