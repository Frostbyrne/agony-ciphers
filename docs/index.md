---
title: "Mining digitized newspapers for Victorian cipher personals: a pre-registered detector, calibrated solvers, and an honest recall test"
---

# Mining newspapers for agony-column ciphers

Code, pre-registration and results: <https://github.com/Frostbyrne/agony-ciphers>

## Why this matters

Victorian and Edwardian newspapers printed thousands of enciphered personal messages. Lovers, families and fugitives used them to talk in public. Every known collection was built **by hand**: Clay 1881; Palmer (Gaffney) 2005, about 1,000 British ads; Dunin, Müller and Schmeh 2024, 3,743 Figaro ads. We found **no prior automated mining** of newspaper OCR for cipher ads, and no systematic survey of US personals such as the *New York Herald*'s front-page "PERSONAL" column (1866 onwards).

## Pipeline

1. **Detector** (`src/detector.py`; pre-registered, with every amendment logged and hashed in `PREREGISTRATION.md`). A segment is flagged when all of these hold:
   - it is a run of alphabetic tokens that are not English words
   - its language-like IC is consistent with a monoalphabetic cipher
   - it scores low under letter-trigram models of 9 languages
   - its unsorted letter profile is far from English. This rejects OCR-garbled English, which keeps the English profile.
2. **Confirmation** (`src/confirm.py`; criterion fixed in advance). A candidate counts as solved only if one of two paths succeeds:
   - **Simple keys:** a Caesar or Atbash key, forward or reversed (54 keys), turns at least half the words into (OCR-tolerant) English, and beats all 20 letter-shuffled controls by at least 0.20.
   - **General substitution:** a general monoalphabetic key reaches 70% exact English words and beats 20 shuffled controls.
3. **Sources.** Chronicling America, via its **bulk OCR** files processed on GitHub Actions.
   - The page-level loc.gov API throttled us (HTTP 503) even under its published limits. We therefore stopped using it, as its documentation advises, and did not try to work around it.

## Independent recall test: Clay, *The Agony Column of the Times 1800–1870*

Clay's book (Gutenberg #54658; 1,768 ads) is a test set never used for tuning. Her preface names 30 enciphered ads, which serve as ground truth.

| Detector | Recall on Clay's 30 | Detected ads | Detected ads solved |
|---|---|---|---|
| **v5.1 (pre-registered, frozen)** | **4/30 (13%)** | 6 | 5 |
| v6 (exploratory: no OCR-quality gates, dash-splitting) | 9/30 (30%) | 19 | 17 |

**Why recall is low.** Cipher ads come in **clusters**: Clay's "ONE", "W. W. S." and "Frankenstein" series. The OCR-quality guards designed against garbled text also reject pages and neighbourhoods full of ciphers. Removing them in v6 more than doubles recall. The remaining misses are classes the pipeline does not attempt: polyalphabetic ciphers (Frankenstein), number codes, letters run together, and ads under 40 letters.

**Precision is high where it matters.** Every detected ad that is a simple-key cipher was solved automatically. That includes ads *not* named in Clay's preface: Caesar-5 #425, the Atbash series #463–#483, and Caesar #1455. Some of these may appear in Palmer's (2005) catalogue, so we call them automatic solutions, not discoveries.

Ads detected and solved by v6:

