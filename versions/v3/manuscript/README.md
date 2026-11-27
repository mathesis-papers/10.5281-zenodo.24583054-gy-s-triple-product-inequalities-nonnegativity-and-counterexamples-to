# Gy's coefficient log-concavity question

This package contains the note **Gy's triple-product inequalities:
nonnegativity and counterexamples to coefficient log-concavity**, by Haobo Ma and Wenlin Zhang,
dated 26 November 2026.

## Mathematical coverage

The source question is the unnumbered arbitrary-input coefficient
log-concavity question in René Gy, *On Certain Products of Three Stirling
Numbers*, Integers 26 (2026), A108, Section 5, printed page 16.
The two differences are defined on page 15.

- For every real `a > 0`, real `t >= 0`, and integer `j >= 1`, the inputs
  `x_k = (k+a)(1+q+t*q^2)` are strongly q-log-concave.
- At `(n,p,j) = (j+2,j+1,j)`, both differences equal
  `j*(j+1)^2*(j+2)*(2*a+j+2)*(4*a+j+3)/48 * (1+q+t*q^2)^4`.
- Their coefficients are log-concave exactly when `0 <= t <= 5/2`.
- At `(a,t,j) = (1,3,1)`, both first coefficient determinants are `-200`.
- For every `a > 0`, `epsilon > 0`, and `t >= 5/2`, the inputs
  `x_k = (k+a)(1+q+t*q^2)+epsilon` are pairwise coprime and strongly
  q-log-concave. Both differences fail coefficient log-concavity for every
  `j >= 1` at the same adjacent indices, including at `t = 5/2`.
- Corollary 4 applies Gy's stated implication from Conjecture 4.1 to
  Conjecture 5.1 (Integers 26, A108, Section 5, p. 15), making the
  nonnegative-coefficient hypothesis explicit. Gy proves Conjecture 4.1
  in Theorem 1.2 (DOI `10.5281/zenodo.22960306`). The corollary gives
  the ordinary (Conjecture 5.2) and type B q-Stirling specializations.

The general identity for the two differences and the full threshold have
written proofs in `note.tex`. The declaration
`D5.S3.Arith.PolynomialValues.GyC51Settlement.result` proves the negation
of the universal conjunction using the elementary counterexample. The
same file contains auxiliary lemmas for the elementary affine family:

https://github.com/the-omega-institute/trureturing/blob/b40e9bda5e0bbf3faa1874047f612e763c63a2b7/D5/S3/Arith/PolynomialValues/GyC51Settlement.lean

## Build the PDF

Use Tectonic 0.17.0:

```sh
tectonic note.tex
```

Alternatively, use a LaTeX installation with Latin Modern, AMS packages,
geometry, hyperref and xurl:

```sh
pdflatex -interaction=nonstopmode -halt-on-error note.tex
pdflatex -interaction=nonstopmode -halt-on-error note.tex
```

The bibliography is included in the main source, so BibTeX is unnecessary.

## Exact calculations

Python 3.10 or later is sufficient; the checker uses the standard library.

```sh
python3 verify.py --output recalculated.json
python3 -c 'import json; assert json.load(open("recalculated.json")) == json.load(open("verification.json"))'
```

The checker expands the affine scale identities, all nine coefficients,
and all seven interior determinants symbolically over the rationals.
It also evaluates the elementary and complete homogeneous sums directly
for 384 rational parameter triples and checks 5,544 input index pairs.
It also checks factorization and first-determinant failure in 576 cases
of the coprime family.
For both q-Stirling specializations, it checks nonnegativity directly
for every `1 <= j <= p <= n <= 6`.
The precise finite domain is in `verification.json`. These finite tests
are separate from the all-parameter written proof.

The journal source is available at
https://math.colgate.edu/~integers/aa108/aa108.pdf,
DOI https://doi.org/10.5281/zenodo.22082106.

## Files and licence

`note.tex` is the main source; `note.pdf` is its rendered form when supplied
alongside the source archive. `verify.py` and `verification.json` contain
the exact calculations. `metadata.json` supplies the authors, scientific
scope and licence. `MANIFEST.json` records the source archive's other
members by path, byte count and SHA-256.

Copyright 2026 Haobo Ma and Wenlin Zhang. Licensed under Creative Commons
Attribution 4.0 International (CC BY 4.0), identifier `cc-by-4.0`.
