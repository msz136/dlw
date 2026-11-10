# DLW cloud rho merge review

2026-11-10. Reviewed cloud commit `ae9b1d56ba416d4894c4628a64c1b27b9675cc72` against its base `1e0336e` and the later local manuscript. Local manuscript and handoff changes were saved in `f71aa7e` before starting an ordinary two-parent merge on `main`.

## Reviewed result

- The cloud's two physical fluxes are algebraically equivalent to the local squared-flux form, with the adjacent-average relation imposed. The lower density trace remains essential because the adjacent-sum operator has an alternating kernel.
- Adopted the cloud derivation from the normalized bilinear sum and difference, the density notation in the numerical presentation, and the consistent Lax, continuum and appendix changes.
- Preserved local introduction, Miwa/Gram exposition, abstract, numerical interpretation and conclusion. The conclusion's updated state variable is now rho, consistent with Section 4.
- Restored the explicit finite-lattice formula after the proof. Retained the local one-line physical-field definitions and equation wrapper. Removed an imperative proof sentence and clarified the lower-trace cross-reference.
- Section 4.1 explicitly identifies the existing stored variable omega = h(1-rho) and the scaled implicit field 4(1-rho). No numerical code, data, figures or 2HS files were changed, and no experiments were rerun. The two representations are algebraically equivalent; no claim of bitwise equality between separately rerun floating-point implementations is made.

## Verification

- The cloud's ten symbolic identities pass. Independent checks in `integration_checks.json` verify density evolution, the flux constant, affine Crank–Nicolson residual scaling, mapped moving-mesh rates and the finite-lattice explicit formula.
- `validation.json`: all 133 display equations match between HTML and TeX; all 112 equation tags retain their order. Abstract and all content preceding Section 3.2 are preserved. HTML figure/table structures and protected figure, 2HS and comparison-draft hashes are unchanged. Checked prose agrees after normalizing TeX punctuation.
- Two-pass PDF build: 41 pages, no warnings, overfull/underfull boxes or missing characters; no off-page text. Four full-document contact sheets and enlarged changed pages were visually inspected. Main system: p9; derivation: p10; explicit reconstruction and Lax: p11.
- `html_validation.json`: browser rendering has no math errors, missing images, document overflow or equation/tag overlaps at the inspected desktop width.
- Both branches' history entries were retained; the current handoff was updated without replacing the prior local slot. Unrelated local files and the pre-existing deletion of `pdf/int-dyn.zip` were left untouched. No push was performed.

Outputs: `../../../dlw-paper.html` and `../../../pdf/dlw/main.pdf`. Local pre-merge snapshots and conflict-resolution sources remain in this directory for recovery; they are not publication inputs.
