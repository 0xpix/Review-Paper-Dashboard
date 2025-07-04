import plotly.graph_objects as go
from dash import Input, Output, State, html, dcc
import pandas as pd
from src.app.app import app
from src.app.components.data_loader import processed_data, country_gdf, geojson_data, ml_categories, taxa_options

@app.callback(
    Output("conditional-dropdowns", "children"),
    Input("variables-dropdown", "value")
)
def show_variable_dropdowns(variables_selected):
    if not variables_selected:
        return []

    children = []

    if "ml_categories" in variables_selected:
        children.append(html.Div([
            html.Label("Select ML Category:", className="sidebar-label"),
            dcc.Dropdown(
                id="ml-category-dropdown",
                options=[{"label": "All Categories", "value": "all"}] +
                        [{"label": str(cat), "value": str(cat)} for cat in ml_categories],  # type: ignore
                value="all",
                clearable=False
            ),
            html.Br(className="sidebar-br")
        ]))

    if "region" in variables_selected:
        children.append(html.Div([
            html.Label("Select Region:", className="sidebar-label"),
            dcc.Dropdown(
                id="region-dropdown",
                options=[{"label": "All Regions", "value": "all"}] +
                        [{"label": str(region), "value": str(region)} for region in
                         sorted(processed_data['Region Broad'].dropna().unique())],  # type: ignore
                value="all",
                clearable=False
            ),
            html.Br(className="sidebar-br")
        ]))

    if "taxa" in variables_selected:
        children.append(html.Div([
            html.Label("Select Taxa:", className="sidebar-label"),
            dcc.Dropdown(
                id="taxa-dropdown",
                options=taxa_options,  # type: ignore
                value="all",
                clearable=False
            ),
            html.Br(className="sidebar-br")
        ]))

    return children


# Callback to update filter store when main dropdowns change
@app.callback(
    Output("filter-store", "data"),
    [
        Input("year-dropdown", "value"),
        Input("variables-dropdown", "value")
    ],
    [
        State("filter-store", "data")
    ]
)
def update_filter_store_main(year_value, variables_selected, current_store):
    """Update the filter store when main dropdowns change"""
    # Start with current store data or defaults
    new_store = current_store.copy() if current_store else {
        "year": "all",
        "ml_category": "all",
        "region": "all",
        "taxa": "all"
    }

    # Update year (always available)
    new_store["year"] = year_value if year_value is not None else "all"

    # Reset other filters if they're not selected in variables dropdown
    if not variables_selected or "ml_categories" not in variables_selected:
        new_store["ml_category"] = "all"
    if not variables_selected or "region" not in variables_selected:
        new_store["region"] = "all"
    if not variables_selected or "taxa" not in variables_selected:
        new_store["taxa"] = "all"

    return new_store


# Separate callbacks for dynamic dropdowns
@app.callback(
    Output("filter-store", "data", allow_duplicate=True),
    [Input("ml-category-dropdown", "value")],
    [State("filter-store", "data")],
    prevent_initial_call=True
)
def update_ml_category_filter(value, current_store):
    """Update ML category filter"""
    new_store = current_store.copy() if current_store else {"year": "all", "ml_category": "all", "region": "all", "taxa": "all"}
    new_store["ml_category"] = value if value is not None else "all"
    return new_store


@app.callback(
    Output("filter-store", "data", allow_duplicate=True),
    [Input("region-dropdown", "value")],
    [State("filter-store", "data")],
    prevent_initial_call=True
)
def update_region_filter(value, current_store):
    """Update region filter"""
    new_store = current_store.copy() if current_store else {"year": "all", "ml_category": "all", "region": "all", "taxa": "all"}
    new_store["region"] = value if value is not None else "all"
    return new_store


@app.callback(
    Output("filter-store", "data", allow_duplicate=True),
    [Input("taxa-dropdown", "value")],
    [State("filter-store", "data")],
    prevent_initial_call=True
)
def update_taxa_filter(value, current_store):
    """Update taxa filter"""
    new_store = current_store.copy() if current_store else {"year": "all", "ml_category": "all", "region": "all", "taxa": "all"}
    new_store["taxa"] = value if value is not None else "all"
    return new_store

def filter_data(selected_year, selected_ml_category=None, selected_region=None, selected_taxa=None):
    """Filter data based on selected filters"""
    filtered_data = processed_data.copy()

    # Filter by year
    if selected_year != "all":
        filtered_data = filtered_data[filtered_data["Year"] == selected_year]

    # Filter by ML category
    if selected_ml_category and selected_ml_category != "all":
        filtered_data = filtered_data[filtered_data["ML Algorithm Category"] == selected_ml_category]

    # Filter by region
    if selected_region and selected_region != "all":
        filtered_data = filtered_data[filtered_data["Region Broad"] == selected_region]

    # Filter by taxa
    if selected_taxa and selected_taxa != "all":
        filtered_data = filtered_data[filtered_data["Taxa Order List"] == selected_taxa]

    return filtered_data