| Clay No. | In preface list? | Key | Solved | Ciphertext (start) | Decryption (start) |
|---|---|---|---|---|---|
| #236 | no (new vs. preface) | caesar0 | ✗ | `Emlhg July (to Fmlih hipo). E pqig Sepr. nhkp Octr` | *emlhg july to fmlih hipo e pqig sepr nhkp octr fatty fhknom lpgh mlgk * |
| #425 | no (new vs. preface) | caesar5 | ✓ | `soon. Ed. CENERENTOLA. Zsyng rd mjfwy nx xnhp mfaj` | *njji zy xzizmziojgv untib my heart is sick have i tried to frame an ex* |
| #463 | no (new vs. preface) | atbash | ✓ | `figures nb wziormt blfi nfxs ximhloow nv kivkzirmt` | *urtfivh my darling your much crnsolld me preparing to follow my mother* |
| #464 | no (new vs. preface) | atbash | ✓ | `figures nb wziormt blfi nfxs ximhloow nv kivkzirmt` | *urtfivh my darling your much crnsolld me preparing to follow my mother* |
| #474 | no (new vs. preface) | atbash | ✓ | `restrictions. NB wziormtz Mvvw rhzb sld wvortsgvw ` | *ivhgirxgrlmh my darlinga need isay how delighted iwas to receive your * |
| #481 | no (new vs. preface) | atbash | ✓ | `assi? TO A. Nb wzivrmt Z. R. znhfwwvmob xzoovw glo` | *zhhr gl z my dareing a i amsuddenly called tolondrn pray write immedia* |
| #482 | no (new vs. preface) | atbash | ✓ | `assi? TO A. Nb wzivrmt Z. R. znhfwwvmob xzoovw glo` | *zhhr gl z my dareing a i amsuddenly called tolondrn pray write immedia* |
| #483 | no (new vs. preface) | atbash | ✓ | `assi? TO A. Nb wzivrmt Z. R. znhfwwvmob xzoovw glo` | *zhhr gl z my dareing a i amsuddenly called tolondrn pray write immedia* |
| #539 | no (new vs. preface) | mono_solver | ✗ | `zusus klhxlyz bhf yzbi yhfl gu fhxdy eugn zbfi xif` | *harar ysoisth eon thed tons la noict ualw hend idnundsi nstan shenst w* |
| #1247 | yes | caesar11 | ✓ | `Tuesday. W. W. S. Zy epfdlj I dpye wpeepc ez mjcyp` | *ijthspn l l h on teusay x sent letter to byrne for you may x speak ful* |
| #1454 | yes | caesar1 | ✓ | `as shame. TO A. C. Cpof up gistu kpjou ublfo pvu z` | *zr rgzld sn z b bone to fhrst joint taken out yesterday chloroform reg* |
| #1455 | no (new vs. preface) | caesar1 | ✓ | `as shame. TO A. C. Cpof up gistu kpjou ublfo pvu z` | *zr rgzld sn z b bone to fhrst joint taken out yesterday chloroform reg* |
| #1680 | yes | caesar1 | ✓ | `photos. B. ONE. wfsz tpssz zpv izwf cffo tp jmm ti` | *ognsnr a nmd very sorry you hyve been so ill shyll be glyd to heyr you* |
| #1681 | yes | caesar1 | ✓ | `photos. B. ONE. wfsz tpssz zpv izwf cffo tp jmm ti` | *ognsnr a nmd very sorry you hyve been so ill shyll be glyd to heyr you* |
| #1696 | yes | caesar25 | ✓ | `ONE. vntkc xnt khjd sn ldds mnv hmrsdzc ne shld mz` | *pof would you like to meet now instead of time named i fear i shall no* |
| #1697 | yes | caesar25 | ✓ | `ONE. vntkc xnt khjd sn ldds mnv hmrsdzc ne shld mz` | *pof would you like to meet now instead of time named i fear i shall no* |
| #1698 | yes | caesar25 | ✓ | `ONE. vntkc xnt khjd sn ldds mnv hmrsdzc ne shld mz` | *pof would you like to meet now instead of time named i fear i shall no* |
| #1762 | yes | caesar2 | ✓ | `no matter. FCTNKPT. cnh,. K. yknn. dg. ev. vfg. It` | *lm kyrrcp darlinr alf i will be ct tde great western dotel at six on w* |
| #1767 | yes | caesar2 | ✓ | `to ye. Loyal je serai durant ma vie. FCTNKPTCNH. U` | *rm wc jmwyj hc qcpyg bspylr ky tgc darlinralf sorrw wou are ill senr a* |

## New York Herald front pages, 1863–1875 (5,019 pages)

The pre-registered v5.1 detector, which reaches low recall on Clay's clean text, was unusable on real Herald OCR. It flagged about 0.5 OCR-garbage segments per page, and v6 flagged about 21.

We therefore froze **v7**, a shift-scan detector. It looks for windows of 10 tokens that are not English as printed but become English under some Caesar or Atbash key.
- **Synthetic calibration:** 0 false hits per letter-shuffled page and 99% recall.
- **Clay:** 82% recall on simple-key ads.

v7 missed our one real-OCR positive control: OCR damage held the true reading to an English-word rate of 0.50. So we also report **v7.1** (threshold 0.50), which was tuned on that control.

**Result:** 2 candidates (v7) and 4 (v7.1) from 5,019 front pages. None passed automatic confirmation. One is a genuine Caesar-7 personal (11 Dec 1870):
*"MINNIE.—MEET ME MONDAY SAME PLACE AT THREE P.M. IF NOT, LEAVE WORD WHEN. T."* Details: `results/herald_finds.md`.

The low yield reflects two things: real enciphered personals were rare in these years, and OCR damage limits recall. We cannot yet separate the two.

## Limitations

- **Coverage.** The detector targets monoalphabetic, word-divided ciphers. Polyalphabetic ciphers, codes and number substitutions need other tools.
- **OCR quality.** OCR damage makes some ciphertexts unsolvable.
- **Labelling.** The precision sample was labelled by the AI model running this project; the labels are published for audit.
- **Amendments.** Pre-registration amendments v2–v5.1 were made after pilot data and one positive control, and are disclosed with their effects.

*Prepared with AI assistance (Claude). Corrections welcome via issues.*
