# Data filtering, analytics calculations, and species/year/journal/top countries logic
import pandas as pd
from src.app.components.data.species_expansion import explode_species

def filter_data_by_taxon(processed_data, taxon_name, counting_mode: str = "paper"):
    df = processed_data[processed_data["Taxa Order List"] == taxon_name]
    # Determine base unique studies for reference
    if "Title" in df.columns:
        unique_studies_df = df.drop_duplicates(subset="Title")
    elif "DOI/Link" in df.columns:
        unique_studies_df = df.drop_duplicates(subset="DOI/Link")
    else:
        unique_studies_df = df.copy()
    n_studies = len(unique_studies_df)

    if counting_mode == "species":
        # Per-species mode: explode by Species List so each species contributes
        try:
            analytics_df = explode_species(df)
        except Exception:
            analytics_df = df.copy()
    else:
        # Per-paper mode: one row per study
        analytics_df = unique_studies_df
    return df, analytics_df, n_studies

def get_top_countries(country_counts):
    if country_counts is not None:
        return country_counts.head(5)
    return None

def get_species_list(analytics_df):
    # Prefer exploded Species column; fallback to Species List
    if analytics_df is None or analytics_df.empty:
        return None
    col = None
    if "Species" in analytics_df.columns:
        col = "Species"
    elif "Species List" in analytics_df.columns:
        col = "Species List"
    if not col:
        return None
    species = pd.Series(analytics_df[col]).dropna().unique()
    return list(species) if len(species) > 0 else None

def get_year_range(analytics_df):
    if not analytics_df.empty and "Year" in analytics_df.columns:
        years = analytics_df["Year"].dropna().astype(int)
        if not years.empty:
            return years.min(), years.max()
    return None, None
