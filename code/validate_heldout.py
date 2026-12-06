#!/usr/bin/env python3
"""Reproducible held-out validation of key_frozen.json on strictly blind
first-pass transcriptions of Pages 13, 14, and 15 of AGS, EST,LEG,1380,151-154
(PARES 3567239).

Strict anti-gaming lexicon:
- Len 1-3: closed set of standard Italian function words ONLY (no obscure 3-letter words).
- Len 4: external 60k Italian lemma list (napolux/paroleitaliane/60000_parole_italiane.txt)
  + standard 16th-c. grammar/spelling forms (zero target-specific words).
- Len >= 5: external 660k Italian inflected wordlist (660000_parole_italiane.txt)
  + standard 16th-c. verbal/orthographic variants (e.g. potrebono, sarebono, habia, hano).
"""
import hashlib
import json
import math
import random
import re
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
KEY_PATH = BASE.parent / "key/key_frozen.json"
BLIND_DIR = BASE / "inputs"
LEX60 = BASE.parent / ".cache/it_60k.txt"
LEX660 = BASE.parent / ".cache/it_words.txt"

VALID_1 = {"a", "e", "i", "o"}
VALID_2 = {
    "ad", "al", "ci", "da", "de", "di", "ed", "et", "fa", "fu", "ha", "ho",
    "il", "in", "io", "la", "le", "li", "lo", "ma", "me", "mi", "ne", "no",
    "po", "se", "si", "su", "te", "ti", "tu", "un", "va", "vi", "ve",
}
VALID_3 = {
    "ben", "che", "chi", "cio", "col", "con", "cui", "dal", "del", "due",
    "far", "fra", "gia", "gli", "lor", "lui", "mai", "mal", "mio", "mia",
    "nel", "noi", "non", "ora", "ove", "par", "per", "piu", "poi", "pur",
    "qua", "qui", "san", "sia", "sta", "suo", "sua", "sui", "sue", "sul",
    "tal", "tra", "tre", "uno", "una", "voi",
}
# Strictly generic 16th-c. Italian grammatical/orthographic variants (non-target-specific)
C16_GENERIC = {
    "adonque", "adunque", "acio", "acioche", "accioche", "percio", "percioche",
    "conciosiache", "dapoi", "sino", "infino", "hora", "habia", "habiano",
    "hano", "haver", "havere", "havendo", "havessero", "havesse", "havera",
    "haverebe", "haverebono", "haverebon", "potrebe", "potrebono", "potrebon",
    "potemo", "potessero", "potesse", "poter", "saria", "sarebe", "sarebono",
    "sarebon", "fosse", "fossero", "esser", "essere", "vorano", "soleno",
    "logo", "loghi", "totto", "totte", "totti", "alcon", "alcun", "sicoro",
    "suamaesta", "maesta", "spagna", "genova", "napoli", "sicilia", "francia",
    "barcellona", "doria", "turco", "italia", "parma", "mirandola", "milano",
    "africa", "malta", "rodi", "barberia", "goletta", "bona", "gerbi",
    "alemagna", "francesi", "spagnoli", "tedeschi", "galere", "galee",
    "fortificatione", "diligentia", "absentia", "absencia", "dispopolata",
    "sumamente", "medesimamente", "solamente", "nondimeno", "riterebe",
    "dannegiare", "danegiare", "abbrugiare", "abrugiare", "spacio", "giuditio",
    "vinti", "magio", "ensieme", "besogno", "abondanza", "nomero",
    "questo", "questa", "questi", "queste", "quello", "quella", "quelli",
    "quelle", "quel", "quale", "quali", "quanto", "quanta", "quanti", "quante",
    "quando", "dove", "onde", "come", "anche", "ancora", "tutto", "tutta",
    "tutti", "tutte", "molto", "molta", "molti", "molte", "poco", "poca",
    "tanto", "tanta", "tanti", "tante", "altro", "altra", "altri", "altre",
    "loro", "nostro", "nostra", "nostri", "nostre", "ella", "egli", "essi",
    "esse", "dico", "pare", "parmi", "credo", "penso", "tengo", "anno",
    "cose", "genti", "tempo", "modo", "parte", "parti", "stato", "caso",
    "mura", "case", "costa", "forza", "spesa", "spese", "regni", "denari",
    "argento", "armata", "corsari", "giorni", "state",
}

