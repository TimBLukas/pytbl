"""Tests for CSV helpers."""

import csv
import tempfile
import unittest
from pathlib import Path

from pytbl.filetypes.csvx import read_csv, validate_csv, write_csv


class TestCsvHelpers(unittest.TestCase):
    """Cover CSV reading, writing, and validation."""

    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def test_write_and_read_rows_with_conversion(self) -> None:
        path = self.root / "nested" / "people.csv"
        rows = [
            {"name": "Ada, Lovelace", "age": 36},
            {"name": 'Bob "B"', "age": 29},
        ]

        write_csv(path, rows)

        self.assertEqual(
            read_csv(path, required_columns=("name", "age"), converters={"age": int}),
            [{"name": "Ada, Lovelace", "age": 36}, {"name": 'Bob "B"', "age": 29}],
        )

    def test_dialect_and_validation(self) -> None:
        path = self.root / "people.tsv"
        write_csv(
            path,
            [{"name": "Ada", "age": "36"}],
            delimiter="\t",
        )

        self.assertEqual(
            read_csv(path, delimiter="\t", converters={"age": int}),
            [{"name": "Ada", "age": 36}],
        )
        self.assertTrue(validate_csv(path, delimiter="\t", converters={"age": int}))
        self.assertFalse(
            validate_csv(path, delimiter="\t", required_columns=("email",))
        )
        invalid_path = self.root / "invalid.tsv"
        invalid_path.write_text("name\tage\nAda\tthirty-six\n", encoding="utf-8")
        self.assertFalse(
            validate_csv(invalid_path, delimiter="\t", converters={"age": int})
        )

    def test_invalid_rows_and_empty_output(self) -> None:
        path = self.root / "invalid.csv"
        path.write_text("name,age\nAda\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "row 2"):
            read_csv(path)

        with self.assertRaises(ValueError):
            write_csv(self.root / "empty.csv", [])

        malformed_path = self.root / "malformed.csv"
        malformed_path.write_text('name,age\n"unclosed,36\n', encoding="utf-8")
        self.assertFalse(validate_csv(malformed_path, strict=True))

        empty_path = self.root / "header.csv"
        write_csv(empty_path, [], fieldnames=("name", "age"))
        with empty_path.open(newline="", encoding="utf-8") as file:
            self.assertEqual(next(csv.reader(file)), ["name", "age"])
