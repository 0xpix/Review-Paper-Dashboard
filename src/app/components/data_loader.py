import pandas as pd
import geopandas as gpd
import json
from .ml_category_processor import process_ml_categories

# --- Load Excel Data ---
DATA_PATHFILE = "data/processed/Data Extraction Table.xlsx"
data = pd.read_excel(DATA_PATHFILE, sheet_name="Included-papers", header=1)

# --- Load Shapefile ---
SHAPEFILE_PATHFILE = "data/shapefile/ne_110m_admin_0_countries.shp"
gdf = gpd.read_file(SHAPEFILE_PATHFILE)

# Fix any invalid geometries
gdf['geometry'] = gdf.geometry.buffer(0)

# Create a mapping from region specific to country names in shapefile
country_mapping = {
    # Direct mappings
    'China': 'China',
    'Madagascar': 'Madagascar',
    'USA': 'United States of America',
    'Malaysia': 'Malaysia',
    'Cameroon': 'Cameroon',
    'Japan': 'Japan',
    'Indonesia': 'Indonesia',
    'Germany': 'Germany',
    'United Arab Emirates': 'United Arab Emirates',
    'South Africa': 'South Africa',
    'Ghana': 'Ghana',
    'France': 'France',
    'Spain': 'Spain',
    'Italy': 'Italy',
    'United Kingdom': 'United Kingdom',
    'UK': 'United Kingdom',
    'Belarus': 'Belarus',
    'Lithuania': 'Lithuania',
    'Australia': 'Australia',
    'Canada': 'Canada',
    'Mexico': 'Mexico',
    'Brazil': 'Brazil',
    'India': 'India',
    'Thailand': 'Thailand',
    'Vietnam': 'Vietnam',
    'Philippines': 'Philippines',
    'Taiwan': 'Taiwan',
    'South Korea': 'South Korea',
    'Kenya': 'Kenya',
    'Tanzania': 'Tanzania',
    'Nigeria': 'Nigeria',
    'Ethiopia': 'Ethiopia',
    'Morocco': 'Morocco',
    'Egypt': 'Egypt'
}

def extract_countries_from_region_specific(region_specific):
    """Extract individual countries from Region Specific field"""
    if pd.isna(region_specific):
        return []

    # Handle multiple countries separated by semicolons
    countries = [country.strip() for country in str(region_specific).split(';')]

    # Map to shapefile country names
    mapped_countries = []
    for country in countries:
        if country in country_mapping:
            mapped_countries.append(country_mapping[country])
        else:
            # Try to find a partial match in the shapefile
            matches = gdf[gdf['NAME'].str.contains(country, case=False, na=False)]
            if len(matches) > 0:
                mapped_countries.append(matches.iloc[0]['NAME'])
            else:
                # Check SOVEREIGNT column as well
                matches = gdf[gdf['SOVEREIGNT'].str.contains(country, case=False, na=False)]
                if len(matches) > 0:
                    mapped_countries.append(matches.iloc[0]['SOVEREIGNT'])

    return mapped_countries

# Add mapped countries to the data


def add_country_columns(df):
    """Add country information to the dataframe"""
    df = df.copy()
    df['mapped_countries'] = df['Region Specific'].apply(extract_countries_from_region_specific)

    # Create rows for each country (explode the list)
    exploded_data = []
    for idx, row in df.iterrows():
        countries = row['mapped_countries']
        if countries:
            for country in countries:
                new_row = row.copy()
                new_row['Country'] = country
                exploded_data.append(new_row)
        else:
            # If no specific country mapping, use region broad
            new_row = row.copy()
            new_row['Country'] = None
            exploded_data.append(new_row)

    return pd.DataFrame(exploded_data)

# Process the data
# First split ML categories, then add country columns
ml_split_data = process_ml_categories(data, method='split', standardize=True)
data_with_countries = add_country_columns(ml_split_data)

# Fix taxa order duplicates and explode
data_with_countries['Taxa Order List'] = (
    data_with_countries['Taxa Order']
    .str.split(r'[;,]')
    .apply(lambda x: [t.strip().capitalize() for t in x if t.strip()])
)
processed_data = data_with_countries.explode('Taxa Order List').reset_index(drop=True)

# Keep only the essential columns for the shapefile
country_gdf = gdf[['NAME', 'SOVEREIGNT', 'geometry']].copy()

# Create GeoJSON for the map
geojson_data = country_gdf.__geo_interface__

# --- Extract Variables ---
years = sorted(data['Year'].unique())

# Use the processed data to get unique ML categories after splitting
ml_categories = sorted(ml_split_data['ML Algorithm Category'].unique())

columns = data.columns.tolist()
relevent_cols = columns[5:]

# Get taxa options from exploded data
taxa_order = sorted(processed_data['Taxa Order List'].dropna().unique())
taxa_options = [{"label": "All Taxa", "value": "all"}] + [{"label": t, "value": t} for t in taxa_order]