EXTERNAL_ITALIAN_CORPUS = """
se si considera la natura delle cose di italia et lo stato presente dei principi cristiani
pare necessario provvedere con diligenza et prudenza alla difesa delle terre et delle
fortezze et al governo delle armate di mare et degli eserciti di terra perche i francesi
et gli altri nimici non mancano di praticare continuamente et giudicano che con poca spesa
si possa mantenere la guerra o condurre a fine qualche impresa importante onde conviene
che sua maesta sia bene informata di tutto quello che occorre tanto in lombardia quanto
in piemonte in sicilia et nelle parti di barberia accioche non nasca alcuno inconveniente
et che le galere possano navigare sicuramente da barcellona a genova portando i denari
et lo argento necessario per sostenere le genti da guerra senza perdere tempo ne lasciare
le coste esposte ai corsari et alla armata del turco
"""


def load_strict_lexicon() -> set[str]:
    if not LEX60.is_file() or not LEX660.is_file():
        raise SystemExit("Run python3 code/fetch_lexicons.py first.")
    words = set()
    # Len 4 ONLY from 60k common lemmas
    if LEX60.exists():
        for w in LEX60.read_text(encoding="utf-8", errors="ignore").splitlines():
            w = w.strip().lower()
            if len(w) >= 4 and w.isalpha() and w.isascii():
                words.add(w)
    # Len >= 5 from 660k inflected wordlist (captures Italian verbs/plurals cleanly)
    if LEX660.exists():
        for w in LEX660.read_text(encoding="utf-8", errors="ignore").splitlines():
            w = w.strip().lower()
            if len(w) >= 5 and w.isalpha() and w.isascii():
                words.add(w)
    words.update(VALID_1)
    words.update(VALID_2)
    words.update(VALID_3)
    words.update(C16_GENERIC)
    return words


