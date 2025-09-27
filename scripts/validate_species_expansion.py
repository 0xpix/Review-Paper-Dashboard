import os
import json
import pandas as pd
from pathlib import Path

from src.app.components.data.data_processing import DataProcessor


def main():
    dp = DataProcessor()
    df = dp.process()
    report = dp.species_report if getattr(dp, 'species_report', None) is not None else pd.DataFrame()

    # Basic assertions
    unresolved = []
    if 'Species' in df.columns:
        unresolved_mask = df['Species'].fillna("").str.strip().str.lower() == 'multiple'
        unresolved = df.loc[unresolved_mask]

    # Summary
    expanded_count = int(report['had_multiple'].sum()) if not report.empty else 0
    resolved_count = int(report['resolved'].sum()) if not report.empty else 0
    unresolved_count = int((report['had_multiple'] & ~report['resolved']).sum()) if not report.empty else 0

    top_species = []
    if 'Species List' in df.columns:
        exp = df.explode('Species List')
        s = exp['Species List'].dropna()
        top_species = (
            s.value_counts().head(10).reset_index().rename(columns={'index': 'species', 'Species List': 'count'}).to_dict(orient='records')
        )

    qa = {
        'expanded_rows_with_multiple': expanded_count,
        'resolved_rows': resolved_count,
        'unresolved_rows': unresolved_count,
        'top_species_after_expansion': top_species,
    }

    print(json.dumps(qa, indent=2))

    # Optionally cache cleaned artifact
    out_dir = Path('data/clean')
    out_dir.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out_dir / 'review_clean.parquet', index=False)
    if not report.empty:
        report.to_csv(out_dir / 'species_expansion_report.csv', index=False)


if __name__ == '__main__':
    main()
