---
title: "First decryptions of enciphered newspaper personals: pre-registered search, New York Herald 1844–1875"
---

# First decryptions: results

Pre-registration: [`FIRST_DECRYPTIONS_PREREG.md`](../FIRST_DECRYPTIONS_PREREG.md), with amendments A1–A3 and appendix B. Hashes are in `PREREGISTRATION.sha256`.

## Verified first decryptions

**None.** No candidate passed all four pre-registered criteria.

## Probable (fails at least one criterion)

| Paper, date, page | Ciphertext (OCR) | Key | Reading | Why not verified |
|---|---|---|---|---|
| *New York Herald*, 11 Dec 1870, p. 1, PERSONAL column ([LCCN sn83030313](https://chroniclingamerica.loc.gov/lccn/sn83030313/1870-12-11/ed-1/seq-1/)) | `TPUXPL.-TI.XA TL TVCKHP ZOTL W8HJL DA aoylx P. M. ura slhcl dhyk, dolu. A.` | Caesar, shift 7 | MINNIE.—MEET ME MONDAY SAME PLACE AT THREE P.M. IF NOT, LEAVE WORD WHEN. T. | Criterion 1 passes. Criterion 2 fails (exact English rate 0.33) because of OCR damage, and the page image was not accessible. |

| *New York Herald*, 26 May 1875, p. 1, PERSONAL column | `UCF KPOFT BSF OPtJ JO ZPV xpvme tffnf botxfs ulspvhl …` | Caesar, shift 1 | "… the [?] are now in you would seem answer through …" (partial) | Already known; it was our first positive control. The all-page scan found it again independently. Criterion 2 fails (0.50) because of OCR damage. |

We have not found the 1870 ad in the catalogues we checked. Those catalogues cover the *Times* and *Figaro*, not the *Herald*.

## Search and funnel (Herald, every page of 5 Chronicling America bulk batches)

| Stage | Count |
|---|---|
| Pages scanned (1844–1875, mostly 1863–1875) | 49,299 |
| Candidate ads (rule A2) | 19,476 |
| Survivors of the cheap pre-screen (plus the A3 shift route) | 139 + 2 |
| Real-text word rate below 0.6 | 104 |
| Rejected by a shuffled control | 34 |
| Passed all 20 controls | 1: a shipping schedule, a **false positive**, now also rejected by the A4 repetition filter |

**The one control-passing candidate** (1874-10-16, p. 10) is a shipping schedule: "Oct Oct … Liverpool … Bremen … Havre". A mono key maps the repeated three-letter token to "the", and letter shuffling destroys the repetition. So controls that keep word lengths are weak against repetitive tables. We report this weakness openly. Criterion 4 (context) rejects the reading.

## Measured recall by cipher type (end to end, real Herald OCR pages, 3% simulated OCR noise)

| Route | Simple (Caesar/Atbash) | General monoalphabetic | Vigenère/Beaufort/Porta |
|---|---|---|---|
| A2 candidate rule → pre-screen → verification (`results/recall_pipeline.json`, 12 per family) | 2/12 | 1/12 | 1/12 |
| v7.1 shift-scan → verification with 30 controls (`results/recall_shift_e2e.json`) | **11/12 (92%)** | 0 (not designed for it) | 0 |

**What this means:**
- For **simple-key ciphers**, the dominant historical class (22 of Clay's 30), the shift route is a real search. Its first *Herald* pass covered only front pages; the all-page shift scan is below.
- For **general substitution and periodic ciphers**, recall is **low (about 8%)**. Most are discarded by the cheap garbled-OCR filters, and running the solvers on every flagged window (about 10 per page) exceeds our shared compute. A null result for these types means little.
- A letter-profile filter was tried and does not separate ciphers from flagged OCR garbage.

## Battery validation (before any unsolved item was attacked)

| Set | Recovered (≥ 80% of words) |
|---|---|
| Clay (1881) *Times* ads with known readings | 28/30, including an independent re-solve of the "Fanny" reciprocal series (Clay Nos. 466–753) |
| Synthetic Caesar/Atbash, 8–30 words | 40/40 |
| Synthetic Vigenère, period 2–8 | 40/40 |
| Synthetic general monoalphabetic | 27/40 |
| Synthetic Playfair | 0/40, so Playfair is never claimed |

## Herald, all pages, simple-key route (v7.1 shift-scan, 10 bulk batches, 1844–1879)

**Coverage: complete.** All pages of the 10 bulk batches, 74,263 Herald pages from 1844 to 1879, were scanned.

The first pass reached 64,860 pages; five batches hit the job budget. Those five were re-run in halves (`results/herald_shards/`), and the two halves that ran short again were re-run in quarters (`results/herald_q/`). Every shard finished.

The re-runs added 1 new hit, which fails criterion 2.

**Result.**
- 44 distinct shift hits in all.
- The quick check marked 9 "solved", but 8 of those were plain English OCR that passed via the identity key. Amendment A5 now excludes identity readings.
- Under strict verification (30 controls, repetition filter, A5): **0 verified**.
- Both real ciphers present (1870-12-11 and 1875-05-26) were detected and remain *probable*, failing criterion 2 only because of OCR damage.

## Papers Past (New Zealand) via the DigitalNZ API

**Access.**
- The Papers Past website sits behind a bot-protection challenge (Incapsula), so we did not access it.
- The DigitalNZ API needs no key (shared limit: 10,000 calls a day) and returns article full text, marked "No known copyright restrictions".
- We fetched at most 1 call every 2 seconds. The API returned HTTP 403 partway through 1882, and we stopped there.

**Harvest.** 68,368 advertisement-column records matching "advertisements personal", 1860–1881 (partial 1882).

**Result.**
- The shift route found **0** simple-key ciphers in 57,586 records with a flagged non-English window.
- As a check, 40 planted lowercase Caesar messages in the same records were all detected (40/40).
- Coverage limits: only records matching the query, and only the first 1,200 characters of each column.

## Other items (appendix B; pre-registered nulls)

- **Woodcock telegram, 1916.** No reading from 61,767 dictionary-keyword Playfair grids. The real text scores 0.31–0.43 per letter *below* the shuffled controls. The keyword readers proposed, STURDILY, gives gibberish.
- **OSS China message, WWII.** No monoalphabetic or periodic (Vigenère, Beaufort, Porta, periods 2–8) reading. This is consistent with a one-time pad.

## What this means

Detected cipher personals were very rare in the *Herald* of 1844–1875: about 1 per 50,000 pages. The pipeline's recall on real, OCR-damaged ads is limited, though:
- One of the two known positives reaches the solver only through the shift route, and its OCR damage blocks verification.
- The page-level API was throttled or refused, so ads could not be checked against page images.

Read this result as "none found at this recall", not "none exist".

## Survey of other pools (2026-12-08)

- **Crowded.** *Times*/Clay, *Le Figaro*, HCPortal postcards, DECODE and most of Schmeh's Top-50 are being worked by others (dbourdeau/cyphersolver; the HCPortal AI register).
- **Open and uninventoried.** The *Herald* after 1875, and New Zealand's Papers Past.

*Prepared with AI assistance (Claude). The readings and the context judgement (criterion 4) are the model's; all inputs are published for audit.*

## Follow-up (2026-12-10): stronger solver re-screen

[personals-solver v1.0.0](https://github.com/Frostbyrne/personals-solver) was built to fix the low general-substitution and Vigenère recall above:
- a period-newspaper language model, word scoring that tolerates OCR errors, and parallel tempering;
- **test key recovery: 279/300 (93%)** on held-out synthetic Herald ads, with up to 6% OCR noise.

It re-screened **68,031** candidates: Herald 1844–1879 and Papers Past 1860–1881. Of 610 survivors, 4 passed both control criteria. All 4 were false positives (OCR-garbled English solved by near-identity keys, and one repetitive table).

**Verified new decryptions: still 0.** The remaining recall limit is candidate generation on damaged OCR, not the solver.
