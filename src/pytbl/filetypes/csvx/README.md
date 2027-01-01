# `filetypes.csvx`

`filetypes.csvx` provides standard-library CSV helpers for reading records as
dictionaries, writing mapping rows, and checking headers and cell values.
CSV dialects and formatting options are passed through to Python's
`csv.DictReader` and `csv.DictWriter`.

```python
from pytbl.filetypes.csvx import read_csv, validate_csv, write_csv

rows = read_csv(
    "people.csv",
    required_columns=("name", "age"),
    converters={"age": int},
)
write_csv("out/people.csv", rows, fieldnames=("name", "age"))
assert validate_csv("people.csv", converters={"age": int})
```

## Reading

`read_csv(path, ...)` returns a `list[dict[str, Any]]`. The first record is
the header, and cell values remain strings unless a converter is specified
for their column. Converters receive the original text, so common conversions
can be supplied directly:

```python
rows = read_csv(
    "measurements.csv",
    converters={"count": int, "ratio": float},
)
```

Pass `required_columns` to require specific headers. Missing required
columns, duplicate/empty headers, row-width mismatches, and converter
failures raise `ValueError` with the relevant column or row. An input without
any records returns an empty list.

## Writing

`write_csv(path, rows, ...)` writes an iterable of mappings and creates any
missing parent directories. By default, column order is taken from the first
row's keys. Specify `fieldnames` to control column order or to write only a
header when there are no rows:

```python
write_csv(
    "out/people.tsv",
    [{"name": "Ada", "age": 36}],
    fieldnames=("name", "age"),
    delimiter="\t",
)
```

Extra mapping keys raise `ValueError` by default; use `extrasaction="ignore"`
to skip them. With no rows, `fieldnames` is required.

## Validation and errors

`validate_csv(path, ...)` returns `True` if the file passes the requested
header, row-width, and converter checks, or `False` for those validation
failures and CSV parser errors. It propagates file access, decoding, and
invalid-argument errors rather than treating them as invalid CSV data.

All three functions accept `encoding` (default `"utf-8"`), a registered
`dialect` name or `csv.Dialect`, and CSV formatting keyword arguments such as
`delimiter`, `quotechar`, and `strict`. Use the standard `csv` module's
dialect and formatting parameter documentation for the complete option list.

For JSON conversion, use `json_to_csv` and `csv_to_json` from
[`filetypes.jsonx`](../jsonx/README.md).
