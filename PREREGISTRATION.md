# Pre-registration: agony-column cipher detector (frozen 2026-12-07, before any newspaper page was scanned)

These parameters were fixed on synthetic data only (`src/calibrate_detector.py`, `results/detector_calibration.json`).

## Detector parameters (`src/detector.py`)

| Parameter | Value | Meaning |
|---|---|---|
| Q_MIN | 0.70 | The page is analysed only if at least 70% of its tokens of 3 or more letters are English words. |
| W | 6 | Window size, in alphabetic tokens. |
| MAX_DICT | 1 | A window is opaque if at most 1 of its tokens of 3 or more letters is an English word. |
| MIN_LETTERS | 40 | Minimum segment length, in letters. |
| IC_MIN | 0.050 | Minimum index of coincidence. |
| LANG_MAX | -7.7319 | Maximum best per-character trigram log-probability over 9 languages. This is the 1st percentile of natural-language windows; synthetic substitution-cipher recall was 1.000. |
| Mean token length | 2.5–9 | |

## Confirmation ("solved") criterion, fixed in advance

A candidate counts as **solved** only if all three hold:
1. A monoalphabetic key from the solver (or a Caesar or reversal variant) produces a decryption in which at least 70% of the word tokens of 3 or more letters are English words.
2. Those words include at least 3 distinct ones.
3. The same key applied to 20 shuffled versions of the ciphertext never reaches that rate.

## Precision evaluation

From the first scan, a random sample of up to 100 detector hits is labelled by inspecting the text. Labels:
- **cipher**: deliberately enciphered message
- **code/abbreviation**: non-cipher private code
- **foreign/other language**
- **OCR garbage**
- **other**

Precision is the share labelled cipher (and also cipher + code). The labeller is the AI model running this project. This is disclosed, and the labelled sample is published for audit.

## Amendment v2 (2026-12-07, after a 5-page pilot and before any production scan)

The pilot (query "personal cipher", 1870–1880) produced 73 hits on 5 pages. All were OCR garbage, names and initials, or advertisement insertion codes. A bug let tokens containing digits or symbols through. The changes:
- Tokens must be letters with only leading or trailing punctuation.
- Segments with more than 20% single-letter tokens are rejected.
- Local OCR quality (English-word share in the 40 tokens on each side) must be at least 0.6.

The other parameters and the confirmation criterion are unchanged. The pilot hits are discarded.

## Amendment v3 (2026-12-07, after the v2 pilot re-test and before any production scan)

The v2 re-test (10 pilot pages, 119 hits) showed that the remaining false positives are OCR-garbled English. Calibrated on synthetic data only (`src/calibrate_v3.py`, `results/detector_calibration_v3.json`), one criterion is added:
- The unsorted L1 distance between the segment's letter distribution and English letter frequencies must exceed 0.7821.
- That is the 99th percentile for held-out English with 30% simulated OCR character noise.
- It keeps 96.5% of synthetic substitution-cipher windows and passes 0% of noised English at 10%, 20% and 30% noise.

The pilot hits are discarded.

## Amendment v4 (2026-12-07, before the production scan)

Q_MIN is lowered from 0.70 to 0.45. The first positive control (New York Herald, 26 May 1875, p.1; a Caesar +1 personal, found by the survey scanner) sits on a page with OCR quality 0.505, because Herald front pages are dense with advertisements, so the page was skipped. With 0.45 the control segment is detected, along with one false positive on the same page.

**Disclosure:** this change was tuned on that control. The control is therefore not independent evidence of recall. Segment-level guards (local OCR quality ≥ 0.6, the language filter, the letter-profile filter) and solver confirmation are unchanged.

## Amendment v5 (2026-12-07, before the production scan)

There is now a separate confirmation path for **simple keys**: Caesar shifts 0–25 and Atbash, forward and reversed, 54 keys in all.
- A decrypted word of 4 or more letters counts as English if it is within edit distance 1 of a dictionary word. This tolerates OCR damage.
- The candidate is solved if the fuzzy rate is at least 0.40, with at least 3 distinct words, and the best rate of the same 54 keys on each of 20 letter-shuffled controls stays below 0.20.
- The general monoalphabetic-solver path keeps the original strict criterion (exact words, 0.70).

**Disclosure:** tuned on the first positive control, whose Caesar +1 reading reached 0.47 exact because of OCR damage.

### v5.1 correction (same day, before the production scan)

Fuzzy matching inflates shuffled controls as well: 20 controls of the first positive control scored 0.20–0.40, against 0.73 for the true Caesar +1 reading. The simple-key criterion is therefore now:
- a fuzzy rate of at least 0.50 and at least 3 distinct words, **and**
- the real rate exceeding the maximum of the 20 shuffled-control rates (same 54 keys) by at least 0.20.

No further changes will be made before the production scan. Any later change will be reported together with its effect on the results.

## Version 7: shift-scan detector (2026-12-07; frozen before any bulk-batch scan)

**Why a new version.** Detectors v5.1 and v6 failed on real 1860s Herald OCR. v5.1 produced about 0.5 OCR-garbage hits per page. v6, which drops the OCR gates, produced about 21 hits per page. Both are unusable at scale. Clean text such as Clay's book had hidden this.

**Detector v7** (`src/shiftscan.py`) targets the dominant historical class, simple keys: Caesar 1–25 and Atbash, each forward and reversed.
- Windows of WIN = 10 alphabetic tokens.
- Only tokens of 4 or more letters count toward the English-word rate.
- A window is a hit if:
  - its printed rate is at most 0.25,
  - some key gives a rate of at least 0.60, and
  - that key yields at least 3 distinct English words.

**Calibration** (synthetic only; `src/grid_v7b.py`, `results/grid_v7b.json`):
- 0.000 false hits per page on 48 letter-shuffled real OCR pages
- 0.99 recall on 150 synthetic Caesar/Atbash messages of 8–30 words inserted into real OCR pages

**Confirmation.** Unchanged: the v5.1 simple-key criterion with 20 shuffled controls.

**Test sets.** Clay's book (independent) and the 1875-05-26 Herald control are evaluated after freezing.

## Amendment v7.1 (2026-12-07, after the first v7 bulk scan)

**What happened.** v7 scanned 5,019 Herald front pages (1844–1875) and confirmed nothing. v7 also misses the 1875-05-26 positive control: OCR damage holds the true Caesar +1 reading to an English-word rate of 0.50, below R_MIN = 0.60.

**Change.** v7.1 sets R_MIN = 0.50. Everything else is unchanged.
- In the synthetic grid (`results/grid_v7b.json`), WIN 10 / MINLEN 4 / R_MIN 0.5 also gives 0.000 false hits per shuffled page, with 0.99 recall.

**Disclosure.** This change was chosen after seeing the control, so the control is not independent evidence for v7.1. Both versions run side by side and are reported separately.
