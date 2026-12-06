#!/usr/bin/env python3
"""Compute reproducible full-corpus (pp. 1-15) and split (dev pp. 1-12 vs
held-out pp. 13-15) metrics on tokens.tsv using key_frozen.json and the
strict anti-gaming external Italian lexicon from validate_heldout.py.
"""
import csv
import hashlib
import json
from pathlib import Path
from validate_heldout import (
    EXTERNAL_ITALIAN_CORPUS,
    KEY_PATH,
    build_trigram,
    load_key,
    load_strict_lexicon,
    score_tokens,
    trigram_ll,
)

BASE = Path(__file__).resolve().parent
TOKENS_PATH = BASE / "inputs/1552-first-pass.tsv"


def main():
    lex = load_strict_lexicon()
    key_flat, _ = load_key(KEY_PATH)
    tri, bi, V = build_trigram(EXTERNAL_ITALIAN_CORPUS)

    rows = list(csv.DictReader(TOKENS_PATH.open(encoding="utf-8"), delimiter="\t"))
    by_page = {}
    for r in rows:
        p = int(r["page"])
        by_page.setdefault(p, []).append(r)

    per_page = {}
    dev_toks, ho_toks, all_toks = [], [], []
    for p in sorted(by_page):
        prows = by_page[p]
        toks = [
            (int(r["line"]), r["kind"], r["shape"])
            for r in prows
            if r["kind"] in ("cipher", "nomenclator")
        ]
        nuls = sum(1 for r in prows if r["kind"] == "null")
        uncs = sum(int(r["uncertain"]) for r in prows)
        if not toks:
            per_page[p] = {
                "total_rows": len(prows),
                "non_null_cipher_tokens": 0,
                "nulls": nuls,
                "uncertain": uncs,
                "clear_only": True,
            }
            print(f"p{p:02d}: rows={len(prows):3d} (clear-only endorsement page; 0 cipher tokens)")
            continue
        tcov, lcov, ccov, tv, tt, stream, _ = score_tokens(toks, key_flat, lex)
        ll = trigram_ll(stream, tri, bi, V)
        per_page[p] = {
            "total_rows": len(prows),
            "non_null_cipher_tokens": tt,
            "nulls": nuls,
            "uncertain": uncs,
            "valid_word_tokens": tv,
            "token_word_readability": round(tcov, 4),
            "long_word_token_share": round(lcov, 4),
            "char_word_coverage": round(ccov, 4),
            "trigram_ll": round(ll, 4),
        }
        print(f"p{p:02d}: rows={len(prows):3d} non_null={tt:3d} nulls={nuls:2d} | word_read={tcov*100:5.1f}% >=4ch={lcov*100:5.1f}% char={ccov*100:5.1f}% LL={ll:.4f}")
        all_toks.extend(toks)
        if p <= 12:
            dev_toks.extend(toks)
        else:
            ho_toks.extend(toks)

    summary = {
        "tokens_tsv_sha256": hashlib.sha256(TOKENS_PATH.read_bytes()).hexdigest(),
        "key_frozen_sha256": hashlib.sha256(KEY_PATH.read_bytes()).hexdigest(),
        "total_rows": len(rows),
        "total_non_null_cipher_tokens": len(all_toks),
        "total_nulls": sum(1 for r in rows if r["kind"] == "null"),
        "total_clear_segments": sum(1 for r in rows if r["kind"] == "clear"),
        "total_nomenclator_tokens": sum(1 for r in rows if r["kind"] == "nomenclator"),
        "per_page": per_page,
    }
    for label, subset in [("dev_pp01_12", dev_toks), ("heldout_pp13_15", ho_toks), ("full_pp01_15", all_toks)]:
        tcov, lcov, ccov, tv, tt, stream, _ = score_tokens(subset, key_flat, lex)
        ll = trigram_ll(stream, tri, bi, V)
        summary[label] = {
            "non_null_tokens": tt,
            "valid_word_tokens": tv,
            "token_word_readability": round(tcov, 4),
            "long_word_token_share": round(lcov, 4),
            "char_word_coverage": round(ccov, 4),
            "trigram_ll": round(ll, 4),
        }
        print(f"\n{label}: non_null={tt} valid={tv} ({tcov*100:.1f}%) >=4ch={lcov*100:.1f}% char={ccov*100:.1f}% LL={ll:.4f}")

    (BASE.parent / ".cache/full_corpus_metrics.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
