# Contributing

Use Python 3.9 or later and run commands from the repository root. Use fictional IPv4 addresses and device names in examples and tests.

## Run the tests

```sh
python3 -m unittest discover -s tests -v
```

## Measure coverage locally

Use Python 3.14 to match the coverage job in GitHub Actions.

```sh
python3.14 -m venv .venv
. .venv/bin/activate
python -m pip install 'coverage==7.15.4'
python -m coverage erase
python -m coverage run -m unittest discover -s tests -v
python -m coverage combine
python -m coverage report -m
python -m coverage json -o coverage.json
python -c 'import json, sys; sys.exit(0 if json.load(open("coverage.json"))["totals"]["percent_covered"] >= 95 else 1)'
```

Coverage includes lines and branches exercised by CLI subprocesses. The last command checks the unrounded percentage against the same minimum as CI.

## Open a pull request

Target `main`. Both GitHub Actions test jobs must pass. Python 3.9 checks the minimum supported version, and Python 3.14 also requires at least 95% combined line and branch coverage. The tests exercise clean scopes, flagged assignments, and invalid input.

Add an entry under [Unreleased](CHANGELOG.md#unreleased) for user-facing changes. When preparing a release, move those entries to a linked version heading below Unreleased, then tag the merged commit with that version. Use the matching changelog section as the release notes.
