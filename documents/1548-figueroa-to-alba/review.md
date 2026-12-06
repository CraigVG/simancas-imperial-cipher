# Review of the Spanish letter

The following verdicts concern the intermediate transcription. The final edition subsequently completed collation on images 1–2.

| Claim | Verdict | Basis and scope |
|---|---|---|
| **(a) Decipherment** | **`vetted`** (core Spanish decipherment and held-out validity); **`weakened`** (submitted diplomatic transcription, key overrides, and uncollated `READING.md` prose) | The pre-registered word-rate test failed (`z = +1.31, p = .095`) solely due to a mathematical defect in the metric, not a weak reading or generous homophone null. Across 4 null models and 5 well-posed metrics, held-out Images 4–5 beat chance at `p = 0.001` (`z = +5.44` to `+38.81`), even using the unmodified Eraso base key with zero Figueroa adaptations (`z = +8.71` DP cost; `z = +16.21` 16th-c. Spanish 4-gram LM; `z = +24.35` held-out token top-1 prediction). Visual collation of Images 3–5 confirms the core text (1,100 vs 1,500 guard, `XL` captains × `25` = `1,000`, `500` baseline, new-government delay, `25` galleys to `Isla de Eras`), but reveals **62 output-changing token errors** across 1,194 tokens (`5.19%`), 5 faulty/unnecessary `training_changes.json` overrides, 10 unparsed nulls/misflags, one misread clause (`me d[i]jo`, guessed as `[mandó?]`), one unbracketed editorial insertion (`aquí` at 3.24), and 3 clear-closing misreads on Image 5. Images 1–2 were not collated here and remain `candidate`. |
| **(b) "First full reading"** | **`candidate`** | No prior full reading or contemporary *descifrado* was found across Tomokiyo, Cyphersolver (catalogue + live GitHub `targets/figueroa1534/`), DECODE v2 (all 10,106 records), Mikel García Larragán's blog, Spinola et al. (1868), immediate PARES neighbors (`1380,4–15`), and indexed web searches of CODOIN, CSP Spain IX, *Corpus documental de Carlos V*, Pacini, and the 1952 *Epistolario del III Duque de Alba*. Held at `candidate` (not `vetted`) for two reasons: (1) Images 1–2 have not yet undergone independent visual collation to match the 0-unknown standard reached on Images 3–5, and (2) unindexed print/archival gaps remain (*Epistolario del III Duque de Alba* Vol. I [1952], Magdaleno's Simancas Genoa catalog, non-adjacent folios of `EST,LEG,1380`, and the Casa de Alba archive). Credit Tomokiyo for cipher identification and a ~70-syllable opening trial (lines 1.01–1.05), and Spinola (1868, Doc. CXLII) for the 1,100 / 1,500 / 40×25 guard figures. |


## Final collation

| Image | Original slots | Output-changing edits | Share of original slots | Silent changes | Rows | Reading evidence |
|---|---:|---:|---:|---|---:|---|
| Image 1 (14 lines, train) | 270 | 22 | 8.15% | 1 (`cr- → g-`) | 23 | 20 certain, 3 probable; restores `buesa señoria`, `nueso`, `platique`, `· ayuda`, `fabor`, `una parte`, `prenda`, `estubo`, `creo`, `dicho` |
| Image 2 (31 lines, train) | 611 | 29 | 4.75% | 3 (`cr- → g-`) + 1 flag (`{am}`) | 33 | 32 certain, 1 uncertain (`{am}`); restores `acautelarse`, `ciudad`, `sucecion`, `negocio`, `juzgaba`, `fuese`, `numero`, `conpañia · a su «al:»`, `ytalianos`, `lugares y`, `mas`, `fuere`, `gente`, `escusar` |
| **Subtotal Images 1–2** | **881** | **51** | **5.79%** | **4 + 1 flag** | **56** | **52 certain, 3 probable, 1 uncertain** |
| Image 3 (31 lines, train) | 584 | 32 | 5.48% | 2 (`cr- → g-`) | 34 | Restores `hera`, `hecho`, `magestad`, `causa`, `crecido`, `escusado/escusar`, `boluntad`, `procuro`, `«XL»`, `uno`, `señor`, `aunque`, `buelbe`, `creo`, `necesario`, `crecer` |
| Image 4 (30 lines, held-out) | 564 | 27 | 4.79% | 4 (`cr- → g-`) | 31 | Restores `suceden`, `ubiere`, `platicado`, `esecucion`, `necesi·dad`, `secreto`, `nuebo`, `presente`, `antes`, `hiço`, `fuese`, `cabo`, `comi·go`, `me da[=di]jo`, `bolber`, `españa`, `burla`, plus 4 double-dot nulls & 1 dropped tail |
| Image 5 (3 cipher lines, held-out) | 46 | 3 | 6.52% | 2 (`cr- → g-`) | 5 | Restores `platicar ·`, `menester` |
| **Subtotal Images 3–5** | **1,194** | **62** | **5.19%** | **8** | **70** | Resolves 10/10 held-out unknowns (`10 → 0`) |
| **Full letter (Images 1–5)** | **2,075** | **113** | **5.45%** | **12 + 1 flag** | **126** | Systematic restoration of published `AGS D/00203` / Meister shapes (`cr- = cre`, `eo = ho`, `o7 = bo`, `7p = bu`, `8p = cu`, `o+ = ge`, `8- = ce`, `8o = co`, `nn = ñ`, `pl. = pla`, `3o = jo`, `3p = ju`, `qp = z`, `Up = yu`, double-dot nulls) |

Four clear-text corrections were also verified directly on the scans: Image 1 clear opening (`fragada` for `fragata`; `por su carta` for `por mi carta`; `xij` [12 July] in both lines 6 and 11 for `XIII`/`XIIII`; `xxv` certain without `?`; `Maximiano`; `por la de V.S.` for `por ser cierto V.S.`) and Image 5 clear closing (`de cambio` for `del cambio`; `XLV U v[escud]os` for `XLV [mil?]`; `aun q[ue] fuera muy mayor` for `a una que...`; `de mayor estado` for `de muy grandes estados`).



Each correction is addressed by image, line and sign position. [Images 1–2](collation_img1_2.tsv) · [Images 3–5](collation_img3_5.tsv)
