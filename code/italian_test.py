from fetch_lexicons import cached
import collections
import hashlib
import unicodedata
from pathlib import Path

OUT = Path(__file__).resolve().parent
URL = ('https://raw.githubusercontent.com/UniversalDependencies/UD_Italian-ISDT/'
       '81c1a00644147588d285c3e3f8662b9d1df92f16/it_isdt-ud-train.conllu')


def normal(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s.lower()) if 'a' <= c <= 'z')


def blind_pages():
    pages = []
    for file in sorted((OUT/'inputs').glob('p*_blind.txt')):
        symbols = []
        for line in file.read_text().splitlines():
            if line.startswith('L'):
                for s in line.split(': ', 1)[1].split(' ##')[0].split():
                    s = s.removesuffix('?')
                    if s != 'NUL' and not s.endswith('_NUL'):
                        symbols.append(s)
        pages.append(symbols)
    return pages


def vocabulary():
    data = cached("italian.conllu", URL, "54794fa11011a7929024a01e2b1a3d77717eac457132b587069766c3de38a83b").read_bytes()
    forms = set()
    for line in data.decode().splitlines():
        cols = line.split('\t')
        if len(cols) == 10 and cols[0].isdigit() and cols[1].isalpha():
            form = normal(cols[1])
            if len(form) >= 4:
                forms.add(form)
    trie = {}
    for form in forms:
        node = trie
        for ch in form:
            node = node.setdefault(ch,{})
        node['$'] = True
    return trie, len(forms), hashlib.sha256(data).hexdigest()


def coverage(pages, lookup, trie):
    # Maximise characters explained by nonoverlapping attested words of length >=4.
    # Tie-break in favour of fewer words; mark tokens covered by a SINGLE such word.
    counts = []
    for shapes in pages:
        vals = [normal(lookup[s]) if s in lookup else '#' for s in shapes]
        stream = ''.join(vals)
        n = len(stream)
        opt = [(0,0)] * (n+1)
        stop = list(range(1,n+2))
        for i in reversed(range(n)):
            opt[i] = opt[i+1]
            node = trie
            j = i
            while j<n and stream[j] in node:
                node = node[stream[j]]
                j += 1
                if '$' in node:
                    score = (j-i+opt[j][0], opt[j][1]-1)
                    if score > opt[i]:
                        opt[i],stop[i] = score,j
        i = 0
        ends = [0] * n
        while i<n:
            j = stop[i]
            if j>i+1:
                ends[i:j] = [j]*(j-i)
            i = j
        i = hit = 0
        for v in vals:
            if ends[i] >= i+len(v):
                hit += 1
            i += len(v)
        counts.append((hit,len(shapes)))
    return counts


def shuffle(lookup,rng):
    # Use one global substitution for plaintext consonants and one for vowels.
    # Keep the final vowel of EVERY syllable, and renumber consonants across syllabary,
    # single and doubled letters consistently. Fixed literal nomenclator; preserve the
    # row families, homophones, sizes, repetitions, syllable lengths and suffix system.
    # Restrict consonant substitutions to ONSETS already in the key of the same
    # length, with identical sets of single/double/vowel-ending slots, so the
    # repertoire of plaintext outputs is itself unchanged.
    families = collections.defaultdict(set)
    for s, v in lookup.items():
        if s.startswith('{'):
            continue
        head,slot = family(v)
        families[head].add(slot)
    buckets = collections.defaultdict(list)
    for head,slots in sorted(families.items()):
        buckets[(tuple(sorted(slots)),len(head), head in set('aeiou'))].append(head)
    substitution = {}
    for heads in buckets.values():
        shuffled = heads.copy()
        rng.shuffle(shuffled)
        substitution.update(zip(heads,shuffled))
    result = {}
    for s,v in lookup.items():
        if s.startswith('{'):
            result[s] = v
        else:
            head,slot = family(v)
            to = substitution[head]
            result[s] = to if slot == 'single' else to+to if slot == 'double' else to+slot
    assert set(result.values()) == set(lookup.values())
    return result


def family(v):
    if len(v) == 1:
        return v,'single'
    if v == v[0]*2:
        return v[0],'double'
    return v[:-1],v[-1]


