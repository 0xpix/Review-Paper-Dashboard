import pandas as pd
import geopandas as gpd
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

# --- Extract Additional Filter Options ---

# ML Algorithm Specific options
def extract_ml_specific_options(data):
    """Extract unique ML algorithm specific methods"""
    ml_specific = []
    for item in data['ML Algorithm Specific'].dropna():
        # Split by semicolon and comma, clean up
        methods = [m.strip() for m in str(item).replace(';', ',').split(',')]
        ml_specific.extend([m for m in methods if m])
    return sorted(list(set(ml_specific)))

ml_specific_methods = extract_ml_specific_options(data)
ml_specific_options = [{"label": "All Methods", "value": "all"}] + [{"label": m, "value": m} for m in ml_specific_methods]

# Species options (hierarchical with taxa)
species_by_taxa = {}
for taxa in taxa_order:
    if taxa and taxa != 'all':
        taxa_data = processed_data[processed_data['Taxa Order List'] == taxa]
        species = sorted(taxa_data['Species'].dropna().unique())
        species_by_taxa[taxa] = [{"label": "All Species", "value": "all"}] + [{"label": s, "value": s} for s in species]

# Region options
region_broad_options = [{"label": "All Regions", "value": "all"}] + [
    {"label": r, "value": r} for r in sorted(data['Region Broad'].dropna().unique())
]

region_specific_options = [{"label": "All Specific Regions", "value": "all"}] + [
    {"label": r, "value": r} for r in sorted(data['Region Specific'].dropna().unique())
]

# Data availability options
data_availability_options = [{"label": "All Availability", "value": "all"}] + [
    {"label": da, "value": da} for da in sorted(data['Data Availability'].dropna().unique())
]

# Year range for slider
year_min = int(data['Year'].min())
year_max = int(data['Year'].max())
year_marks = {year: str(year) for year in range(year_min, year_max + 1, 2)}

# Performance metrics ranges (for quality thresholds)
performance_metrics = ['Accuracy', 'Precision', 'Recall', 'Specificity', 'F1 Score', 'UAR']
metric_ranges = {}
for metric in performance_metrics:
    if metric in data.columns:
        metric_series = data[metric]
        metric_data = pd.to_numeric(metric_series, errors='coerce').dropna()
        if len(metric_data) > 0:
            metric_ranges[metric] = {
                'min': float(metric_data.min()),
                'max': float(metric_data.max()),
                'step': 0.01
            }

# Dataset size ranges
dataset_size_columns = ['Dataset Size Train', 'Dataset Size Validation', 'Dataset Size Testing', 'Total Duration Hours']
dataset_ranges = {}
for col in dataset_size_columns:
    if col in data.columns:
        col_series = data[col]
        col_data = pd.to_numeric(col_series, errors='coerce').dropna()
        if len(col_data) > 0:
            dataset_ranges[col] = {
                'min': float(col_data.min()),
                'max': float(col_data.max()),
                'step': 1 if 'Hours' not in col else 0.1
            }

# Evaluation method options
evaluation_methods = sorted(data['Evaluation Method'].dropna().unique())
evaluation_method_options = [{"label": "All Methods", "value": "all"}] + [
    {"label": em, "value": em} for em in evaluation_methods
]

# Data representation options
data_representation_options = [{"label": "All Representations", "value": "all"}] + [
    {"label": dr, "value": dr} for dr in sorted(data['Data Representation'].dropna().unique())
]

# Preprocessing methods options
def extract_preprocessing_options(data):
    """Extract unique preprocessing methods"""
    preprocessing = []
    for item in data['Preprocessing Methods'].dropna():
        # Split by comma and clean up
        methods = [m.strip() for m in str(item).split(',')]
        preprocessing.extend([m for m in methods if m])
    return sorted(list(set(preprocessing)))

preprocessing_methods = extract_preprocessing_options(data)
preprocessing_options = [{"label": "All Preprocessing", "value": "all"}] + [
    {"label": pm, "value": pm} for pm in preprocessing_methods
]
