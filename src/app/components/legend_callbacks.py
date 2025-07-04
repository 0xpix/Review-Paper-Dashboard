from dash import Input, Output, html
from src.app.app import app

@app.callback(
    Output('legend-content', 'children'),
    [
        Input('choropleth-map', 'clickData'),
    ],
    prevent_initial_call=True
)
def update_legend(click_data):
    """Update legend based on map click data"""
    if not click_data:
        return [html.P("Click on a country to see detailed information.", className="legend-instruction")]
    try:
        # Get the clicked country name
        country_name = click_data["points"][0].get("location")

        if country_name:
            # Import here to avoid circular imports
            from src.app.components.data_loader import processed_data

            # Filter data for the clicked country
            country_data = processed_data[processed_data["Country"] == country_name]

            if not country_data.empty:
                # Calculate statistics for this country
                total_studies = len(country_data)
                unique_years = sorted(country_data['Year'].unique())  # type: ignore
                ml_categories = country_data['ML Algorithm Category'].value_counts()  # type: ignore

                # Create legend content
                legend_content = [
                    html.H4(f"{country_name}", className="legend-country-title"),
                    html.P(f"Total Studies: {total_studies}", className="legend-stat"),
                    html.P(f"Years: {', '.join(map(str, unique_years))}", className="legend-stat"),
                    html.Hr(),
                    html.H5("ML Categories:", className="legend-subtitle"),
                ]

                # Add ML category breakdown
                for category, count in ml_categories.items():
                    legend_content.append(
                        html.P(f"• {category}: {count}", className="legend-category")
                    )

                # Add sample paper titles
                sample_papers = country_data['Title'].head(3).tolist()  # type: ignore
                if sample_papers:
                    legend_content.extend([
                        html.Hr(),
                        html.H5("Sample Papers:", className="legend-subtitle"),
                    ])
                    for paper in sample_papers:
                        # Truncate long titles
                        truncated_title = (paper[:80] + '...') if len(paper) > 80 else paper
                        legend_content.append(
                            html.P(f"• {truncated_title}", className="legend-paper")
                        )

                return legend_content
            else:
                return [html.P(f"No data available for {country_name}.", className="legend-no-data")]
        else:
            return [html.P("Invalid country selection.", className="legend-error")]

    except Exception as e:
        return [html.P(f"Error loading country data: {str(e)}", className="legend-error")]
