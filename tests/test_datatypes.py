"""Tests for the datatypes package."""

import unittest

from pytbl import datatypes
from pytbl.datatypes import http_return_codes


class TestDatatypesPackage(unittest.TestCase):
    """Cover the package facade and public names."""

    def test_exports(self) -> None:
        self.assertIn("PathLike", datatypes.__all__)
        self.assertIn("JsonValue", datatypes.__all__)
        self.assertEqual(datatypes.__version__, "0.0.1")
        self.assertEqual(datatypes.__author__, "TBL")

    def test_aliases_exist(self) -> None:
        self.assertTrue(hasattr(datatypes, "PathLike"))
        self.assertTrue(hasattr(datatypes, "JsonObject"))
        self.assertTrue(hasattr(datatypes, "Predicate"))



class TestHttpReturnCodes(unittest.TestCase):
    """Cover the HTTP status-code table and lookup."""

    def test_standard_451_is_not_overridden(self) -> None:
        self.assertEqual(
            http_return_codes.HTTP_RETURN_CODES[451], "Unavailable for legal reasons"
        )

    def test_get_return_code(self) -> None:
        status = http_return_codes.HttpStatusCode.get_return_code(404)
        self.assertEqual(status.code, 404)
        self.assertEqual(status.msg, http_return_codes.HTTP_RETURN_CODES[404])
        with self.assertRaises(ValueError):
            http_return_codes.HttpStatusCode.get_return_code(999)
