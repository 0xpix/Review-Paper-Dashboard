from dash import html, dcc
import dash_bootstrap_components as dbc
import src.app.components.data_loader as dl

# Year dropdown
year_dropdown = dcc.Dropdown(
    id="year-dropdown",
    options=[{"label": str(year), "value": year} for year in dl.years] + [{"label": "All Years", "value": "all"}],
    value="all",
    clearable=False,
)

variables_dropdown = dcc.Dropdown(
    id="variables-dropdown",
    options=[
        {"label": "ML Algorithm Categories", "value": "ml_categories"},
        {"label": "Year", "value": "year"},
        {"label": "Region", "value": "region"},
        {"label": "Taxa", "value": "taxa"},
    ],
    value=[],
    placeholder="Select variables to filter by...",
    clearable=True,
    multi=True
)

# ML Category dropdown
ml_category_dropdown = dcc.Dropdown(
    id="ml-category-dropdown",
    options=[{"label": "All Categories", "value": "all"}] + [{"label": cat, "value": cat} for cat in dl.ml_categories],
    value="all",
    clearable=False,
)

# Visualization Tab Content
visualization_filters = html.Div([
    html.Br(className="sidebar-br"),
    html.Label("Select Year:", className="sidebar-label"),
    year_dropdown,
    html.Br(className="sidebar-br"),
    html.Label("Select Additional Filters:", className="sidebar-label"),
    variables_dropdown,
    html.Br(className="sidebar-br"),
    html.Div(id="conditional-dropdowns")
])
