# Lab Access Window Cache

A lab scheduler can simulate access requests against a daily UTC schedule. At 17:59 access is allowed until 18:00. At 18:00 the request refreshes to denied until the 09:00 window on the following day.

[Run and verify the demo](#run-and-verify-the-demo)

## Run and verify the demo

Verified on Linux with CPython 3.12.3, pip 24.0, and setuptools 80.9.0. The build interpreter needs setuptools 68 or newer.

Start in the checkout root in Bash. Install a wheel into a temporary environment and run the demo from outside the checkout.

```bash
PROJECT="$(pwd)"
RUN_DIR="$(mktemp -d)"
python3.12 -m pip wheel --no-build-isolation --no-deps --wheel-dir "$RUN_DIR" .
python3.12 -m venv "$RUN_DIR/venv"
. "$RUN_DIR/venv/bin/activate"
python -m pip install --no-index --no-deps "$RUN_DIR"/*.whl
cd "$RUN_DIR"
```

```bash
lab-access-window-cache "$PROJECT/examples/input.json" > actual.json
diff -u "$PROJECT/examples/expected.json" actual.json
```

## Engineering decision

A cached rule expires at the next schedule transition. Non-overlapping windows are half-open, and membership is recomputed at the exact expiration instant. Adjacent windows are rejected so every boundary is a real state change.

See the [implementation](src/lab_access_window_cache.py) and the [regression tests](tests/test_cli.py).

## Run the tests

Run the full suite from the same temporary directory with its environment active.

```bash
python -m unittest discover -s "$PROJECT/tests" -v
```
