import sys
import os

# Add the project root directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.getcwd(), '..')))

import pandas as pd
import geopandas as gpd
from src.app.components.ml_category_processor import process_ml_categories
from typing import List, Dict, Any, Optional

class DataProcessor:
    """
    Handles loading, cleaning, mapping, and filter extraction for dashboard data.
    """
    def __init__(self,
                 excel_path: str = "data/processed/Data Extraction Table.xlsx",
                 shapefile_path: str = "data/shapefile/ne_110m_admin_0_countries.shp",
                 sheet_name: str = "Included-papers",
                 header: int = 1):
        self.excel_path = excel_path
        self.shapefile_path = shapefile_path
        self.sheet_name = sheet_name
        self.header = header
        self.data = pd.read_excel(self.excel_path, sheet_name=self.sheet_name, header=self.header)
        self.gdf = gpd.read_file(self.shapefile_path)
        self.gdf['geometry'] = self.gdf.geometry.buffer(0)  # Fix invalid geometries
        self.country_mapping = self._build_country_mapping()

    def _build_country_mapping(self) -> Dict[str, str]:
        """Return mapping from region-specific names to shapefile country names."""
        return {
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

    def extract_countries(self, region_specific: Optional[str]) -> List[str]:
        """Extract and map countries from a region-specific string."""
        if pd.isna(region_specific):
            return []
        countries = [c.strip() for c in str(region_specific).split(';')]
        mapped = []
        for country in countries:
            if country in self.country_mapping:
                mapped.append(self.country_mapping[country])
            else:
                # Try to find a partial match in the shapefile
                matches = self.gdf[self.gdf['NAME'].str.contains(country, case=False, na=False)]
                if len(matches) > 0:
                    mapped.append(matches.iloc[0]['NAME'])
                else:
                    matches = self.gdf[self.gdf['SOVEREIGNT'].str.contains(country, case=False, na=False)]
                    if len(matches) > 0:
                        mapped.append(matches.iloc[0]['SOVEREIGNT'])
        return mapped

    def add_country_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add mapped country info and explode rows for each country."""
        df = df.copy()
        df['mapped_countries'] = df['Region Specific'].apply(self.extract_countries)
        df = df.explode('mapped_countries').reset_index(drop=True)
        df['Country'] = df['mapped_countries']
        return df

    def process(self) -> pd.DataFrame:
        """Run all processing: ML categories, country mapping, taxa order splitting/exploding."""
        df = process_ml_categories(self.data, method='split', standardize=True)
        df = self.add_country_columns(df)
        df['Taxa Order List'] = (
            df['Taxa Order']
            .str.split(r'[;,]')
            .apply(lambda x: [t.strip().capitalize() for t in x if t and isinstance(x, list)])
        )
        df = df.explode('Taxa Order List').reset_index(drop=True)
        return df

    def get_geojson(self) -> Any:
        """Return GeoJSON for the map."""
        return self.gdf[['NAME', 'SOVEREIGNT', 'geometry']].__geo_interface__

    def extract_filter_options(self, processed_data: pd.DataFrame) -> Dict[str, Any]:
        """Extract all filter options for dashboard dropdowns and sliders."""
        data = self.data
        years = sorted(data['Year'].unique())
        ml_categories = sorted(processed_data['ML Algorithm Category'].unique())
        # ML Algorithm Specific
        ml_specific = set()
        for item in data['ML Algorithm Specific'].dropna():
            ml_specific.update([m.strip() for m in str(item).replace(';', ',').split(',') if m.strip()])
        ml_specific_options = [{"label": "All Methods", "value": "all"}] + [{"label": m, "value": m} for m in sorted(ml_specific)]
        # Taxa/species
        taxa_order = sorted(processed_data['Taxa Order List'].dropna().unique())
        species_by_taxa = {}
        for taxa in taxa_order:
            if taxa and taxa != 'all':
                taxa_data = processed_data[processed_data['Taxa Order List'] == taxa]
                species = sorted(taxa_data['Species'].dropna().unique())
                species_by_taxa[taxa] = [{"label": "All Species", "value": "all"}] + [{"label": s, "value": s} for s in species]
        # Regions
        region_broad_options = [{"label": "All Regions", "value": "all"}] + [
            {"label": r, "value": r} for r in sorted(data['Region Broad'].dropna().unique())
        ]
        # Extract and clean region-specific entries
        region_specific_raw = data['Region Specific'].dropna().unique()
        region_specific_split = set()

        for entry in region_specific_raw:
            regions = [r.strip() for r in str(entry).split(';') if r.strip()]
            region_specific_split.update(regions)

        region_specific_options = [{"label": "All Specific Regions", "value": "all"}] + [
            {"label": r, "value": r} for r in sorted(region_specific_split)
        ]

        # Data availability
        data_availability_options = [{"label": "All Availability", "value": "all"}] + [
            {"label": da, "value": da} for da in sorted(data['Data Availability'].dropna().unique())
        ]
        # Year slider
        year_min = int(data['Year'].min())
        year_max = int(data['Year'].max())
        year_marks = {year: str(year) for year in range(year_min, year_max + 1, 2)}
        # Performance metrics
        performance_metrics = ['Accuracy', 'Precision', 'Recall', 'Specificity', 'F1 Score', 'UAR']
        metric_ranges = {}
        for metric in performance_metrics:
            if metric in data.columns:
                metric_data = pd.to_numeric(data[metric], errors='coerce').dropna()
                if len(metric_data) > 0:
                    metric_ranges[metric] = {
                        'min': float(metric_data.min()),
                        'max': float(metric_data.max()),
                        'step': 0.01
                    }
        # Dataset size
        dataset_size_columns = ['Dataset Size Train', 'Dataset Size Validation', 'Dataset Size Testing', 'Total Duration Hours']
        dataset_ranges = {}
        for col in dataset_size_columns:
            if col in data.columns:
                col_data = pd.to_numeric(data[col], errors='coerce').dropna()
                if len(col_data) > 0:
                    dataset_ranges[col] = {
                        'min': float(col_data.min()),
                        'max': float(col_data.max()),
                        'step': 1 if 'Hours' not in col else 0.1
                    }
        # Evaluation methods
        evaluation_methods = sorted(data['Evaluation Method'].dropna().unique())
        evaluation_method_options = [{"label": "All Methods", "value": "all"}] + [
            {"label": em, "value": em} for em in evaluation_methods
        ]
        # Data representation
        data_representation_options = [{"label": "All Representations", "value": "all"}] + [
            {"label": dr, "value": dr} for dr in sorted(data['Data Representation'].dropna().unique())
        ]
        # Preprocessing methods
        preprocessing = set()
        for item in data['Preprocessing Methods'].dropna():
            preprocessing.update([m.strip() for m in str(item).split(',') if m.strip()])
        preprocessing_options = [{"label": "All Preprocessing", "value": "all"}] + [
            {"label": pm, "value": pm} for pm in sorted(preprocessing)
        ]
        # Years/taxa/ML category options
        years_options = [{"label": str(year), "value": year} for year in years] + [{"label": "All Years", "value": "all"}]
        ml_category_options = [{"label": "All Categories", "value": "all"}] + [{"label": str(cat), "value": str(cat)} for cat in ml_categories]
        taxa_options = [{"label": "All Taxa", "value": "all"}] + [{"label": t, "value": t} for t in taxa_order]
        return {
            'years_options': years_options,
            'ml_category_options': ml_category_options,
            'ml_specific_options': ml_specific_options,
            'taxa_options': taxa_options,
            'species_by_taxa': species_by_taxa,
            'region_broad_options': region_broad_options,
            'region_specific_options': region_specific_options,
            'data_availability_options': data_availability_options,
            'metric_ranges': metric_ranges,
            'dataset_ranges': dataset_ranges,
            'evaluation_method_options': evaluation_method_options,
            'data_representation_options': data_representation_options,
            'preprocessing_options': preprocessing_options
        }


data_processor = DataProcessor()
processed_data = data_processor.process()
filter_options = data_processor.extract_filter_options(processed_data)

# Optionally, also export geojson_data if needed elsewhere
geojson_data = data_processor.get_geojson()
