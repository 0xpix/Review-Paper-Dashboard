# Data filtering, analytics calculations, and species/year/journal/top countries logic
import pandas as pd

def filter_data_by_taxon(processed_data, taxon_name):
    df = processed_data[processed_data["Taxa Order List"] == taxon_name]
    # Deduplicated for analytics (by Title, fallback to DOI/Link if needed)
    if "Title" in df.columns:
        analytics_df = df.drop_duplicates(subset="Title")
    elif "DOI/Link" in df.columns:
        analytics_df = df.drop_duplicates(subset="DOI/Link")
    else:
        analytics_df = df.copy()
    n_studies = len(analytics_df)
    return df, analytics_df, n_studies

def get_top_countries(country_counts):
    if country_counts is not None:
        return country_counts.head(5)
    return None

def get_species_list(analytics_df):
    if not analytics_df.empty and "Species" in analytics_df.columns:
        species = analytics_df["Species"].dropna().unique()
        if len(species) > 0:
            return list(species)
    return None

def get_year_range(analytics_df):
    if not analytics_df.empty and "Year" in analytics_df.columns:
        years = analytics_df["Year"].dropna().astype(int)
        if not years.empty:
            return years.min(), years.max()
    return None, None
