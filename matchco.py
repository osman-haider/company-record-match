"""Match company records from two sources, with a reason for every match.

Usage: python matchco.py left.csv right.csv       columns: id,name,domain,country
SQLite picks the candidate pairs (blocking), Python scores them.
"""
import csv
import re
import sqlite3
import sys
from difflib import SequenceMatcher

SUFFIXES = {"inc", "llc", "ltd", "limited", "gmbh", "corp", "co", "company", "pvt", "sa", "bv", "the"}
SHARED_DOMAINS = {"facebook.com", "linkedin.com", "wixsite.com", "github.io", "gmail.com"}
MATCH = 0.75


def clean_name(name):
    return " ".join(w for w in re.findall(r"[a-z0-9]+", name.lower()) if w not in SUFFIXES)


def clean_domain(url):
    host = re.sub(r"^[a-z]+://", "", url.strip().lower()).split("/")[0].removeprefix("www.")
    return "" if host in SHARED_DOMAINS else host


def score(a, b):
    """Return (score 0..1, reasons)."""
    similarity = SequenceMatcher(None, a["name"], b["name"]).ratio()
    total, reasons = 0.7 * similarity, [f"name {similarity:.0%} similar"]
    if a["domain"] and b["domain"]:
        if a["domain"] == b["domain"]:
            total += 0.5
            reasons.append("same domain")
        else:
            total -= 0.15
            reasons.append("different domain")
    if a["country"] and b["country"]:
        same = a["country"] == b["country"]
        total += 0.1 if same else -0.3
        reasons.append("same country" if same else "different country")
    return max(0.0, min(1.0, total)), reasons


def load(db, table, rows):
    db.execute(f"create table {table} (id text, name text, domain text, country text, key text)")
    for r in rows:
        name = clean_name(r["name"])
        db.execute(f"insert into {table} values (?,?,?,?,?)",
                   (r["id"], name, clean_domain(r.get("domain") or ""),
                    (r.get("country") or "").strip().upper(), name[:4]))
    db.execute(f"create index {table}_key on {table}(key)")
    db.execute(f"create index {table}_domain on {table}(domain)")


def match(left, right):
    """Best right record for each left record, if it clears the threshold."""
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    load(db, "l", left)
    load(db, "r", right)
    pairs = db.execute(
        "select l.id lid, r.id rid from l join r on l.domain = r.domain and l.domain <> '' "
        "union select l.id, r.id from l join r on l.key = r.key and l.key <> ''").fetchall()
    records = {t: {row["id"]: row for row in db.execute(f"select * from {t}")} for t in ("l", "r")}
    best = {}
    for pair in pairs:
        value, reasons = score(records["l"][pair["lid"]], records["r"][pair["rid"]])
        if value >= MATCH and value > best.get(pair["lid"], (0,))[0]:
            best[pair["lid"]] = (value, pair["rid"], reasons)
    return best


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    for left_id, (value, right_id, reasons) in sorted(match(read(sys.argv[1]), read(sys.argv[2])).items()):
        print(f"{left_id} -> {right_id}  {value:.2f}  ({', '.join(reasons)})")
