#!/usr/bin/env python3
"""Decode the first-pass Italian ledger and count uncertain and unknown signs."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent


def load_key(path: Path) -> tuple[dict[str, str], dict[str, str]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    flat: dict[str, str] = {}
    classes: dict[str, str] = {}
    for cls in ("letters", "doubles", "syllables", "nomenclator"):
        for k, v in data.get(cls, {}).items():
            flat[k] = v
            classes[k] = cls
    return flat, classes


def decode_token(kind: str, shape: str, key: dict[str, str]) -> tuple[str, bool]:
    if kind == "clear":
        return f" «{shape}» ", False
    if kind == "null" or shape.endswith("_NUL") or shape == "NUL":
        return "", False
    if shape in key:
        val = key[shape]
        if shape.startswith("{") and shape.endswith("}"):
            return f" {val} ", False
        return val, False
    return f"⟦{shape}⟧", True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tokens", default=str(BASE / "inputs/1552-first-pass.tsv"))
    ap.add_argument("--key", default=str(BASE.parent / "key/key_frozen.json"))
    ap.add_argument("--pages", default="", help="Optional comma-separated page numbers to show")
    args = ap.parse_args()

    tok_path = Path(args.tokens)
    key_path = Path(args.key)
    key, _ = load_key(key_path)
    want_pages = {int(x) for x in args.pages.split(",") if x.strip()} if args.pages else None

    with tok_path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))

    by_page_line: dict[tuple[int, int], list[dict]] = {}
    for r in rows:
        p, ln = int(r["page"]), int(r["line"])
        if want_pages and p not in want_pages:
            continue
        by_page_line.setdefault((p, ln), []).append(r)

    total = 0
    unk_cnt = 0
    unc_cnt = 0
    nul_cnt = 0
    unk_shapes = Counter()

    cur_p = None
    for (p, ln), toks in sorted(by_page_line.items()):
        if p != cur_p:
            print(f"\n=== PAGE {p:02d} ===")
            cur_p = p
        parts = []
        raw_shapes = []
        for r in toks:
            total += 1
            if int(r["uncertain"]):
                unc_cnt += 1
            kind = r["kind"]
            sh = r["shape"]
            raw_shapes.append(sh + ("?" if int(r["uncertain"]) else ""))
            val, is_unk = decode_token(kind, sh, key)
            if kind == "null" or sh.endswith("_NUL") or sh == "NUL":
                nul_cnt += 1
            if is_unk:
                unk_cnt += 1
                unk_shapes[sh] += 1
            parts.append(val)
        lit = "".join(parts)
        print(f"p{p:02d} L{ln:02d} ({len(toks):2d}): {lit}")
    print(f"\n--- SUMMARY ---")
    print(f"Key: {key_path.name} (sha256={hashlib.sha256(key_path.read_bytes()).hexdigest()[:16]})")
    print(f"Tokens: {total} | Nulls: {nul_cnt} | Uncertain: {unc_cnt} | Unknown: {unk_cnt}")
    if unk_shapes:
        print("Unknown shapes:", dict(unk_shapes.most_common(30)))


if __name__ == "__main__":
    main()
