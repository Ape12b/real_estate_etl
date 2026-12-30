# NYC transaction ETL and drift split

This source has two deliberately distinct paths. The Azure Function `parse_csv` is an authenticated acknowledgement endpoint that reads a blob name supplied by an orchestrator such as Airflow. It does **not** download, validate, or transform a blob. A separate local module in [scripts/real_estate_etl.py](scripts/real_estate_etl.py) performs batch cleaning for 2024 borough Excel files.

## Local, no-cloud data quality demonstration

Only use authorized public or synthetic source data. Prepare files named `2024_*.xlsx` with headers on Excel row 7. The important required fields are sale date, sale price, square footage, construction year, block, lot and apartment number. The pipeline normalizes column names and nulls, excludes nonmarket/invalid dates and prices, keeps rejected rows with reasons, avoids deduplicating unidentified block/lot records, and splits valid records chronologically. The default drift cutoff is October 1, 2024.

```bash
python -m pip install -r requirements-analytics.txt
python -m unittest discover -s tests -q
python -c "from scripts.real_estate_etl import clean_and_split; print(clean_and_split('data/input', 'data/output'))"
```

Artifacts: reference_2024.parquet, drift_holdout_2024_q4.parquet, rejected_rows.parquet, quality_summary.json. Check that raw_rows equals reference_rows + drift_holdout_rows + rejected_rows; the rejection counts include combined reason strings. No performance score is asserted.

The workflows on main target Azure Function deployments. This review branch does not deploy. Before connecting the acknowledgement endpoint to the local transformation, specify blob storage access, idempotency, authentication, retry/dead-letter handling and provenance. Review both legacy main-branch workflows and remove an obsolete deployment only after confirming which function app is still in use.
