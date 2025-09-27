from pathlib import Path
from src.app.components.data.data_processing import DataProcessor


def main():
    dp = DataProcessor()
    df = dp.process()
    out = Path('data/clean')
    out.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out / 'review_clean.parquet', index=False)
    if getattr(dp, 'species_report', None) is not None:
        dp.species_report.to_csv(out / 'species_expansion_report.csv', index=False)


if __name__ == '__main__':
    main()
