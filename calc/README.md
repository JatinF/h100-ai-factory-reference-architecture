# Sizing model

`size_factory.py` is the only place where acceptance thresholds and facility totals are calculated. `sizing_report.md` and `sizing_report.json` are generated from it and committed so the documents stay readable without running Python.

```bash
python size_factory.py
python -m unittest test_sizing.py
```

Change an `ASSUMPTION_*` constant, regenerate, and commit the script plus both report files. The test `test_committed_worksheet_matches_the_model` fails if the JSON does not match the code.

The model emits `SPEC`, `ASSUMPTION`, `DERIVED`, and `GATE` values. It has no path that inserts a measured result.
