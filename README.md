# company-record-match

Not a missing feature. The demo shows how I would work on a core data problem: matching company records and saying why.

## Run
Python 3.10+, no packages.

```
python evaluate.py
python matchco.py sample/left.csv sample/right.csv
python -m unittest
```

## Limits
6 by 5 made-up records, so 100% precision and recall means little. Blocking uses domain or the first 4 letters of the name, so it misses pairs that share neither.

Not affiliated with MixRank.
