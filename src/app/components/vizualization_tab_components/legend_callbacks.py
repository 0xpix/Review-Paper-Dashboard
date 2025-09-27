from collections import Counter

from dash import Input, Output, html
from src.app.app import app

# Summary: Callback to update the legend based on map interactions (when clicking on a country)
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
        import base64
        import io
        # Get the clicked country name
        country_name = click_data["points"][0].get("location")

        if country_name:
            # Import here to avoid circular imports
            from src.app.components.data.data_processing import get_processed_data

            # Filter data for the clicked country
            processed_data = get_processed_data()
            country_data = processed_data[processed_data["Country"] == country_name]

            if not country_data.empty:
                # Calculate statistics for this country
                total_studies = len(country_data)
                unique_years = sorted(country_data['Year'].unique())  # type: ignore
                ml_categories = country_data['ML Algorithm Category'].value_counts()  # type: ignore

                # --- ML Categories Section ---
                ml_cat_section = []
                ml_cat_section.append(html.H5("📈 ML Categories:", className="legend-subtitle"))
                for category, count in ml_categories.items():
                    ml_cat_section.append(
                        html.P(f"• {category}: {count}", className="legend-category")
                    )

                # --- Taxa Section (Collapsible) ---
                taxa_counts = country_data['Taxa Order List'].value_counts()  # type: ignore
                taxa_items = [
                    html.P(f"• {taxa}: {count}", className="legend-category")
                    for taxa, count in taxa_counts.items()
                ]
                taxa_section = html.Details([
                    html.Summary("🐒 Taxa Studied", className="legend-summary"),
                    *taxa_items
                ], className="legend-details")

                # --- Species Section (Collapsible) ---
                try:
                    # Import here to avoid circular imports
                    from src.app.components.data.species_expansion import explode_species

                    species_df = country_data.copy()
                    # Prefer exploded species for accurate counts
                    try:
                        exploded = explode_species(species_df)
                    except Exception:
                        exploded = species_df

                    # Use the unified Species column; skip unspecified
                    species_series = exploded.get('Species')
                    if species_series is not None:
                        species_series = species_series.dropna()
                        species_series = species_series[species_series.astype(str).str.strip().ne('Not specified')]
                        species_counts = species_series.value_counts()
                    else:
                        species_counts = []

                    species_items = [
                        html.P(f"• {species}: {count}", className="legend-category")
                        for species, count in species_counts.items()
                    ] if hasattr(species_counts, 'items') else [html.P("No species data available", className="legend-category")]

                    species_section = html.Details([
                        html.Summary("🧬 Species", className="legend-summary"),
                        *species_items
                    ], className="legend-details")
                except Exception:
                    species_section = html.Details([
                        html.Summary("🧬 Species", className="legend-summary"),
                        html.P("No species data available", className="legend-category")
                    ], className="legend-details")

                # --- Processing Steps Section (Collapsible) ---
                processing_steps = []
                for entry in country_data['Preprocessing Methods'].dropna():
                    steps = [s.strip() for s in str(entry).split(',') if s.strip()]
                    processing_steps.extend(steps)
                processing_counts = Counter(processing_steps)
                processing_items = [
                    html.P(f"• {step}: {count}", className="legend-category")
                    for step, count in sorted(processing_counts.items(), key=lambda x: -x[1])
                ]
                processing_section = html.Details([
                    html.Summary("🧪 Processing Steps", className="legend-summary"),
                    *processing_items
                ], className="legend-details")

                # --- ML Algorithms Section (Collapsible) ---
                ml_algorithm_counts = country_data['ML Algorithm Specific'].value_counts()  # type: ignore
                ml_algo_items = [
                    html.P(f"• {algorithm}: {count}", className="legend-category")
                    for algorithm, count in ml_algorithm_counts.items()
                ]
                ml_algo_section = html.Details([
                    html.Summary("⚙️ ML Algorithms", className="legend-summary"),
                    *ml_algo_items
                ], className="legend-details")

                # --- Papers Section (Collapsible) ---
                all_papers = country_data['Title'].tolist()  # type: ignore
                paper_items = []
                for paper in all_papers:
                    url = country_data[country_data['Title'] == paper]['DOI/Link'].values[0] if 'DOI/Link' in country_data.columns else '#'
                    paper_items.append(
                        html.Li(
                            html.A(
                                (paper[:120] + '...') if len(paper) > 120 else paper,
                                href=url,
                                target="_blank",
                                className="legend-paper"
                            )
                        )
                    )
                papers_section = html.Details([
                    html.Summary("📚 Papers", className="legend-summary"),
                    html.Ul(paper_items, className="legend-paper-list")
                ], className="legend-details")

                # --- Download Section ---
                # CSV
                csv_buf = io.StringIO()
                country_data.to_csv(csv_buf, index=False)
                csv_bytes = csv_buf.getvalue().encode('utf-8')
                csv_b64 = base64.b64encode(csv_bytes).decode()
                csv_filename = f"{country_name}_data.csv"
                csv_link = html.A(
                    "⬇️ Download CSV",
                    href=f"data:text/csv;base64,{csv_b64}",
                    download=csv_filename,
                    className="legend-download",
                    target="_blank"
                )

                # --- Main Legend Content ---
                legend_content = [
                    html.H4(f"📍 {country_name}", className="legend-country-title"),
                    html.P(f"📊 Total Studies: {total_studies}", className="legend-stat"),
                    html.P(f"📅 Years: {', '.join(map(str, unique_years))}", className="legend-stat"),
                    html.Hr(),
                    html.H3("🧠 Summary of ML & Data Usage", className="legend-subtitle"),
                    *ml_cat_section,
                    taxa_section,
                    species_section,
                    processing_section,
                    ml_algo_section,
                    papers_section,
                    html.Hr(),
                    csv_link
                ]
                return legend_content
            else:
                return [html.P(f"No data available for {country_name}.", className="legend-no-data")]
        else:
            return [html.P("Invalid country selection.", className="legend-error")]

    except Exception as e:
        return [html.P(f"Error loading country data: {str(e)}", className="legend-error")]
