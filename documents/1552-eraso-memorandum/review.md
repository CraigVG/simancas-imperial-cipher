# Review of the Italian memorandum

These extracts follow the successive reviews. The final census supersedes the sample verdict on the earlier transcription.

## Initial independent review (Astra)

| Claim under review| Verdict | What the evidence supports |
|---|---|---|
| Decipherment | **Weakened as stated. Vetted for a substantially intelligible Italian reading across all 15 cipher pages.** | A fresh decoder reproduces every printed literal line, and the published key alone recovers connected sense. “Complete” is defensible for page coverage. The diplomatic transcription, exact wording and working translation remain **candidate**. Some gaps and consequential restorations are unresolved. |
| 21 January 1552 | **Survives, vetted as the probable date of delivery of the memorandum represented by the copy.** | The original docket gives the day and month. The active Parma–Mirandola campaign and the documented Genoa mission put Eraso there in the matching January. The month/day is stronger than any claim about the date the surviving copy was enciphered. The “depopulated Mahdia” proof is **killed**. |
| Ferrante I Gonzaga | **Survives as a probable attribution. Personal authorship of this unsigned text remains candidate.** | Charles V explicitly records sending Eraso to consult Don Fernando and names the same French relief threat and need for German reinforcements. That identifies the intended adviser. The copy could have been drafted or transmitted by his staff. |

