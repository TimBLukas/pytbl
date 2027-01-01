# `pytbl.testing`

Test support for code that uses `unittest`. `BaseTestCase` provides
temporary files, environment patching, output capture, and useful assertions.

```python
from pytbl.testing.base import BaseTestCase


class TestConfig(BaseTestCase):
    def test_file(self):
        path = self.create_temp_file("ok", suffix=".txt")
        self.assertFileContent(path, "ok")
```

Decorators such as `retry`, `time_limit`, `skip_unless`, and
`require_module` are available from `pytbl.testing`.

The repository's own test suite lives in `tests/` and runs with
`python -m pytest` from the repository root.
