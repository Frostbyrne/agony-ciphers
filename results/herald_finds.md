# New York Herald finds (bulk-OCR scan, front pages)

## 1870-12-11, p.1, "PERSONAL" column: Caesar shift 7 (detector v7, also v7.1)

OCR as printed (batch dlc_juneberry_ver01, sn83030313/1870/12/11/ed-1/seq-1):

    TPUXPL.-TI.XA TL TVCKHP ZOTL W8HJL DA
    aoylx P. M. ura slhcl dhyk, dolu. A.

Each letter shifted back by 7 gives `MINQIE.-MB.QT ME MOVDAI SHME P8ACE WT threq I. F. nkt leave ward, when. T.`
After correcting the obvious OCR errors (X→U, I→E, C→V, K→D, J→E, D→H, y→v, k→r):

> **MINNIE.—MEET ME MONDAY SAME PLACE AT THREE P.M. IF NOT, LEAVE WORD WHEN. T.**

"P. M." is printed unenciphered.

**Status.** Detected automatically. It did **not** pass the pre-registered automatic confirmation: OCR damage held the fuzzy rate to 0.56, and it did not beat the shuffled controls by at least 0.20. The reading above is a manual reading, made by the AI model running this project, and we do not claim it as an automatic solution. We have not checked whether the ad appears in existing catalogues.

## Scan coverage

Five bulk-OCR batches (goldenglow, houseleek, juneberry, itchweed, fairymoss) gave 5,019 Herald front pages, mostly 1863–1875, with a sparse tail back to 1844.

| Detector | Candidates | Confirmed automatically | Genuine on manual reading |
|---|---|---|---|
| v7 | 2 | 0 | 1 (1870-12-11) |
| v7.1 | 4 | 0 | 1 (the same ad) |

The 1875-05-26 positive control is not on these pages: its batch has not been scanned.

## Access log (2026-12-07)

- Batch discovery for 1868–1870 returned only batches we had already scanned. These rotate by quarter: goldenglow covers Apr–Jun, itchweed Jul–Sep, juneberry Oct–Dec, and fairymoss Jan–Mar.
- From 1871 on, loc.gov search returned HTTP 503 even with queries 45 s apart.
- `/batches/<name>.json` returns HTTP 403, and the per-page `ocr.txt` endpoint refuses requests.
- We stopped at each refusal, as LoC asks. Herald coverage after 1875 is therefore pending until access allows.

## Evaluation under FIRST_DECRYPTIONS_PREREG.md (2026-12-08)

Input: the OCR ciphertext `TPUXPL TIXA TL TVCKHP ZOTL DA aoylx ura slhcl dhyk dolu A`.
- "P. M." is plain text and is left out.
- `TI.XA` is joined into one token.
- The digit-damaged token `W8HJL` is dropped.

Results (`results/verify_1870-12-11.json`):

| Criterion | Result | Detail |
|---|---|---|
| 1 | **Pass** | Caesar score −6.196 per letter, against −6.701 for the best of 20 shuffled controls |
| 2 | **Fail** | Exact English-word rate 0.333; the threshold is 0.6 |

The failure comes from OCR damage. Correcting the ciphertext with help from the decryption would be circular, and the page image was not available.

**Status: PROBABLE, not verified.** It is not listed as a verified first decryption.
