"""CSV reading, writing, and validation helpers."""

import csv
from collections.abc import Callable, Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

from datatypes import PathLike


def _normalize_path(path: PathLike) -> Path:
    return Path(path) if isinstance(path, str) else path


def _validate_fieldnames(fieldnames: Sequence[str]) -> None:
    if not fieldnames:
        raise ValueError("CSV fieldnames must not be empty")
    if any(not isinstance(name, str) or not name for name in fieldnames):
        raise ValueError("CSV fieldnames must be non-empty strings")
    if len(set(fieldnames)) != len(fieldnames):
        raise ValueError("CSV fieldnames must be unique")


def read_csv(
    path: PathLike,
    *,
    encoding: str = "utf-8",
    dialect: str | csv.Dialect = "excel",
    required_columns: Sequence[str] = (),
    converters: Mapping[str, Callable[[str], Any]] | None = None,
    **fmtparams: Any,
) -> list[dict[str, Any]]:
    """Read CSV records into dictionaries and optionally validate their values.

    The first record supplies the dictionary keys. Values are strings unless
    a converter is supplied for that column. Converters receive the original
    cell text; their return values are stored in the corresponding dictionary.
    Rows with too many or too few cells are rejected.

    Args:
        path: CSV file path as a string or :class:`pathlib.Path`.
        encoding: Text encoding used to open the file. Defaults to UTF-8.
        dialect: Registered CSV dialect name or a :class:`csv.Dialect`
            instance. Defaults to ``"excel"``.
        required_columns: Column names that must be present in the header.
            An empty sequence imposes no required-column check.
        converters: Optional mapping from column names to functions that
            convert each cell's string value. Converter exceptions are
            reported as :class:`ValueError`.
        **fmtparams: Additional CSV formatting parameters accepted by
            :class:`csv.DictReader`, such as ``delimiter``, ``quotechar``,
            or ``strict``.

    Returns:
        A list of rows, each represented as a dictionary keyed by header.
        Cells without converters remain strings. A file with no records
        returns an empty list.

    Raises:
        FileNotFoundError: If ``path`` does not exist.
        IsADirectoryError: If ``path`` names a directory.
        UnicodeDecodeError: If the file cannot be decoded using ``encoding``.
        ValueError: If headers are empty or duplicated, required columns are
            missing, a converter references an unknown column, a row's cell
            count differs from the header, or a converter rejects a value.
        csv.Error: If the CSV parser encounters an error, for example when
            strict parsing is enabled and the input is malformed.

    Example:
        >>> read_csv("people.csv", required_columns=("name", "age"),
        ...          converters={"age": int})
        [{'name': 'Ada', 'age': 36}]
    """
    target = _normalize_path(path)
    with target.open("r", encoding=encoding, newline="") as file:
        reader = csv.DictReader(file, dialect=dialect, **fmtparams)
        if reader.fieldnames is None:
            return []

        fieldnames = reader.fieldnames
        _validate_fieldnames(fieldnames)

        missing_columns = set(required_columns) - set(fieldnames)
        if missing_columns:
            raise ValueError(
                f"CSV is missing required columns: {', '.join(sorted(missing_columns))}"
            )

        for column in converters or {}:
            if column not in fieldnames:
                raise ValueError(f"Converter references unknown CSV column: {column}")

        rows: list[dict[str, Any]] = []
        for row_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(
                    f"CSV row {row_number} contains more values than the header"
                )

            converted: dict[str, Any] = {}
            for column, value in row.items():
                if value is None:
                    raise ValueError(
                        f"CSV row {row_number} is missing a value for column '{column}'"
                    )
                converter = (converters or {}).get(column)
                if converter is not None:
                    try:
                        value = converter(value)
                    except Exception as error:
                        raise ValueError(
                            f"Invalid value in CSV row {row_number}, column '{column}': {value!r}"
                        ) from error
                converted[column] = value
            rows.append(converted)

        return rows


