"""Exact checks of the B-Toda and Cauchy Miwa steps on one Pfaffian."""

from functools import cache
from itertools import combinations
from math import prod
from pathlib import Path
import sys

from sympy import QQ, QQ_I

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_fay import I, ONE, ZERO, conjugate, pfaffian, published_pair


def pf(matrix):
    return pfaffian(matrix, [[(ZERO, ZERO)] * len(matrix) for row in matrix])[0]


def b_toda_step(h, r):
    return (ONE - h / r) / (ONE - h * r)


def verify(lattice, sources, amplitudes, epsilon, n, h, k):
    count = len(lattice)
    modes = count // 2
    size = 2 * count
    normalization = (-1) ** modes

    @cache
    def state(site, times=(), transverse=()):
        phi = [
            amplitude * r**site * prod(b_toda_step(step, r) for step in times)
            for r, amplitude in zip(lattice, amplitudes)
        ]
        psi = [
            prod(ONE / (ONE - step * p) for step in transverse)
            if j < modes else prod(ONE + step * p for step in transverse)
            for j, p in enumerate(sources)
        ]
        matrix = [[ZERO] * size for _ in range(size)]
        for j in range(count):
            matrix[j][count + j], matrix[count + j][j] = ONE, -ONE
        for i, j in combinations(range(count), 2):
            ri, rj = lattice[i], lattice[j]
            entry = (ri - rj) * phi[i] * phi[j] / (ri * rj - ONE)
            matrix[i][j], matrix[j][i] = entry, -entry
            if i < modes <= j:
                entry = -psi[i] * psi[j] / (sources[i] + sources[j])
                matrix[count + i][count + j] = entry
                matrix[count + j][count + i] = -entry
        d = phi + [ZERO] * count
        beta = [ZERO] * count + [-p if j < modes else ZERO for j, p in enumerate(psi)]
        gamma = [ZERO] * count + [-p if j >= modes else ZERO for j, p in enumerate(psi)]
        return matrix, d, beta, gamma

    @cache
    def values(site, times=(), transverse=()):
        matrix, d, beta, gamma = state(site, times, transverse)

        def with_border(border):
            return pf([
                [ZERO, ZERO, *d],
                [ZERO, ZERO, *border],
                *[[-di, -bi, *row] for di, bi, row in zip(d, border, matrix)],
            ])

        return tuple(normalization * value for value in
                     (pf(matrix), with_border(beta), with_border(gamma)))

    matrix, d, beta, gamma = state(n)
    hot, d_hot, _, _ = state(n, (h,))
    cross, _, beta_cross, _ = state(n, transverse=(k,))
    _, x, _, _ = state(n + 1, (h,))
    _, y, _, _ = state(n - 1)
    assert d_hot == [di + h * (xi - yi) for di, xi, yi in zip(d, x, y)]
    for i, j in combinations(range(size), 2):
        assert hot[i][j] - matrix[i][j] == h * (x[i] * y[j] - y[i] * x[j])
        assert cross[i][j] - matrix[i][j] == -k * (
            beta_cross[i] * gamma[j] - gamma[i] * beta_cross[j]
        )

    for transverse in ((), (k,)):
        f, g, adjoint = values(n, (), transverse)
        fh, gh, adjoint_h = values(n, (h,), transverse)
        fm, gm, adjoint_m = values(n - 1, (), transverse)
        fph, gph, adjoint_ph = values(n + 1, (h,), transverse)
        assert gh * f - g * fh == h * (gph * fm - gm * fph)
        assert adjoint_h * f - adjoint * fh == h * (adjoint_ph * fm - adjoint_m * fph)

    for times in ((), (h,)):
        f, _, adjoint = values(n, times)
        fp, _, adjoint_p = values(n + 1, times)
        fk, gk, _ = values(n, times, (k,))
        fpk, gpk, _ = values(n + 1, times, (k,))
        assert fpk * f - fp * fk == k * (gpk * adjoint - gk * adjoint_p)

    # Equation (4.15) of Prokofev–Zabrodin after removing its Gaussian vacuum.
    b = QQ_I(QQ(1, 7))

    def ft(site, *times):
        return values(site, tuple(times), (k,))[0]

    lhs = (ONE - h * b) * (
        ft(n - 1, h) * ft(n, b) / h - ft(n - 1, b) * ft(n, h) / b
    ) - (ONE / h - ONE / b) * ft(n - 1) * ft(n, h, b)
    rhs = (h - b) * ft(n - 2) * ft(n + 1, h, b)
    assert lhs == rhs

    # Return to the physical normalization at the common base times.
    lambda_phys = [I * r for r in lattice[:modes]] + [-I * r for r in lattice[modes:]]
    waves = [amplitude * lam**n for amplitude, lam in zip(amplitudes, lambda_phys)]
    frequencies = [-I * epsilon * p / 4 for p in sources]
    f, g, adjoint = values(n)
    assert adjoint == conjugate(g)
    assert (f, I**n * g) == published_pair(lambda_phys, waves, frequencies, epsilon)


def main():
    raw_r = [QQ_I(QQ(4, 3), QQ(1, 5)), QQ_I(QQ(5, 4), QQ(-1, 3)),
             QQ_I(QQ(3, 2), QQ(2, 7))]
    raw_p = [QQ_I(QQ(2, 5), QQ(-1, 4)), QQ_I(QQ(4, 5), QQ(-2, 7)),
             QQ_I(QQ(6, 5), QQ(-3, 10))]
    raw_amplitude = [QQ_I(QQ(1, 2), QQ(1, 9)), QQ_I(QQ(2, 3), QQ(1, 6)),
                     QQ_I(QQ(3, 4), QQ(-1, 8))]
    steps = [
        (ONE, QQ_I(QQ(1, 11)), I * QQ(1, 13)),
        (QQ_I(QQ(2, 3)), -QQ_I(QQ(2, 17)), -I * QQ(3, 19)),
    ]
    cases = 0
    for modes in (1, 2, 3):
        paired_r = raw_r[:modes] + [conjugate(r) for r in raw_r[:modes]]
        paired_p = raw_p[:modes] + [-conjugate(p) for p in raw_p[:modes]]
        paired_amp = raw_amplitude[:modes] + [conjugate(a) for a in raw_amplitude[:modes]]
        for epsilon, h, k in steps:
            for site in (-1, 0, 2):
                verify(paired_r, paired_p, paired_amp, epsilon, site, h, k)
                cases += 1
    print(f"{cases} exact cases: both Miwa updates, finite equations, published B-Toda, Yu–Xu tau.")


if __name__ == "__main__":
    main()
