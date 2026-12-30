"""Precision and recall against hand labelled pairs."""
from matchco import match, read

found = {(l, v[1]) for l, v in match(read("sample/left.csv"), read("sample/right.csv")).items()}
truth = {(r["left"], r["right"]) for r in read("sample/truth.csv")}
right = found & truth
print(f"found {len(found)}, correct {len(right)}, expected {len(truth)}")
print(f"precision {len(right) / len(found):.0%}, recall {len(right) / len(truth):.0%}")
for pair in sorted(found - truth):
    print("wrong match:", pair)
for pair in sorted(truth - found):
    print("missed:", pair)
