import plotly.graph_objects as go
from dash import Input, Output, html
import pandas as pd
import numpy as np
from src.app.app import app
from src.app.components.data_loader import processed_data, country_gdf, geojson_data


def filter_data(selected_year, selected_ml_category):
    """Filter data based on selected year and ML category"""
    filtered_data = processed_data.copy()

    # Filter by year
    if selected_year != "all":
        filtered_data = filtered_data[filtered_data["Year"] == selected_year]

    # Filter by ML category
    if selected_ml_category != "all":
        filtered_data = filtered_data[filtered_data["ML Algorithm Category"] == selected_ml_category]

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
    [
        Output("choropleth-map", "figure"),
        Output("summary-stats", "children"),
    ],
    [
        Input("year-dropdown", "value"),
        Input("ml-category-dropdown", "value"),
    ]
)
def update_map_and_stats(selected_year, selected_ml_category):
    """Update both map and summary statistics"""

    # Filter data
    filtered_data = filter_data(selected_year, selected_ml_category)

    # Create summary statistics
    total_studies = len(filtered_data)
    unique_countries = len(filtered_data['Country'].dropna().unique()) if not filtered_data.empty else 0

    summary_stats = html.Div([
        html.H4("Summary", className="summary-title"),
        html.P(f"Studies: {total_studies}", className="summary-item"),
        html.P(f"Countries: {unique_countries}", className="summary-item"),
    ])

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
                years = eval(row['Year']) if row['Year'] != '' and row['Year'] != 'nan' else []
                if years:
                    text += f"Years: {', '.join(map(str, sorted(set(years))))}<br>"

                # Add ML categories if available
                ml_cats = eval(row['ML Algorithm Category']) if row['ML Algorithm Category'] != '' and row['ML Algorithm Category'] != 'nan' else []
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
        title={
            'text': f"Bioacoustics ML Studies Distribution {f'({selected_year})' if selected_year != 'all' else '(All Years)'}",
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 16}
        },
        margin={"r": 0, "t": 50, "l": 0, "b": 0},
        height=600,
        uirevision="constant",  # Maintains zoom/pan state
    )

    return fig, summary_stats
