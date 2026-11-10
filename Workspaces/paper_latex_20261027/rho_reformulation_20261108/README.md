# Centered-SD density reformulation

2026-11-08. Adopted the approved full-source revision on top of commit 1e0336e without changing any unrelated manuscript content. The auxiliary variable is now rho_k = 1 - h^{-1} partial_x log(g_k/g_{k-1}). Section 3.2 derives the fields from the sum of the normalized bilinear equations and derives rho from their difference, making the source cancellation and conservation law explicit. Equation (49) uses the compact physical flux, and (50) fixes adjacent density averages; the lower density trace is still necessary to reconstruct individual values.

Synchronized density notation in the Lax representation, continuum limits, numerical formulation, moving-mesh equations and appendices. This is the affine change omega = h(1-rho); numerical data, figures and experiment code are untouched, and no experiments were rerun.

## Validation

- main.tex exactly matches the approved revision (SHA-256 recorded in validation.json).
- Full pdflatex build completed with two successful passes and no warnings: 41 pages.
- All 112 equation tags retain the baseline sequence. All 19 included figure PDF blobs match their baseline Git SHA. All 14 logical figures and 8 tables are preserved.
- verify_algebra.py checks ten symbolic identities, including both compact nonlinear fluxes, the adjacent density products, field reconstruction and source cancellation. All residuals are exactly zero.
- All 41 PDF pages were rendered as contact sheets; the changed derivation, Lax/continuum pages and appendices were reviewed at larger scale. The additional derivation increases the paper from 40 to 41 pages.
- HTML synchronization was checked against the approved source: section 3.2 and 44 other changed prose/math units match; all 112 labels, figures, tables, links, headings, styles and IDs are preserved. All 108 new KaTeX renders parsed successfully. Browser visual inspection was unavailable because the validation environment could not start a browser or reach the local preview, so no browser-level layout certification is claimed. See html_validation.json.

Outputs: pdf/dlw/main.tex, pdf/dlw/main.pdf and dlw-paper.html. Build auxiliaries, font caches and old snapshots are not part of this publication.
