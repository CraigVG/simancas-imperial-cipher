"""Replay the published sure-word tally using Python 3."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRADES = {"sure", "probable", "restored", "unresolved"}


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def report(label, rows, column="class"):
    grades = [row[column] for row in rows]
    if set(grades) - GRADES:
        raise ValueError(f"Unknown grade in {label}")
    total = len(grades)
    sure = grades.count("sure")
    share = f"{sure / total:.2%}" if total else "all clear"
    print(f"{label}: {sure}/{total} ({share})")


eraso = read("eraso1552.tsv")
posted = eraso + read("eraso_punctuation.tsv")
report("Eraso baseline including comma", posted, "baseline_class")
report("Eraso baseline, cipher words", eraso, "baseline_class")
report("Eraso reviewed including comma", posted)
report("Eraso reviewed, cipher words", eraso)
report("Figueroa", read("figueroa1548.tsv"))