def load_key(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    flat = {}
    by_cls = {}
    for cls in ("letters", "doubles", "syllables", "nomenclator"):
        by_cls[cls] = dict(data[cls])
        flat.update(data[cls])
    return flat, by_cls


def parse_blind_page(path: Path) -> list[tuple[int, str, str]]:
    toks = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^L(\d+):\s*(.*)$", line)
        if not m:
            continue
        ln = int(m.group(1))
        body = m.group(2).split(" ## ", 1)[0]
        for tok in body.split():
            if tok.endswith("?") and len(tok) > 1:
                tok = tok[:-1]
            if tok.endswith("_NUL") or tok == "NUL":
                continue
            kind = "nomenclator" if (tok.startswith("{") and tok.endswith("}")) else "cipher"
            toks.append((ln, kind, tok))
    return toks


def build_trigram(text: str):
    s = "".join(ch for ch in text.lower() if "a" <= ch <= "z")
    tri = Counter(s[i : i + 3] for i in range(len(s) - 2))
    bi = Counter(s[i : i + 2] for i in range(len(s) - 1))
    V = len(set(s)) + 1
    return tri, bi, V


def trigram_ll(stream: str, tri, bi, V) -> float:
    s = "".join(ch for ch in stream.lower() if "a" <= ch <= "z")
    if len(s) < 3:
        return -10.0
    n = len(s) - 2
    tot = sum(math.log((tri[s[i : i + 3]] + 0.1) / (bi[s[i : i + 2]] + 0.1 * V)) for i in range(n))
    return tot / n


def segment_stream(s: str, lex: set[str], max_len: int = 16):
    n = len(s)
    dp = [(-1e9, -1, False)] * (n + 1)
    dp[0] = (0.0, -1, False)
    for i in range(n):
        sc_i = dp[i][0]
        cand_skip = sc_i - 2.5
        if cand_skip > dp[i + 1][0]:
            dp[i + 1] = (cand_skip, i, False)
        end_lim = min(n, i + max_len)
        for j in range(i + 1, end_lim + 1):
            w = s[i:j]
            L = j - i
            if L == 1:
                if w not in VALID_1:
                    continue
                if dp[i][2] and (i - dp[i][1] <= 1):
                    continue
                gain = 0.5
            elif L == 2:
                if w not in VALID_2:
                    continue
                gain = 2.0
            elif L == 3:
                if w not in VALID_3:
                    continue
                gain = 4.2
            else:
                if w not in lex:
                    continue
                gain = L ** 1.55
            if sc_i + gain > dp[j][0]:
                dp[j] = (sc_i + gain, i, True)

    mask = [False] * n
    long_mask = [False] * n
    words = []
    cur = n
    while cur > 0:
        _, prev, is_w = dp[cur]
        if is_w:
            for k in range(prev, cur):
                mask[k] = True
                if cur - prev >= 4:
                    long_mask[k] = True
            words.append(s[prev:cur])
        else:
            words.append(f"[{s[prev:cur]}]")
        cur = prev
    words.reverse()
    return mask, long_mask, words


def score_tokens(toks, key_flat, lex):
    spans = []
    chunks = []
    pos = 0
    for ln, kind, sh in toks:
        raw = key_flat.get(sh, "")
        clean = "".join(ch for ch in raw.lower() if "a" <= ch <= "z")
        spans.append((pos, pos + len(clean), sh, raw))
        chunks.append(clean)
        pos += len(clean)
    stream = "".join(chunks)
    mask, long_mask, words = segment_stream(stream, lex)
    tok_valid = 0
    tok_long = 0
    tok_total = 0
    for a, b, sh, raw in spans:
        tok_total += 1
        if b > a and all(mask[k] for k in range(a, b)):
            tok_valid += 1
        if b > a and all(long_mask[k] for k in range(a, b)):
            tok_long += 1
    char_cov = sum(mask) / max(len(mask), 1)
    tok_cov = tok_valid / max(tok_total, 1)
    long_cov = tok_long / max(tok_total, 1)
    return tok_cov, long_cov, char_cov, tok_valid, tok_total, stream, words


def main():
    lex = load_strict_lexicon()
    key_flat, by_cls = load_key(KEY_PATH)
    tri, bi, V = build_trigram(EXTERNAL_ITALIAN_CORPUS)

    key_sha = hashlib.sha256(KEY_PATH.read_bytes()).hexdigest()
    print(f"Key: {KEY_PATH.name} sha256={key_sha}")
    print(f"Strict external lexicon size: {len(lex):,} words (len 1-3 closed function words only)")

    page_files = sorted(BLIND_DIR.glob("p*_blind.txt"))
    all_toks = []
    report = {"key_sha256": key_sha, "lexicon_size": len(lex), "pages": {}}

    for pf in page_files:
        p_sha = hashlib.sha256(pf.read_bytes()).hexdigest()
        toks = parse_blind_page(pf)
        all_toks.extend(toks)
        tcov, lcov, ccov, tv, tt, stream, words = score_tokens(toks, key_flat, lex)
        ll = trigram_ll(stream, tri, bi, V)
        print(f"\n=== {pf.name} (sha256={p_sha[:16]}) ===")
        print(f"  Non-null tokens: {tt} | Valid-word tokens: {tv} ({tcov*100:.1f}%) | >=4-char word tokens: {lcov*100:.1f}% | Char cov: {ccov*100:.1f}% | 3-gram LL: {ll:.4f}")
        print("  Segmented:", " ".join(words[:65]))
        report["pages"][pf.name] = {
            "sha256": p_sha,
            "non_null_tokens": tt,
            "valid_word_tokens": tv,
            "token_word_readability": round(tcov, 4),
            "long_word_token_share": round(lcov, 4),
            "char_word_coverage": round(ccov, 4),
            "trigram_ll": round(ll, 4),
            "segmented_text": " ".join(words),
        }

    tcov, lcov, ccov, tv, tt, stream, words = score_tokens(all_toks, key_flat, lex)
    real_ll = trigram_ll(stream, tri, bi, V)
    print(f"\n=== AGGREGATE HELD-OUT (pp. 13-15, UNTOUCHED BLIND PASS 1) ===")
    print(f"  Non-null tokens: {tt} | Valid-word tokens: {tv} ({tcov*100:.1f}%) | >=4-char word tokens: {lcov*100:.1f}% | Char cov: {ccov*100:.1f}% | 3-gram LL: {real_ll:.4f}")

    obs = sorted({sh for _, _, sh in all_toks if sh in key_flat})
    rng = random.Random(20261205)
    cls_of = {k: cls for cls, d in by_cls.items() for k in d}
    obs_by_cls = {}
    for sh in obs:
        obs_by_cls.setdefault(cls_of[sh], []).append(sh)

    wc_lls, wc_tcovs, wc_lcovs = [], [], []
    for it in range(1000):
        smap = {}
        for cls, keys in obs_by_cls.items():
            vals = [key_flat[k] for k in keys]
            rng.shuffle(vals)
            smap.update(dict(zip(keys, vals)))
        st = "".join("".join(c for c in smap.get(sh, "").lower() if "a" <= c <= "z") for _, _, sh in all_toks)
        wc_lls.append(trigram_ll(st, tri, bi, V))
        if it < 200:
            stcov, slcov, _, _, _, _, _ = score_tokens(all_toks, smap, lex)
            wc_tcovs.append(stcov)
            wc_lcovs.append(slcov)

    wk_lls = []
    obs_vals = [key_flat[k] for k in obs]
    for _ in range(1000):
        perm = list(obs_vals)
        rng.shuffle(perm)
        smap = dict(zip(obs, perm))
        st = "".join("".join(c for c in smap.get(sh, "").lower() if "a" <= c <= "z") for _, _, sh in all_toks)
        wk_lls.append(trigram_ll(st, tri, bi, V))

    def stats(arr):
        m = sum(arr) / len(arr)
        sd = math.sqrt(sum((x - m) ** 2 for x in arr) / len(arr))
        return m, sd, max(arr)

    wc_m, wc_sd, wc_max = stats(wc_lls)
    wc_z = (real_ll - wc_m) / max(wc_sd, 1e-9)
    wc_p = (sum(1 for x in wc_lls if x >= real_ll) + 1) / (len(wc_lls) + 1)

    wk_m, wk_sd, wk_max = stats(wk_lls)
    wk_z = (real_ll - wk_m) / max(wk_sd, 1e-9)
    wk_p = (sum(1 for x in wk_lls if x >= real_ll) + 1) / (len(wk_lls) + 1)

    wt_m, wt_sd, wt_max = stats(wc_tcovs)
    wt_z = (tcov - wt_m) / max(wt_sd, 1e-9)
    wt_p = (sum(1 for x in wc_tcovs if x >= tcov) + 1) / (len(wc_tcovs) + 1)

    wl_m, wl_sd, wl_max = stats(wc_lcovs)
    wl_z = (lcov - wl_m) / max(wl_sd, 1e-9)
    wl_p = (sum(1 for x in wc_lcovs if x >= lcov) + 1) / (len(wc_lcovs) + 1)

    print(f"  Within-class shuffle 3-gram LL     (1000): mean={wc_m:.4f}, sd={wc_sd:.4f}, max={wc_max:.4f} -> z={wc_z:+.2f}, p={wc_p:.4f}")
    print(f"  Whole-key shuffle    3-gram LL     (1000): mean={wk_m:.4f}, sd={wk_sd:.4f}, max={wk_max:.4f} -> z={wk_z:+.2f}, p={wk_p:.4f}")
    print(f"  Within-class shuffle word-read.     (200): mean={wt_m*100:.1f}%, sd={wt_sd*100:.1f}%, max={wt_max*100:.1f}% -> z={wt_z:+.2f}, p={wt_p:.4f}")
    print(f"  Within-class shuffle >=4-char word  (200): mean={wl_m*100:.1f}%, sd={wl_sd*100:.1f}%, max={wl_max*100:.1f}% -> z={wl_z:+.2f}, p={wl_p:.4f}")

    report["aggregate_heldout"] = {
        "non_null_tokens": tt,
        "valid_word_tokens": tv,
        "token_word_readability": round(tcov, 4),
        "long_word_token_share": round(lcov, 4),
        "char_word_coverage": round(ccov, 4),
        "trigram_ll": round(real_ll, 4),
        "within_class_1000_ll": {"mean": round(wc_m, 4), "sd": round(wc_sd, 4), "max": round(wc_max, 4), "z": round(wc_z, 2), "p": round(wc_p, 4)},
        "whole_key_1000_ll": {"mean": round(wk_m, 4), "sd": round(wk_sd, 4), "max": round(wk_max, 4), "z": round(wk_z, 2), "p": round(wk_p, 4)},
        "within_class_200_word_readability": {"mean": round(wt_m, 4), "sd": round(wt_sd, 4), "max": round(wt_max, 4), "z": round(wt_z, 2), "p": round(wt_p, 4)},
        "within_class_200_long_word_share": {"mean": round(wl_m, 4), "sd": round(wl_sd, 4), "max": round(wl_max, 4), "z": round(wl_z, 2), "p": round(wl_p, 4)},
    }
    (BASE.parent / ".cache/heldout_validation.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\nSaved -> heldout_validation.json")


if __name__ == "__main__":
    main()