PARES describes **eight leaves**. The 16 scans show 15 written cipher sides, including the clear introduction, and one docket side. The archive catalogues the item in Genoa under 21 January 1549. A useful catalogue revision would distinguish its supplied year, probable historical date, conjectural author and place of filing. [PARES description](https://pares.cultura.gob.es/ParesBusquedas20/catalogo/description/3567239)

## Gemini correction pass

Every cipher page of AGS `EST,LEG,1380,151-154` (`PARES 3567239`, `img01`–`img15`, 326 cipher-bearing lines, 6,753 original non-cleartext tokens) plus the cover endorsement (`img16`, cleartext only) was inspected line by line and sign by sign against the original PARES scans at 2×, 4×, and 6×–7× magnification, using `cifra_ags_top.jpg` and `cifra_ags_bot.jpg` (AGS Biblioteca D/00203 no. 243) as paleographic reference and Astra's three-page audit (`../review/collation.tsv`, `../REVIEW_ASTRA.md`) as a starting checklist. Neither `../key_frozen.json` nor any file outside `correction/` was edited.

| Category | `certain` | `probable` | `uncertain` | Total |
|---|---:|---:|---:|---:|
| **All rows in `correction/changes.tsv`** | **1019** | **82** | **67** | **1168** |
| Sign-level edits (substitutions + insertions + deletions) | 1000 | 82 | 31 | 1113 |
| Uncertainty-flag-only entries (`old_sign == new_sign`) | 19 | 0 | 36 | 55 |
| PNG verification crops in `correction/crops/` | 102 (10.0%) | 82 (100%) | 67 (100%) | 251 |

- **Edit-type breakdown (`1168` rows):** `1085` substitutions, `26` insertions of omitted glyphs, `2` deletions of phantom tokens, and `55` uncertainty-flag-only entries (`19` resolving original `uncertain=1` flags in `../tokens.tsv` to `certain`; `36` preserving or adding `uncertain` visual flags on unchanged signs).
- **Token count change:** `6,762` total rows in `../tokens.tsv` (6,753 cipher/null/nomenclator signs on pp. 1–15 + 9 cleartext rows on p. 1 and p. 16) → `6,786` rows in `correction/tokens_corrected.tsv` (+26 insertions, −2 deletions = +24 net). All `67` remaining uncertain signs (`uncertain=1`) are visibly marked as `[?val]` (or `[?∅]` for one uncertain null at `p05 L15`) in `correction/plaintext_corrected.txt`.
- **Verification crops:** `251` small PNG crops (2× upscaled with autocontrast and bottom alignment caret) saved in `correction/crops/` and linked in `correction/changes.tsv` (`crop_file`): 100% of `probable` (`82`), 100% of `uncertain` (`67`), and a reproducible random 10% sample (`seed=42`) of `certain` (`102/1019`).
- **Cover endorsement (`p16`, `img16`):** Visually checked upright; all 7 cleartext lines in `../tokens.tsv` match the scan (`Genova / Copia de la memoria / data ad erasso a' xxj / di Gen.o / per S. Alte. / 1549 / E 1380 f.o 151 al 154`; minor orthographic note: the cursive foliation reads `151 a 154` or `151 al 154`). No cipher signs appear on `p16`.

## Independent blind sample (Astra)

I sampled from all 1,113 shape-changing rows, including insertions and deletions. I excluded the 55 flag-only rows from the draw. Seed **15520923** selected 166 different original-ledger addresses across all 15 cipher pages. Within each confidence level I sampled separately from edits touching one of the six specified dotted families and other edits. The resulting sample comprised 80/166 edits touching those families, against 457/1,113 in the population. Within an edit I classified the proposed dotted family first, then the earlier dotted family if necessary. This includes changes of base as well as changes of dot count.

I verified all 15 scan hashes against the local PARES acquisition manifest. I read masked full-width strips and enlarged regions derived from those scans. Unchanged neighboring signs identified positions. Sample signs and the other proposed changes were hidden. Template alignment used unchanged signs from the original ledger. Full lines permitted recovery when a caret missed its target. I used the published cipher chart as a sign-name reference. The worker’s labeled crops, Italian text and edit explanations stayed closed until the readings were locked. The task brief had already disclosed the historical phrases. In looking for the earlier image tooling I also saw the previous three-page reviewer’s position list before locking. The sensitivity calculation below removes those marked addresses.

The locked readings have SHA-256 `e11a08f8e147eb113ac6f033b2b5be5d60d1f134cf3a56f114f4227ac1b61653`. The selected addresses have SHA-256 `b91f3ac622d757b867c42f45f0ae940e32e2cb0ff908d2244223f9a76f75f143`. Each row has a single reading or a list of alternatives separated by a vertical bar. **Exact** means the submitted sign was the only locked reading. **Compatible** includes exact readings and alternatives naming the proposal. **Blind rejection** means the proposal did not appear among the locked readings. This is a measure of independent reproducibility. It counts localization and reviewer errors as disagreements. All intervals in the following tables are two-sided 95% Wilson intervals on sampled addresses.

| Confidence | Sample | Exact agreement (95% CI) | Compatible | Blind rejection (95% CI) |
|---|---:|---:|---:|---:|
| certain | 100 | 86/100 · 86.0% [77.9, 91.5] | 88/100 | 12/100 · 12.0% [7.0, 19.8] |
| probable | 45 | 25/45 · 55.6% [41.2, 69.1] | 33/45 | 12/45 · 26.7% [16.0, 41.0] |
| uncertain | 21 | 8/21 · 38.1% [20.8, 59.1] | 11/21 | 10/21 · 47.6% [28.3, 67.6] |
| certain + probable | 145 | 111/145 · 76.6% [69.0, 82.7] | 121/145 | 24/145 · 16.6% [11.4, 23.4] |
| all | 166 | 119/166 · 71.7% [64.4, 78.0] | 132/166 | 34/166 · 20.5% [15.0, 27.3] |

| Dotted family touched | Sample | Exact agreement (95% CI) | Blind rejection (95% CI) |
|---|---:|---:|---:|
| 6 | 15 | 86.7% [62.1, 96.3] | 6.7% [1.2, 29.8] |
| L | 9 | 44.4% [18.9, 73.3] | 33.3% [12.1, 64.6] |
| y | 15 | 86.7% [62.1, 96.3] | 6.7% [1.2, 29.8] |
| g | 9 | 66.7% [35.4, 87.9] | 33.3% [12.1, 64.6] |
| A | 6 | 83.3% [43.6, 97.0] | 0.0% [0.0, 39.0] |
| v | 26 | 61.5% [42.5, 77.6] | 30.8% [16.5, 50.0] |
| other | 86 | 72.1% [61.8, 80.5] | 20.9% [13.7, 30.7] |

Only 13 sampled edits were direct one-dot/two-dot switches within the same base. Eleven agreed exactly and two were incompatible (15.4% rejection, 4.3–42.2%). The broader family results should not be used as estimates of the error rate of dot counting alone. No direct v-dot switch was drawn. After unmasking, the two-sided image comparison at p01 L07.13 resolved one such dispute in favor of the single front dot in *rottura*.

- The combined sample had 111 exact readings and ten compatible alternatives. Even if only unambiguous, single-sign disagreements count, the result is 15/145 or 10.3% (6.4–16.4%).
- Four certain/probable blind disagreements clearly picked up adjacent characters (IDs 18, 89, 117 and 118). Removing those addresses gives 20/141 or 14.2% (9.4–20.9%). The raw table preserves them. Removing all earlier Astra-marked addresses in this confidence group gives 24/131 or 18.3% (12.6–25.8%).
- Weighting each confidence-by-dot stratum by its population size gives a 13.1% point estimate for certain/probable incompatibility. The Wilson intervals describe the unweighted sample. Position and page errors can cluster.
- Second inspection supported keeping several proposed signs. Examples include the dashes at p01 L11.7 and p04 L12.8, where another face supplies an apparent dot or loop, and the singly dotted j at p12 L13.8. Four sampled signs receive an editorial rollback or replacement. Numerous others need a qualification. The post-comparison edit count cannot substitute for the blind gate.

Locked readings · Draw · Counts and intervals · All 1,168 ledger rows with separate blind and editorial decisions

## Final census

| Group | Sign edits | Same sole sign | Gemini present among several | Disjoint readings | Final agree | Adjudicated | Contested |
|---|---:|---:|---:|---:|---:|---:|---:|
| all | 1113 | 772 | 23 | 318 | 772 | 295 | 46 |
| previous sample | 166 | 119 | 13 | 34 | 119 | 28 | 19 |
| new pass | 947 | 653 | 10 | 284 | 653 | 267 | 27 |
| new pass excluding eight foreknown loci | 939 | 649 | 10 | 280 | 649 | 263 | 27 |
| excluding five foreknown comparator labels | 1108 | 768 | 23 | 317 | 768 | 294 | 46 |
| certain | 1000 | 718 | 11 | 271 | 718 | 264 | 18 |
| probable | 82 | 44 | 9 | 29 | 44 | 21 | 17 |
| uncertain | 31 | 10 | 3 | 18 | 10 | 10 | 11 |

Including alternatives, 795/1,113 (71.43%) of the locked readings contain Gemini’s choice. The unit is an addressed edit. A missed location counts against blind agreement. No sampling interval is needed for the census. The earlier 16.6% rejection statistic applied to the certain/probable stratum of the earlier sample. Page and confidence counts

Eight previously exposed loci in the new pass were also reread in shuffled, address-free crops. The table reports the original locked readings and includes a sensitivity row excluding those loci.
