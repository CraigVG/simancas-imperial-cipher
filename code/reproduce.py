"""Write one edition's diplomatic plaintext to standard output."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ITALIAN = ROOT / "documents/1552-eraso-memorandum"
SPANISH = ROOT / "documents/1548-figueroa-to-alba"


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def key_groups(overlay=None):
    key = json.loads((ROOT / "key/key_frozen.json").read_text())
    del key["_meta"]
    if overlay:
        for group, changes in json.loads(overlay.read_text()).items():
            for symbol in changes:
                for table in key.values():
                    table.pop(symbol, None)
            key[group].update(changes)
    return key


def flatten(groups):
    return {s: v for table in groups.values() for s, v in table.items()}


def italian_value(shape, key):
    if shape in {"[DEL]", "NUL"} or shape.endswith("_NUL"):
        return "∅"
    if shape == "o+flourish":
        return key["o+"]
    if shape.startswith("UNK") or shape in {"blot", "overstrike"}:
        return "illeg."
    return key.get(shape, "⟦" + shape + "⟧")


def italian_token(row, key):
    if row["kind"] == "clear":
        return "«" + row["final"] + "»"
    options = [italian_value(s, key) for s in row["final"].split("|")]
    if row["status"] == "contested":
        if len(set(options)) > 1:
            options = list(dict.fromkeys(options))
        return "[?" + "|".join(options) + "]"
    value = options[0]
    if row["final"] == "[DEL]":
        return ""
    if row["uncertain"] == "1" or value.startswith("⟦") or value == "illeg.":
        return "[?" + value + "]"
    return "" if value == "∅" else value


def italian():
    key = flatten(key_groups())
    lines = defaultdict(list)
    for row in rows(ITALIAN / "tokens_consensus.tsv"):
        value = italian_token(row, key)
        if value != row["plaintext"]:
            raise ValueError(f"Glyph rendering differs at {row['page']}.{row['line']}.{row['position']}")
        lines[row["page"], row["line"]].append(value.replace(" ", ""))
    out = HEADER.splitlines()
    previous = None
    for row in rows(ITALIAN / "spacing.tsv"):
        p, line = row["page"], row["line"]
        chars = "".join(lines.pop((p, line)))
        spaces = Counter(int(i) for i in row["spaces_before_character"].split(",") if i)
        if p != previous:
            out.extend(["", f"=== PAGE {int(p):02} ==="])
            previous = p
        body = "".join(" " * spaces[i] + ch for i, ch in enumerate(chars))
        out.append(f"p{int(p):02} L{int(line):02}  {body}")
    if lines:
        raise ValueError("Missing editorial spacing data")
    return "\n".join(out) + "\n"


def spanish_token(row, key):
    shape, kind = row["shape"], row["kind"]
    if kind == "null":
        return "·"
    if kind == "clear":
        return " «" + shape[5:] + "» "
    if kind == "punctuation":
        return " / "
    value = key.get(shape)
    doubtful = row["uncertain"] == "1"
    if kind == "nomenclator":
        if value is None:
            return " ⟦" + shape + ("?" if doubtful else "") + "⟧ "
        return " [" + value.strip("[]") + "] "
    if value is None:
        return "⟦" + shape + "⟧"
    return "‹" + value + "?›" if doubtful else value


def spanish():
    key = flatten(key_groups(ROOT / "key/1548-final-changes.json"))
    lines = defaultdict(list)
    for row in rows(SPANISH / "tokens_final.tsv"):
        lines[int(row["image"]), int(row["cipher_line"])].append(spanish_token(row, key))
    return "".join(f"{p}.{n:02} {''.join(values).strip()}\n"
                   for (p, n), values in sorted(lines.items()))

HEADER = """Archivo General de Simancas, Estado, legajo 1380, ff. 151–154. PARES 3567239.
Reading text under the frozen key. Source line breaks and original spellings are retained.
Spaces are editorial. A word may run over two manuscript lines. A doubtful syllable spanning a word boundary stays together.
[?x] marks a doubtful reading. [?x|y] gives alternatives. ∅ contributes no plaintext. ⟦label⟧ has no frozen mapping.
« » encloses clear writing. Square-bracketed titles expand nomenclators. The last page is the inherited clear cover."""

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=["1548", "1552"])
    edition = parser.parse_args().edition
    print(spanish() if edition == "1548" else italian(), end="")
