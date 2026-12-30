import unittest
import pandas as pd
from scripts.real_estate_etl import normalize_column_name, validate_source_schema, clean_and_split, REQUIRED_COLUMNS


class InputContractTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(normalize_column_name("Sale\nDate"), "sale_date")

    def test_schema_normalizes_all_required_columns(self):
        raw = [column.upper().replace("_", " ") for column in REQUIRED_COLUMNS]
        result = validate_source_schema(pd.DataFrame(columns=raw), "fictional.xlsx")
        self.assertEqual(set(result.columns), REQUIRED_COLUMNS)

    def test_missing_and_duplicate_schema(self):
        with self.assertRaisesRegex(ValueError, "missing required columns"):
            validate_source_schema(pd.DataFrame(columns=["SALE DATE"]), "fictional.xlsx")
        with self.assertRaisesRegex(ValueError, "duplicate columns"):
            validate_source_schema(pd.DataFrame(columns=["SALE DATE", "sale_date"]), "fictional.xlsx")

    def test_bad_cutoff_does_not_write(self):
        with self.assertRaises(ValueError):
            clean_and_split("ignored", "ignored", drift_start="NaT")
        with self.assertRaises(ValueError):
            clean_and_split("ignored", "ignored", minimum_sale_price=float("nan"))

    def test_temporal_split_and_unknown_property_ids(self):
        from unittest.mock import patch
        from pathlib import Path
        records = pd.DataFrame({
            "sale_date": ["2024-07-01", "2024-07-01", "2024-07-01", "2024-11-01", "bad"],
            "sale_price": [100000, 100000, 100000, 120000, 100000],
            "year_built": [1990]*5, "gross_square_feet": [1000]*5,
            "land_square_feet": [1000]*5, "block": [12, None, None, 12, 12],
            "lot": [3, None, None, 3, 3], "apartment_number": [""]*5,
        })
        captured = {}
        def capture(frame, path, **kwargs):
            captured[path.name] = frame.copy()
        with patch("pathlib.Path.glob", return_value=[Path("2024_example.xlsx")]), \
             patch("pathlib.Path.mkdir"), patch("pandas.read_excel", return_value=records), \
             patch("pandas.DataFrame.to_parquet", capture), patch("pathlib.Path.write_text"):
            summary = clean_and_split("ignored", "ignored")
        self.assertEqual(summary["raw_rows"], 5)
        self.assertEqual(summary["reference_rows"], 3)
        self.assertEqual(summary["drift_holdout_rows"], 1)
        self.assertEqual(summary["rejected_rows"], 1)
        self.assertEqual(len(captured["reference_2024.parquet"]), 3)
