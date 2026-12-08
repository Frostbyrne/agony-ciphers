# Pre-registration: first decryptions of enciphered US newspaper personals

Frozen 2026-12-08, before any unsolved ad is attacked with the battery. The SHA-256 is recorded in `PREREGISTRATION.sha256`.

## Scope and prior work

- **Targets:** enciphered personal advertisements in US newspapers, from Chronicling America bulk OCR.
- **Excluded:** The *Times* and Clay (1881) ads. dbourdeau/cyphersolver is actively working them; we use them only as **validation** data.
- **DECODE:** transcriptions need a login, and cyphersolver has swept it.
- **Prior coverage checked:** before we publish, each claimed decryption is searched in cyphersolver and in our sources list (Clay; Palmer 2005; Dunin et al. 2024). Known items are reported as "independent re-solve", not "first decryption".

## Solver battery (`src/battery.py`)

| Family | Method |
|---|---|
| (a) Simple keys | Caesar 1–25 and Atbash, forward and reversed |
| (b) General monoalphabetic | Simulated annealing (`bin_subsolve`), English quadgrams |
| (c) Periodic polyalphabetic | `bin_polysa`: Vigenère, Beaufort and Porta, periods 2–8 |
| (d) Playfair | Simulated annealing (`bin_playfair_sa`), only when the text has an even length and no J |

The plaintext language is English for every family. US personals are overwhelmingly English; other languages are out of scope for this version, and this is disclosed.

## Validation (reported before any unsolved result)

- **(V1) Real ads:** Clay ads with known readings. These are the simple-key ads solved by v7 and the "Fanny" reciprocal series (key published in cyphersolver #1403). The recovery rate is reported per family.
- **(V2) Synthetic ads:** 200 messages of 8–30 words from held-out English (Gutenberg pg205), enciphered by every family, with random keys and periods 2–8. Recovery is reported per family and length.
- **Recovery** means at least 80% of plaintext words are correct.

## Acceptance criteria for a claimed decryption (all must pass)

1. **Shuffled control.** The battery's best quadgram score per letter on the real ciphertext beats all 20 letter-shuffled versions (same word lengths, same family set) by at least 0.15 nats per letter.
2. **Wrong-language control.** The decryption's English word rate (tokens of 3 or more letters, exact dictionary match) must be at least 0.6, *and* at least 0.3 above the best rate any family reaches on the shuffled controls.
3. **Blind second solver.** A separate agent, given only the ciphertext and the cipher family (no key, no plaintext), recovers the same key or plaintext using an independent implementation. Its result is logged verbatim.
4. **Context.** The reading is coherent English and consistent with the ad's date, column and paper. This is judged by the AI model running the project; it is published with the OCR text so readers can audit it.

## Reporting

Each verified solve gets:
- ciphertext as OCR'd, and as corrected (corrections listed)
- family and key
- plaintext
- citation: paper, date, page, LCCN and Chronicling America URL
- confidence, and which criteria passed

Candidates that fail any criterion are listed separately as "probable" or "rejected". If none pass, we say so.

**Already known before freezing:** the Herald 11 Dec 1870 Caesar-7 ad. It was found by detector v7 and fails the old v5.1 auto-confirmation, so it is evaluated under these criteria like any other candidate.

## Amendment A1 (2026-12-08, before any unsolved ad was attacked)

**Problem found in smoke tests.** On a 50-letter Caesar ad, the general monoalphabetic solver over-fits. It finds a garbage key scoring −4.26 per letter, better than the true reading's −4.38.

**Clarifications:**
- **Selection.** The battery's answer is the family result with the highest English-word rate; ties are broken by score.
- **Criterion 1.** It is evaluated **within the claimed family**: that family's score on the real text must beat that family's best on each of the 20 shuffled controls by at least 0.15.
- **Criterion 2.** Unchanged. It uses the best word rate of *any* family on each control.

The mono solver was also replaced: `bin_subsolve`, a hill-climber that failed on easy 52-letter texts, is now `bin_monosa`, using simulated annealing. Validation below uses the final battery.
