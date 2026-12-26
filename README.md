# The longitude of the 28 April 2025 fireball from lightning mapper data

**Zachary J. Lewis** | Independent researcher

[zachthinksmedia@gmail.com](mailto:zachthinksmedia@gmail.com) | December 2026

[Read the paper](patagonia-fireball-longitude.pdf) | [LaTeX source](patagonia-fireball-longitude.tex) | [Verifier](verify.py) | [Data](data/README.md)

## Result

NASA's public [fireball list](https://cneos.jpl.nasa.gov/fireballs/) places the
event of 28 April 2025, 15:01:15 UT, with an energy of 0.12 kt (kilotons of
TNT), at 45.1 S, 67.3 E, over the southern Indian Ocean. At that time the
lightning mapper on the weather satellite GOES-19, which cannot see the listed
position, recorded a flash of 0.46 s over Patagonia. The letter E in the list is
very probably an error for W.

| | Time (UT) | Position | Distance (km) |
|---|---|---|---:|
| Fireball list | 15:01:15 | 45.1 S, 67.3 E | 9061 |
| GOES-19, as recorded | 15:01:14.60 | 45.46 S, 67.19 W | 41 |
| GOES-19, corrected for altitude | 15:01:14.60 | 45.21 S, 67.26 W | 13 |

Distances are measured from 45.1 S, 67.3 W, the listed position with W in place
of E. The correction uses the listed altitude of 31.4 km.

For 107 other fireballs the same correction leaves a median distance of 8 km.
Cloud images rule out lightning. The flash is ordinary in length and brightness,
but peaks 0.40 s before the listed time, as early as in only 8 of 157 views of
other fireballs, which is unexplained. The flash was found in a search at
positions with N and S, E and W or both exchanged, in 419 views for 220 entries
of the list. It is the only one, where 0.0055 (very probably at most 0.014) are
expected by chance.

NASA's own
[list of fireballs seen by the lightning mappers](https://neo-bolide.ndc.nasa.gov/#/eventdetail/68142e608905d8d2a08bdc90)
has the flash over Patagonia, in a record that does not mention the other
position. Searches for a dust trail and for infrasound, which is sound below the
range of hearing, were inconclusive. One wave packet in Australia would fit the
listed position, but 26 packets of that day in the same band are stronger.

## Files

| File | Contents |
|---|---|
| [patagonia-fireball-longitude.pdf](patagonia-fireball-longitude.pdf), [patagonia-fireball-longitude.tex](patagonia-fireball-longitude.tex) | The paper and its source |
| [verify.py](verify.py), [verification.txt](verification.txt) | Program that recomputes the numbers in the paper, and its recorded output |
| [requirements.txt](requirements.txt) | The packages that the program needs |
| [data/](data/README.md) | Copies of the list, light recorded by the lightning mapper, cloud images and the tables of the searches, with sources and terms |
| [figures/](figures) | The figure of the paper |
| [SHA256SUMS](SHA256SUMS) | File hashes for this copy |

## Reading the argument

1. **Section 2.** The entry in three copies of the list, the flash in the files
   of GOES-19, and the record in NASA's list of fireballs seen by the lightning
   mappers.
2. **Section 3.** The position of the flash, its correction for altitude, and
   the test of this correction on other fireballs.
3. **Section 4.** Length, time and brightness of the flash compared with 157
   views of other fireballs.
4. **Section 5.** The search of positions with changed letters and the chance of
   a coincidence.
5. **Sections 6 and 7.** Lightning, sunlight and sensor faults, the searches for
   dust and infrasound, and what the data leave open.

## Reproduction

Run the following with Python 3.9 or later.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -I -B verify.py
```

The program checks 46 statements of the paper against the files in `data/` and
takes a few seconds. The expected output is in
[verification.txt](verification.txt). With the option `--figures` the program
also redraws the figure. To rebuild the PDF, use Tectonic or two passes of
pdfLaTeX.

```sh
tectonic patagonia-fireball-longitude.tex
```

## Status and disclosure

This is an unrefereed preprint and has not undergone human peer review. The
verifier covers the arithmetic and the stated comparisons. It does not vouch for
the source data. Section 8 of the paper lists what the verifier leaves out. The
original data of the U.S. Government sensors are not public and were not seen.

Zachary J. Lewis is the sole author. The author credits **Claude Opus 5.6** and
**Claude Fable 5.2** (Anthropic) as AI research assistants. AI tools helped find
the discrepancy, write the analysis code and prepare the manuscript.

The [MIT licence](LICENSE) covers the code and the text. The files in `data/`
keep the terms of their providers, given in [data/README.md](data/README.md).