def aggregate_country_data(filtered_data):
    """Aggregate study counts by country"""
    if filtered_data.empty:
        return pd.DataFrame()

    # Count studies per country
    country_counts = filtered_data.groupby('Country').agg({
        'id': 'count',  # Count number of studies
        'Year': lambda x: list(x.unique()),  # List of years
        'ML Algorithm Category': lambda x: list(x.unique()),  # List of ML categories
    }).reset_index()

    country_counts = country_counts.rename(columns={'id': 'study_count'})

    # Merge with country geodata
    merged_data = country_gdf.merge(
        country_counts,
        left_on='NAME',
        right_on='Country',
        how='left'
    )

    # Fill NaN values
    merged_data['study_count'] = merged_data['study_count'].fillna(0).astype(int)
    merged_data['Year'] = merged_data['Year'].fillna('').astype(str)
    merged_data['ML Algorithm Category'] = merged_data['ML Algorithm Category'].fillna('').astype(str)

    return merged_data


@app.callback(
    Output("choropleth-map", "figure"),
    [
        Input("filter-store", "data")
    ]
)
def update_map(filter_data_store):
    """Update map based on all selected filters"""

    # Extract filter values from store
    selected_year = filter_data_store.get("year", "all")
    selected_ml_category = filter_data_store.get("ml_category", "all")
    selected_region = filter_data_store.get("region", "all")
    selected_taxa = filter_data_store.get("taxa", "all")

    # Filter data
    filtered_data = filter_data(selected_year, selected_ml_category, selected_region, selected_taxa)

    # Aggregate country data
    country_data = aggregate_country_data(filtered_data)

    # Create the map figure
    fig = go.Figure()

    # Base layer (all countries in light gray)
    fig.add_trace(
        go.Choroplethmapbox(
            geojson=geojson_data,
            locations=country_gdf["NAME"],
            z=[0] * len(country_gdf),
            colorscale=[[0, "rgba(220,220,220,0.3)"], [1, "rgba(220,220,220,0.3)"]],
            featureidkey="properties.NAME",
            showscale=False,
            hoverinfo="none",
            name="Countries"
        )
    )

    # Data layer (countries with studies)
    if not country_data.empty and country_data['study_count'].max() > 0:
        # Filter to only countries with studies
        countries_with_data = country_data[country_data['study_count'] > 0]

        if not countries_with_data.empty:
            # Create custom hover text
            hover_text = []
            for idx, row in countries_with_data.iterrows():
                text = f"<b>{row['NAME']}</b><br>"
                text += f"Studies: {row['study_count']}<br>"

                # Add years if available
                try:
                    years = eval(str(row['Year'])) if str(row['Year']) not in ['', 'nan', 'None'] else []
                except:
                    years = []
                if years:
                    text += f"Years: {', '.join(map(str, sorted(set(years))))}<br>"

                # Add ML categories if available
                try:
                    ml_cats = eval(str(row['ML Algorithm Category'])) if str(row['ML Algorithm Category']) not in ['', 'nan', 'None'] else []
                except:
                    ml_cats = []
                if ml_cats:
                    unique_cats = list(set(ml_cats))
                    text += f"ML Categories: {', '.join(unique_cats)}"

                hover_text.append(text)

            fig.add_trace(
                go.Choroplethmapbox(
                    geojson=geojson_data,
                    locations=countries_with_data["NAME"],
                    z=countries_with_data["study_count"],
                    colorscale="Viridis",
                    zmin=0,
                    zmax=countries_with_data["study_count"].max(),
                    featureidkey="properties.NAME",
                    showscale=True,
                    colorbar=dict(
                        title="Number of Studies",
                        x=0.02,
                        xanchor="left",
                        thickness=15,
                        len=0.7,
                        bgcolor="rgba(255,255,255,0.8)",
                        bordercolor="rgba(0,0,0,0.2)",
                        borderwidth=1,
                    ),
                    hovertemplate='%{hovertext}<extra></extra>',
                    hovertext=hover_text,
                    name="Studies"
                )
            )

    # Update layout
    fig.update_layout(
        mapbox=dict(
            style="open-street-map",
            zoom=2,
            center={"lat": 20, "lon": 0}
        ),
        margin={"r": 0, "t": 50, "l": 0, "b": 0},
        height=600,
        uirevision="constant",  # Maintains zoom/pan state
    )

    return fig
