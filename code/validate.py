"""Replay the edition's headline checks on first-pass readings and signed collation."""
import hashlib
import random
import statistics
from collections import Counter

import italian_test as it
import spanish_test as es
from reproduce import ITALIAN, ROOT, SPANISH, flatten, italian, key_groups, rows, spanish


def require(actual, expected):
    if actual != expected:
        raise ValueError(f"Expected {expected!r}, got {actual!r}")


def check_italian():
    key = flatten(key_groups())
    pages = it.blind_pages()
    trie, size, _ = it.vocabulary()
    require(size, 24292)
    counts = it.coverage(pages, key, trie)
    hits, total = map(sum, zip(*counts))
    require((hits, total), (626, 1264))
    rng = random.Random(15520121)
    trials = [sum(n for n, _ in it.coverage(pages, it.shuffle(key, rng), trie))
              for _ in range(999)]
    z = (hits - statistics.mean(trials)) / statistics.pstdev(trials)
    require((round(z, 2), sum(n >= hits for n in trials)), (9.17, 0))
    print(f"1552 blind pages 13–15: {hits}/{total} signs ({hits/total:.2%}), z={z:.2f}, p=0.001")
    edits = [r for r in rows(ITALIAN / "tokens_consensus.tsv") if r["scope"] == "sign edit"]
    exact = sum(r["astra"] == r["gemini"] for r in edits)
    inclusive = sum(r["gemini"] in r["astra"].split("|") for r in edits)
    status = Counter(r["status"] for r in edits)
    require((len(edits), exact, inclusive, status["adjudicated"], status["contested"]),
            (1113, 772, 795, 295, 46))
    print(f"1552 collation: {exact}/{len(edits)} exact, {inclusive} inclusive, "
          f"{status['adjudicated']} adjudicated, {status['contested']} contested")


def check_spanish():
    original = rows(ROOT / "code/inputs/1548-first-pass.tsv")
    heldout = [(r["image"], r["cipher_line"], r["position"], r["kind"], r["shape"],
                int(r["uncertain"]), r["split"]) for r in original if r["split"] == "test"]
    groups = key_groups(ROOT / "code/inputs/1548-training-changes.json")
    key = flatten(groups)
    used = {r[4] for r in heldout if r[3] == "cipher" and not r[5] and r[4] in key}
    _, ge4, strict, _ = es.load_clean_es_lexicon()

    def score(mapping):
        return es.segment_strict_ge4_cov(es.decode_spans(heldout, mapping), ge4, strict)[0]

    real = score(key)
    rng = random.Random(es.SEED)
    trials = [score(es.make_null_key(rng, "within_class", key, groups, used)) for _ in range(999)]
    stat = es.summarize_null(real, trials)
    require((round(real * 100, 2), round(stat["z"], 2), stat["p_plus_one"]), (58.16, 8.99, 0.001))
    print(f"1548 blind images 4–5: {real:.2%} character coverage, z={stat['z']:.2f}, p=0.001")
    final = rows(SPANISH / "tokens_final.tsv")
    require((len(original), len(final), sum(int(r["uncertain"]) for r in final)), (2075, 2074, 9))
    print("1548 collation: 2,075 first-pass slots, 2,074 final slots, 9 marked uncertain")


if __name__ == "__main__":
    require(hashlib.sha256((ROOT / "key/key_frozen.json").read_bytes()).hexdigest(),
            (ROOT / "key/key_frozen.sha256").read_text().split()[0])
    require(italian().encode(), (ITALIAN / "plaintext_consensus.txt").read_bytes())
    require(spanish().encode(), (SPANISH / "plaintext_final.txt").read_bytes())
    print("Frozen key checksum and both diplomatic plaintexts match.")
    check_italian()
    check_spanish()
