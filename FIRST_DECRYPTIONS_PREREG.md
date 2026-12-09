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

## Amendment A2 (2026-12-08): candidate generation for non-shift ciphers (before any unsolved ad was attacked)

The v7 detector only finds Caesar and Atbash. For the other families, candidates come from `personals.scan_a2`, the union of two rules:
- **Column rule:** ads inside a detected PERSONAL heading column, with fuzzy English rate ≤ 0.4.
- **Block rule:** ad-sized blocks (6–120 tokens) where a non-English window covers ≥ 70% of tokens, with fuzzy rate ≤ 0.3.

Both rules apply a token-cleanliness filter: at most 10% mixed-case tokens and at most 30% one-letter tokens. The filter rejects garbled OCR.

**Disclosure.** These thresholds were chosen while checking the two known controls: the 1875-05-26 Caesar +1 ad (caught by the column rule) and the 1870-12-11 Caesar-7 ad (caught by the block rule). A2 affects only which ads reach the battery. Acceptance criteria 1–4 are unchanged.

**Validation findings recorded before any attack:**
- Playfair is not recoverable at personal-ad lengths. Synthetic recovery was 0/9 so far, and SA finds better-than-true wrong keys on 26 letters. Playfair results will therefore never be claimed.
- General mono recovery is about 68% on 8–30 word ads.

## Appendix B (2026-12-08): two small open items from the Schmeh lists (pre-registered before running)

**B1. Woodcock telegram (16 Oct 1916).**
- **Ciphertext** (Schmeh's transcription, Cipherbrain 2019-03-19): `CWFZF VEXPX FCWGY PNYBW LWREF WDLYW ACLZO PVWDH`.
- **Variant:** group 3 ending in V instead of Y (reader Thomas).
- **Attack:** keyword Playfair (`src/playfair_keyword.py`). Each keyword from the union of our 35k English list and cracklib-small is tried with row-wise and column-wise fill.
- **Claim condition:** a reading is claimed only if
  - its quadgram score beats the best keyword decryption of every one of 20 shuffled ciphertexts by ≥ 0.15 per letter, **and**
  - it is readable English that segments into words.

  A null result is reported as "no dictionary-keyword Playfair reading".

**B2. OSS China message (WWII).**
- **Ciphertext:** reader Matthew Brown's transcription (Cipherbrain 2022-10-19), 180 letters.
- **Attack:** battery family `poly` (Vigenère, Beaufort and Porta, periods 2–8) and `mono`.
- **Claim condition:** the same criteria 1–2 as for the ads.
- **Expectation:** a negative result, consistent with a one-time pad (IC 0.041).

## Amendment A3 (2026-12-08): second pre-screen route (added before any verification result was seen)

**Problem.** The known positive (1870-12-11) failed the pre-screen: word rate 0.25. Its flagged window includes trailing plain text, which dilutes the rate.

**Change.** Candidates now also pass through the frozen v7.1 shift-scan (sliding windows of 10 tokens). Its hits join the survivors and go through the same verification.

**Effect.** Candidate generation only. Criteria 1–4 are unchanged.

## Amendment A4 (2026-12-08): stricter screen after a table false positive (conservative change)

The only candidate to pass all 20 controls (Herald 1874-10-16, p. 10) was a shipping schedule: "Oct Oct … Liverpool … Bremen … Havre". A monoalphabetic key maps the repeated token to "the", and letter-shuffled controls destroy that repetition.

**Added:**
- **(a) Repetition filter.** Candidates are rejected when the distinct-word ratio (tokens of 3 or more letters) is below 0.5. All Clay cipher ads are ≥ 0.64; the false positive is 0.24.
- **(b) Ten extra controls.** These preserve repetition: letters are shuffled across distinct word types, so repeated words stay repeated. A claim must beat all 30 controls (20 + 10) on criteria 1–2.

This only makes acceptance harder. The 1874 item is recorded as a false positive.

## Amendment A5 (2026-12-09): identity readings excluded (conservative change)

The simple family includes shift 0, and the mono solver can approximate the identity key. So text that is already English (OCR'd plain text) could "verify".

**Change.** A candidate is now rejected if at least half its decrypted words equal the ciphertext words as printed.

This only makes acceptance harder. It was found in quick confirmation output, where 8 of 9 "solved" Herald hits were plain OCR text.
