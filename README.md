# Two Habsburg cipher documents from Simancas

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24907480.svg)](https://doi.org/10.5281/zenodo.24907480)

Cite as: Vander Galien, Craig. *Two Habsburg cipher documents from Simancas* (version 1.0.0). Zenodo, 2026. https://doi.org/10.5281/zenodo.24907480

In August 1548, the imperial ambassador in Genoa wrote privately to the Duke of Alba about who could secure the city before Prince Philip arrived. Three and a half years later, an Italian adviser answered questions carried by Francisco de Eraso for Emperor Charles V. This edition gives the Spanish and Italian texts, English translations, and the evidence for reading the cipher signs in both documents.

| Document | Read the text | Check a passage |
|---|---|---|
| Gómez Suárez de Figueroa to Alba, Genoa, 20 August 1548. AGS Estado 1380, ff. 7–8 | [Spanish](documents/1548-figueroa-to-alba/spanish.md) · [English](documents/1548-figueroa-to-alba/english.md) | [Commentary](documents/1548-figueroa-to-alba/commentary.md) · [Uncertain signs](documents/1548-figueroa-to-alba/apparatus.md) |
| Memorandum for Eraso, probably delivered 21 January 1552. AGS Estado 1380, ff. 151–154 | [Italian](documents/1552-eraso-memorandum/1552_italian.md) · [English](documents/1552-eraso-memorandum/1552_english.md) | [Dating and attribution](documents/1552-eraso-memorandum/1552_commentary.md) · [Contested signs](documents/1552-eraso-memorandum/CONTESTED.md) |

**Figueroa’s letter.** The ambassador argues that Andrea Doria must lead the negotiations in Genoa. He weighs a force of 1,500 against competing demands for Spanish troops in Lombardy, explains how 40 captains could supply 25 soldiers each, and reports a patrol of 25 galleys toward the Îles d’Hyères. A clear closing mentions 45,000 escudos. A separately published letter of 9 August corroborates the guard figures. The two dispatches have different recipients.

**The Eraso memorandum.** The adviser discusses how to meet a French advance to relieve Parma and Mirandola, whether to fortify or raze Mahdia in North Africa, and when galleys can safely bring funds from Spain. The delivery docket gives 21 January. The year 1549 stands separately beside the archival filing mark and appears in the catalogue. The campaign described was underway in January 1552, and Charles V’s correspondence places Eraso on a matching mission. Ferrante Gonzaga, governor of Milan, or his chancery is a candidate for authorship. The surviving copy is unsigned.

## What the key can tell us

The Imperial cipher of 1544–1554 uses signs for letters, doubled letters and syllables. Dots distinguish vowel sounds, while two dots beneath a sign can cancel it. A small codebook called a nomenclator represents whole names or titles. A faint dot can therefore change a syllable or silence it. At one disputed passage, comparing opposite sides of the sheet showed that apparent cancellation dots came through from the reverse. That evidence supports the reading *il capitale*, the principal sum. The edition keeps competing readings visible where the ink cannot settle them. [Key and sources](key/KEY.md) · [Archival images by page](IMAGES.md)

## Evidence and claim levels

Both substantive decipherments are **vetted with the printed uncertainties**. Here “vetted” means that a different model reviewed the reading against the witness and that the project documented a search for earlier readings. Neither edition has received external specialist confirmation.

- **1552.** The key was frozen after work on pages 1–12. On the first transcription of pages 13–15, 626 of 1,264 signs (49.53%) fell entirely within Italian words of at least four letters in an independent vocabulary. None of 999 randomized keys preserving the syllable families matched that score (z = 9.17, empirical p = 0.001). In blind collation, both readers chose the same sole sign at 772 of 1,113 proposed edits (69.36%). Including alternatives, agreement reached 795 (71.43%). Comparison with the scans resolved another 295 positions after exact agreement, leaving 46 contested. These counts concern proposed edits. Inherited signs did not all receive a blind second reading. [Review trail](documents/1552-eraso-memorandum/review.md)
- **1548.** The Spanish adaptations were tested on first-pass images 4–5 after development on images 1–3. The initial short-word test was inconclusive (p = 0.095). An independent test counted characters in Spanish words of at least four letters. Coverage was 58.16%, higher than all 999 keys shuffled within sign classes (z = 8.99, empirical p = 0.001). The wider review also tested unrestricted permutations, uniform reassignment, and shuffles preserving homophones and final vowels. Visual collation covered all five written images. Nine positions retain uncertainty marks, including three tears and the unattested codeword `{am}`. [Review trail](documents/1548-figueroa-to-alba/review.md)

**“First full reading” remains a candidate for both documents.** The search covered PARES and neighbouring folios, Spinola’s *Documenti ispano-genovesi*, the *Calendar of State Papers, Spain*, indexed Spanish correspondence collections, Cryptiana, Cyphersolver, DECODE, and Mikel García Larragán’s work. For 1548 it extended to HathiTrust, Internet Archive and Google Books. No earlier complete reading surfaced. Two print works still require page-by-page inspection for the 1548 letter: *Epistolario del III Duque de Alba*, vol. I (1952), and Ricardo Magdaleno Redondo’s *Papeles de Estado de Génova*, Catálogo XXV (1972). An earlier edition or a separately filed contemporary decipherment would change the priority claim. [1552 search evidence](documents/1552-eraso-memorandum/1552_commentary.md) · [1548 search evidence](documents/1548-figueroa-to-alba/prior-art.md)

## Reproduce the edition

Run from the repository root with Python 3.10 or later. Each command below writes a plaintext to standard output. The Italian decoder applies the editorial spacing table after decoding the signs. The Spanish ledger covers the cipher body; its clear opening, closing and address appear in the Spanish reading.

```sh
python3 code/reproduce.py 1548
python3 code/reproduce.py 1552
python3 code/validate.py
```

Validation compares both results byte for byte, checks the frozen key digest, recounts the Italian collation, and reruns the two headline held-out tests. It uses curl on the first run to retrieve checksum-verified language resources from UD Italian ISDT and FrequencyWords. Later runs use the local cache. The original Italian first-pass dictionary and full-corpus scorers can also be run in sequence with `python3 code/fetch_lexicons.py`, `python3 code/validate_heldout.py` and `python3 code/score_full_corpus.py`. Those early scores use an expanded historical and topical lexicon.

## Method and credits

Three AI tools assisted under the author's direction. Anthropic Claude planned the work and judged which results to keep. OpenAI Codex and Google Gemini transcribed, decoded, collated and cross-reviewed the documents. Responsibility for the interpretation and final text rests with Craig Vander Galien. The sign ledgers record editorial choices, agreements and remaining doubts. English translations and supplied word divisions are editorial interpretations.

The key draws on the Simancas compilation AGS Biblioteca D/00203 (also cited as AGS MPD D/00203), Aloys Meister (1906), María José Bertomeu Masiá (2009), and Satoshi Tomokiyo’s *Cryptiana*. Tomokiyo identified the cipher family and recorded trial readings of the opening lines of both documents, including the Italian opening *se si considera lo stato presente*. Cyphersolver catalogued the Eraso witness and tabulated the Simancas key. George Lasry’s work on other enciphered Simancas dispatches provides important historical and computational precedents. [Sources and credits](key/KEY.md)

## Citation

Craig Vander Galien (2026). *Two Habsburg cipher documents from Simancas*. Version 1.0.0. Cite the AGS shelfmark and page/line address alongside quotations. [Citation metadata](CITATION.cff) · [Archive citations](IMAGES.md) · [Text and data license](TEXT_LICENSE.md) · [Code license](LICENSE)
