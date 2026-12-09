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

We have not found this ad in the catalogues we checked. Those catalogues cover the *Times* and *Figaro*, not the *Herald*.

## Search and funnel (Herald, every page of 5 Chronicling America bulk batches)

| Stage | Count |
|---|---|
| Pages scanned (1844–1875, mostly 1863–1875) | 49,299 |
| Candidate ads (rule A2) | 19,476 |
| Survivors of the cheap pre-screen (plus the A3 shift route) | 139 + 2 |
| Real-text word rate below 0.6 | 104 |
| Rejected by a shuffled control | 34 |
| Passed all 20 controls | 1, rejected on criterion 4 (see below) |

**The one control-passing candidate** (1874-10-16, p. 10) is a commodity price table: "Oct Oct Oct …". A mono key maps the repeated three-letter token to "the", and letter shuffling destroys the repetition. So controls that keep word lengths are weak against repetitive tables. We report this weakness openly. Criterion 4 (context) rejects the reading.

## Battery validation (before any unsolved item was attacked)

| Set | Recovered (≥ 80% of words) |
|---|---|
| Clay (1881) *Times* ads with known readings | 28/30, including an independent re-solve of the "Fanny" reciprocal series (Clay Nos. 466–753) |
| Synthetic Caesar/Atbash, 8–30 words | 40/40 |
| Synthetic Vigenère, period 2–8 | 40/40 |
| Synthetic general monoalphabetic | 27/40 |
| Synthetic Playfair | 0/40, so Playfair is never claimed |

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
