# Appendix B results (pre-registered 2026-12-08)

## B1. Woodcock telegram (1916): NULL

- **Attack:** keyword Playfair with 61,767 dictionary keywords, row-wise and column-wise fill, tried on both group-3 readings.
- **Best keyword:** SHADOWY, scoring −6.44 per letter (Y reading) and −6.31 (V reading).
- **Controls:** the best keyword decryptions of 20 shuffled ciphertexts reach −6.01 and −5.99.
- **Margin:** the real ciphertext scores 0.43 and 0.31 *below* the controls. No reading.
- **STURDILY** (the readers' notebook keyword) applied to the telegram gives −8.3 to −8.8 per letter: gibberish in all three conventions.
- **Conclusion:** the telegram is not a dictionary-keyword Playfair under these conventions. Mixed or non-dictionary grids remain open, as Lasry noted for random grids.
- Files: `woodcock_Y.json`, `woodcock_V.json`.

## B2. OSS China message (WWII): NULL

- **Best reading:** general substitution, scoring −6.55 per letter, which is *below* the controls' −6.35.
- **Word rate:** 0.0. Periodic Vigenère, Beaufort and Porta at periods 2–8 give nothing.
- **Conclusion:** consistent with a one-time pad or key sheet.
- File: `oss_battery.json`.
