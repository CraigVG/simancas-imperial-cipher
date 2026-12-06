import hashlib, statistics, unicodedata
from collections import Counter, defaultdict
import random
from fetch_lexicons import cached

SEED = 15481571
N_NULL = 999

# Closed set of standard Spanish 1-3 letter function words (no OpenSubtitles noise)
ES_CLOSED_1 = {"a", "e", "o", "u", "y"}
ES_CLOSED_2 = {
    "al", "de", "el", "en", "es", "ha", "he", "la", "le", "lo",
    "me", "mi", "ni", "no", "os", "se", "si", "su", "te", "ti",
    "tu", "un", "va", "ve", "ya", "yo",
}
ES_CLOSED_3 = {
    "asi", "aun", "con", "dar", "del", "dia", "don", "dos", "era",
    "esa", "ese", "eso", "fue", "han", "hay", "ida", "las", "les",
    "los", "mal", "mas", "mil", "mis", "muy", "nos", "pan", "paz",
    "pie", "por", "que", "rey", "san", "sea", "ser", "sin", "son",
    "sus", "tal", "tan", "ten", "uno", "una", "van", "ver", "vez", "vos",
}


def fold(s: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c)
    )


def load_clean_es_lexicon():
    """es_50k.txt restricted to >=4-letter ASCII words + closed 1-3 function words."""
    p = cached("es_50k.txt", "https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/es/es_50k.txt", "dcff3ad4316192f4dc4ff7d26e637c6ff314ef1ca0f3f720c5649018a71056c0")
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    assert sha == "dcff3ad4316192f4dc4ff7d26e637c6ff314ef1ca0f3f720c5649018a71056c0"
    counts = Counter()
    for row in p.read_text(encoding="utf-8").splitlines():
        word, num = row.rsplit(" ", 1)
        w = fold(word)
        if w.isascii() and w.isalpha():
            counts[w] += int(num)
    # Strict >=4-char lexicon (plus closed 1-3 function words for strict segmentation)
    ge4 = {w for w in counts if len(w) >= 4}
    strict = ge4 | ES_CLOSED_1 | ES_CLOSED_2 | ES_CLOSED_3
    return counts, ge4, strict, sha



def decode_spans(rs, key):
    """Continuous alphabetic spans separated by hard breaks (uncertain/unknown/punct/nom/clear)."""
    buf = []
    for pg, ln, pos, kind, s, u, split in rs:
        if kind == "cipher" and not u and s in key and key[s]:
            buf.append(fold(key[s]))
        else:
            buf.append("|")
    return [sp for sp in "".join(buf).split("|") if sp]


def segment_strict_ge4_cov(spans: list[str], ge4: set[str], strict: set[str]):
    """Max-weight segmentation on strict lexicon (closed 1-3 + >=4 es_50k); return >=4-char cov."""
    tot_chars = 0
    ge4_chars = 0
    ge5_chars = 0
    for s in spans:
        n = len(s)
        tot_chars += n
        dp = [(-1e9, -1, 0)] * (n + 1)
        dp[0] = (0.0, -1, 0)
        for i in range(n):
            sc = dp[i][0]
            if sc - 2.5 > dp[i + 1][0]:
                dp[i + 1] = (sc - 2.5, i, 0)
            for j in range(i + 1, min(n, i + 18) + 1):
                w = s[i:j]
                L = j - i
                if L == 1:
                    if w not in ES_CLOSED_1:
                        continue
                    gain = 0.4
                elif L == 2:
                    if w not in ES_CLOSED_2:
                        continue
                    gain = 1.6
                elif L == 3:
                    if w not in ES_CLOSED_3:
                        continue
                    gain = 3.5
                else:
                    if w not in ge4:
                        continue
                    gain = L ** 1.55
                if sc + gain > dp[j][0]:
                    dp[j] = (sc + gain, i, L)
        cur = n
        while cur > 0:
            _, prev, wlen = dp[cur]
            if wlen >= 4:
                ge4_chars += wlen
            if wlen >= 5:
                ge5_chars += wlen
            cur = prev
    return ge4_chars / max(tot_chars, 1), ge5_chars / max(tot_chars, 1)



def make_null_key(rng: random.Random, mode: str, key: dict, groups: dict, used: set[str]):
    perm = key.copy()
    if mode == "within_class":
        for cls in ("letters", "syllables", "doubles"):
            labels = sorted(used & groups[cls].keys())
            vals = [key[s] for s in labels]
            rng.shuffle(vals)
            perm.update(zip(labels, vals))
    elif mode == "all_symbol_perm":
        labels = sorted(
            used & (groups["letters"].keys() | groups["syllables"].keys() | groups["doubles"].keys())
        )
        vals = [key[s] for s in labels]
        rng.shuffle(vals)
        perm.update(zip(labels, vals))
    elif mode == "uniform_key_reassign":
        labels = sorted(
            used & (groups["letters"].keys() | groups["syllables"].keys() | groups["doubles"].keys())
        )
        pool = sorted(
            {
                v
                for cls in ("letters", "syllables", "doubles")
                for v in groups[cls].values()
                if v
            }
        )
        chosen = rng.sample(pool, len(labels)) if len(labels) <= len(pool) else [rng.choice(pool) for _ in labels]
        perm.update(zip(labels, chosen))
    elif mode == "homophone_vowel_preserving":
        # Strictest possible structural null:
        # 1) Letters: group homophones (shapes sharing a plaintext value) and permute distinct values
        for cls in ("letters", "doubles"):
            labels = sorted(used & groups[cls].keys())
            by_val = defaultdict(list)
            for s in labels:
                by_val[key[s]].append(s)
            uvals = sorted(by_val.keys())
            shuffled = list(uvals)
            rng.shuffle(shuffled)
            for old_v, new_v in zip(uvals, shuffled):
                for s in by_val[old_v]:
                    perm[s] = new_v
        # 2) Syllables: group homophones AND preserve final vowel (-a/-e/-i/-o/-u),
        #    permuting only among distinct syllable values sharing the same final vowel!
        syl_labels = sorted(used & groups["syllables"].keys())
        by_vowel = defaultdict(lambda: defaultdict(list))
        for s in syl_labels:
            v = fold(key[s])
            vow = v[-1] if v and v[-1] in "aeiou" else "other"
            by_vowel[vow][key[s]].append(s)
        for vow, val_map in by_vowel.items():
            uvals = sorted(val_map.keys())
            shuffled = list(uvals)
            rng.shuffle(shuffled)
            for old_v, new_v in zip(uvals, shuffled):
                for s in val_map[old_v]:
                    perm[s] = new_v
    else:
        raise ValueError(mode)
    return perm


def summarize_null(real_val: float, null_vals: list[float]):
    mu = statistics.mean(null_vals)
    sd = statistics.stdev(null_vals)
    mx = max(null_vals)
    z = (real_val - mu) / sd if sd > 0 else float("inf")
    p = (1 + sum(1 for v in null_vals if v >= real_val)) / (len(null_vals) + 1)
    return {
        "real": round(real_val, 5),
        "null_mean": round(mu, 5),
        "null_sd": round(sd, 5),
        "null_max": round(mx, 5),
        "z": round(z, 3),
        "p_plus_one": round(p, 4),
    }


