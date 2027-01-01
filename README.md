# pytbl

`pytbl` is a collection of reusable Python helpers for file formats,
text processing, mathematics, HTTP clients, reporting, logging, Tkinter UI
components, and type aliases.

The library favors small, composable functions and standard-library types. It is supposed to save time when implementing fast scripting solutions and help to avoid repetitive tasks.

## Documentation map

- [README](README.md): overview, package map, installation, and project-level guidance.
- [USAGE.md](USAGE.md): practical examples and how-to recipes for the supported modules.
- Each package also has its own README for module-specific details.

Install it from a checkout with:

```bash
python -m pip install -e .
```

## Quick start

```python
from pathlib import Path

from pytbl.filetypes.jsonx import read_json, write_json
from pytbl.textx import slugify

path = Path("data.json")
write_json(path, {"title": "A useful example", "items": [1, 2, 3]})
data = read_json(path)
print(slugify(data["title"]))  # a-useful-example
```

## Package map

| Package | Purpose |
| --- | --- |
| `pytbl.datatypes` | Reusable type aliases such as `PathLike`, `JsonValue`, and `Headers`. |
| `pytbl.cli` | CLI scaffolding for argument parsing, colored output, progress bars, config resolution, and prompts. |
| `pytbl.testing` | `unittest` helpers: `BaseTestCase` and decorators such as `retry` and `time_limit`. |
| `demo/` | A working mini application that combines the library's modules (repository only, not installed). |
| `pytbl.filetypes.jsonx` | JSON reading, writing, validation, formatting, and conversion. |
| `pytbl.filetypes.yamlx` | YAML reading, writing, merging, templating, and conversion. |
| `pytbl.filetypes.xmlx` | XML parsing, creation, querying, editing, and validation. |
| `pytbl.filetypes.htmlx` | HTML parsing, extraction, generation, and updates. |
| `pytbl.filetypes.inix` | INI parsing, editing, flattening, and conversion. |
| `pytbl.filetypes.csvx` | CSV reading, writing, dialect handling, and row validation. |
| `pytbl.filetypes.envx` | Environment variables, `.env` files, typed access, validation, and redaction. |
| `pytbl.maths` | Number theory, statistics, algebra, geometry, simulation, and matrix I/O. |
| `pytbl.textx` | Case conversion, slugs, wrapping, and lightweight tokenizers. |
| `pytbl.http` | A configurable `requests` client with retries and typed responses. |
| `pytbl.reporting` | Format-neutral documents rendered to Markdown, HTML, or Mermaid. |
| `pytbl.logging` | Cached logger configuration, rotation, and call tracing. |
| `pytbl.ui` | Tkinter/ttk buttons, widgets, containers, and styles. |

Each package has a README with its public purpose and examples. The
[USAGE guide](USAGE.md) covers installation guidance, dependency notes, and
cross-package examples, while this README focuses on the project overview and
package map.

## Optional dependencies

The core library needs only the standard library (Python 3.12+). Optional
features are available as extras:

```bash
python -m pip install -e ".[yaml]"       # pyyaml: YAML and YAML conversions
python -m pip install -e ".[html]"       # beautifulsoup4: HTML parsing and updates
python -m pip install -e ".[xml]"        # lxml: advanced XPath and XSD validation
python -m pip install -e ".[http]"       # requests: HTTP client
python -m pip install -e ".[templates]"  # jinja2 + pyyaml: YAML templates
python -m pip install -e ".[all]"        # everything above
```
 Tkinter is provided by most
Python distributions as an operating-system package rather than a PyPI
dependency.

## Development

Install the development extras and run the tests from the repository root:

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

The library lives in `src/pytbl/`; the tests in `tests/` and `demo/tests/`
run against the installed package.

The project is licensed under GPL-3.0-or-later. See `LICENSE`.
