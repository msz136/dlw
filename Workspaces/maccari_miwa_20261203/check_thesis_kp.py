"""Exact check of the thesis Gram bridge and its symmetric Miwa sampling."""

from functools import cache

from sympy import I, Matrix, Rational, diff, exp, eye, simplify, symbols


X, T, Y = symbols("x T Y", real=True)
ORIGIN = {X: 0, T: 0, Y: 0}
EPSILON = Rational(2)
HALF_STEP = EPSILON / 2


def gram_jets(spectrum, site, layer, *, discrete):
    """Use the local conjugate reduction with real, paired spectral data."""
    if discrete:
        space = [(1 + HALF_STEP * p) / (1 - HALF_STEP * p) for p in spectrum]
        time = [p**2 / (1 - HALF_STEP**2 * p**2) for p in spectrum]
        aux = [(1 / p + HALF_STEP**2 * p) / 2 for p in spectrum]
    else:
        space = [1 for _ in spectrum]
        time = [p**2 for p in spectrum]
        aux = [1 / (2 * p) for p in spectrum]

    size = len(spectrum)

    def entry(i, j):
        p, q = spectrum[i], spectrum[j]
        phase = I * (time[i] - time[j]) * T + (aux[i] + aux[j]) * Y
        if not discrete:
            phase += (p + q) * X
        return (-p / q) ** layer * (space[i] * space[j]) ** site * exp(phase) / (p + q)

    tau = (eye(size) + Matrix(size, size, entry)).det(method="berkowitz")
    return tuple(
        simplify(value.subs(ORIGIN))
        for value in (tau, diff(tau, T), diff(tau, Y), diff(tau, X), diff(tau, X, 2), diff(tau, X, Y))
    )


def residuals(spectrum, *, discrete):
    @cache
    def at(site, layer):
        return gram_jets(spectrum, site, layer, discrete=discrete)

    f, ft, fy, fx, fxx, fxy = at(0, 0)
    g, gt, _, gx, gxx, _ = at(0, 1)
    h = at(0, -1)[0]
    short = I * (gt * f - g * ft)

    if discrete:
        fp, _, fpy, *_ = at(1, 0)
        fm = at(-1, 0)[0]
        gp, gm = at(1, 1)[0], at(-1, 1)[0]
        hp = at(1, -1)[0]
        short += (gp * fm + gm * fp - 2 * g * f) / EPSILON**2
        # The common gauge exp(-n * EPSILON * Y / 2) adds the background term.
        long = 4 * (fpy * f - fp * fy) / EPSILON + gp * h + g * hp - 2 * fp * f
    else:
        short += gxx * f - 2 * gx * fx + g * fxx
        long = 2 * (f * fxy - fx * fy) - f**2 + g * h

    return simplify(short), simplify(long)


if __name__ == "__main__":
    spectrum = (Rational(1, 3), Rational(1, 2))
    assert residuals(spectrum, discrete=False) == (0, 0)
    assert residuals(spectrum[:1], discrete=True) == (0, 0)
    finite = residuals(spectrum, discrete=True)
    assert finite == (Rational(1, 2), 12)
    print("Continuous Gram bridge: both residuals are zero.")
    print("Symmetric Miwa sampling: both residues vanish at rank one.")
    print(f"At rank two: (32a) residual {finite[0]}, (32b) residual {finite[1]}.")