def write_csv(
    path: PathLike,
    rows: Iterable[Mapping[str, Any]],
    *,
    fieldnames: Sequence[str] | None = None,
    encoding: str = "utf-8",
    dialect: str | csv.Dialect = "excel",
    extrasaction: str = "raise",
    **fmtparams: Any,
) -> None:
    """Write mapping rows to a CSV file, creating parent directories as needed.

    If ``fieldnames`` is omitted, the keys of the first row determine the
    output column order. For an empty iterable, provide ``fieldnames`` to
    write a header-only file. Rows must be mappings with keys matching the
    selected field names.

    Args:
        path: Destination CSV path as a string or :class:`pathlib.Path`.
        rows: Iterable of mappings, one per output record. Values are
            serialized by the standard-library CSV writer.
        fieldnames: Optional ordered column names. When omitted, inferred
            from the first row. Names must be unique, non-empty strings.
        encoding: Text encoding used to create the file. Defaults to UTF-8.
        dialect: Registered CSV dialect name or a :class:`csv.Dialect`
            instance. Defaults to ``"excel"``.
        extrasaction: How to handle row keys not present in ``fieldnames``:
            ``"raise"`` raises :class:`ValueError` (the default), while
            ``"ignore"`` omits extra keys.
        **fmtparams: Additional CSV formatting parameters accepted by
            :class:`csv.DictWriter`, such as ``delimiter``, ``quotechar``,
            or ``lineterminator``.

    Returns:
        ``None``.

    Raises:
        ValueError: If no field names can be inferred, field names are
            invalid, ``extrasaction`` is unsupported, or a row contains
            extra keys while ``extrasaction="raise"``.
        OSError: If the destination cannot be created or written.
        UnicodeEncodeError: If a value cannot be encoded using ``encoding``.
        csv.Error: If the selected dialect or formatting parameters are
            invalid.

    Example:
        >>> write_csv("people.tsv", [{"name": "Ada", "age": 36}],
        ...           delimiter="\\\\t")
    """
    target = _normalize_path(path)
    iterator = iter(rows)
    first_row = next(iterator, None)

    if fieldnames is None:
        if first_row is None:
            raise ValueError("fieldnames are required when writing no CSV rows")
        fieldnames = list(first_row.keys())
    _validate_fieldnames(fieldnames)

    if extrasaction not in {"raise", "ignore"}:
        raise ValueError("extrasaction must be 'raise' or 'ignore'")

    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding=encoding, newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            dialect=dialect,
            extrasaction=extrasaction,
            **fmtparams,
        )
        writer.writeheader()
        if first_row is not None:
            writer.writerow(first_row)
        writer.writerows(iterator)


def validate_csv(
    path: PathLike,
    *,
    required_columns: Sequence[str] = (),
    converters: Mapping[str, Callable[[str], Any]] | None = None,
    encoding: str = "utf-8",
    dialect: str | csv.Dialect = "excel",
    **fmtparams: Any,
) -> bool:
    """Check whether a CSV can be read with the requested schema and converters.

    This performs the same header, row-width, and conversion checks as
    :func:`read_csv`, but does not return the parsed rows. File access,
    decoding, and invalid-argument errors are not treated as validation
    failures and are allowed to propagate.

    Args:
        path: CSV file path as a string or :class:`pathlib.Path`.
        required_columns: Column names that must be present in the header.
        converters: Optional mapping from column names to cell conversion
            functions. A value is valid when its converter completes without
            raising an exception.
        encoding: Text encoding used to open the file. Defaults to UTF-8.
        dialect: Registered CSV dialect name or a :class:`csv.Dialect`
            instance. Defaults to ``"excel"``.
        **fmtparams: Additional CSV formatting parameters accepted by
            :class:`csv.DictReader`, such as ``delimiter`` or ``strict``.

    Returns:
        ``True`` if the CSV passes the requested checks; otherwise ``False``
        for schema, row-width, conversion, or CSV parser errors.

    Raises:
        FileNotFoundError: If ``path`` does not exist.
        IsADirectoryError: If ``path`` names a directory.
        UnicodeDecodeError: If the file cannot be decoded using ``encoding``.
        TypeError: If an argument or CSV formatting parameter has an
            unsupported type.

    Example:
        >>> validate_csv("people.csv", required_columns=("name", "age"),
        ...              converters={"age": int})
        True
    """
    try:
        read_csv(
            path,
            encoding=encoding,
            dialect=dialect,
            required_columns=required_columns,
            converters=converters,
            **fmtparams,
        )
    except (ValueError, csv.Error):
        return False
    return True
