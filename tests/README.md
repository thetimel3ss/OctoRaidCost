# Development tests

This directory is for development. The game addon and web analyzer do not require Python, Node.js or these test files. GitHub Pages and the addon release ZIP exclude this directory.

## Offline regression suite

Requirements:

- Python 3.10 or newer (standard library only; no pip dependencies).
- Node.js 22 or newer (no npm dependencies).
- Optional: the Lua 5.4 shared library for the in-game scanner/UI simulation. Debian/Ubuntu package: `liblua5.4-0`.

From the repository root:

```sh
python3 tests/run.py
```

The runner also accepts an absolute path from any working directory. The repository can have any folder name; a WoW installation is not required. On Windows, use `py -3 tests/run.py`.

To require the scanner simulation rather than allow it to be reported as skipped:

```sh
python3 tests/run.py --require-lua
```

The suite covers Lua catalog parsing, compressed Chronicle event decoding, evidence grouping, prices and recipes, active estimates, multiple-server routing/cache isolation, web reports and simulated addon scans/exports. It does not query Chronicle, read game files, open a browser or start the reference server. Fixtures are committed under `regression/fixtures/`; generated outputs and Python caches are ignored.

CI installs Python, Node.js and Lua, then runs with `--require-lua` on pushes and pull requests.

## Preserved Python reference

`reference_analyzer/` preserves the old local implementation for parity and regression checks. Its rules reflect the older analyzer and are not the authority for newer web behavior. Tests compare only the behavior intentionally shared with that baseline; newer rules have separate JavaScript tests.

`lua_catalog.py`, `chronicle.py` and `price_files.py` provide reference parsers. `server.py` and `start.py` are retained for historical launcher tests. They are not needed to preview the current analyzer and are not started by the runner. If manually using the historical server, `ORC_CUSTOM_DATA` explicitly selects the game export directory; it no longer assumes an `Interface/AddOns` layout.

## Preview the current web analyzer

From the repository root:

```sh
python3 -m http.server 8769 --bind 127.0.0.1
```

Open `http://127.0.0.1:8769/analyzer/`. This serves the same static files deployed to GitHub Pages.

## Optional live Firefox checks

`regression/browser_smoke.py` is a separate integration test. It requires internet access to the fixed reference Chronicle raid, Firefox, geckodriver and an explicitly selected ORC price TXT. It is not part of the offline runner or CI. Browser results can change if the external service or reference raid changes.

```sh
ORC_TEST_PRICE_FILE=/absolute/path/to/OctoRaidCost_realm.txt python3 tests/regression/browser_smoke.py
```

The TXT must contain usable prices for the reference raid. Nothing is uploaded from that file. Set `FIREFOX_BINARY` and `GECKODRIVER` if the programs are not on PATH. Outputs go to ignored `tests/artifacts/`, or `ORC_TEST_ARTIFACTS` when set.

Optional flags: `ORC_EXPECT_SMART_INGREDIENTS=1` checks Smart ingredient-phase metadata; `ORC_EXPECT_OLD_PRICES=1` checks the stale warning and additionally requires `ORC_FRESH_PRICE_FILE` for the fresh-import check. `ORC_TEST_URL` can select a separately hosted repository root; omit it to start the local server.

`test_identified_effects.cjs` can optionally check a local real Capy payload when both `ORC_CAPY_INSTANCE_FILE` and `ORC_CAPY_CONSUME_FILE` are explicitly supplied. Its normal run uses synthetic fixtures only.
