"""Exact checks of the skew-matrix solutions of Tsuchida's DS II linear system."""

from functools import cache
from pathlib import Path
import sys

from sympy import QQ, QQ_I
from sympy.polys.matrices import DomainMatrix

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_fay import I, ONE, ZERO, conjugate, pfaffian, published_pair


def column(values):
    return DomainMatrix([[value] for value in values], (len(values), 1), QQ_I)


def pairing(left, matrix, right):
    return (left.transpose() * matrix * right).to_list()[0][0]


def verify(lattice, sources, amplitudes, epsilon, site, test_border):
    """Differentiate the Cauchy entries and evaluate residuals at sigma=Y=0."""
    count = len(lattice)
    modes = count // 2
    size = 2 * count
    speed = [r - ONE / r for r in lattice]
    short_border = column([ZERO] * count + [-ONE] * modes + [ZERO] * modes)
    adjoint_border = column([ZERO] * count + [ZERO] * modes + [-ONE] * modes)
    test = column(test_border)
    kappa = epsilon / 2
    zeta_y = -I * epsilon / 4

    @cache
    def state(n):
        wave = [a * r**n for a, r in zip(amplitudes, lattice)]
        d = column(wave + [ZERO] * count)
        d_sigma = column([a * v for a, v in zip(wave, speed)] + [ZERO] * count)
        values = [[ZERO for _ in range(size)] for _ in range(size)]
        rate_sigma = [[ZERO for _ in range(size)] for _ in range(size)]
        rate_zeta = [[ZERO for _ in range(size)] for _ in range(size)]

        def set_pair(matrix, i, j, value):
            matrix[i][j], matrix[j][i] = value, -value

        for i, ri in enumerate(lattice):
            set_pair(values, i, count + i, ONE)
            for j in range(i + 1, count):
                rj = lattice[j]
                value = (ri - rj) * wave[i] * wave[j] / (ri * rj - ONE)
                set_pair(values, i, j, value)
                set_pair(rate_sigma, i, j, value * (speed[i] + speed[j]))
                if i < modes <= j:
                    pj_sum = sources[i] + sources[j]
                    c_entry = -ONE / pj_sum
                    set_pair(values, count + i, count + j, c_entry)
                    set_pair(rate_zeta, count + i, count + j, c_entry * pj_sum)

        inverse = DomainMatrix(values, (size, size), QQ_I).inv()
        inverse_sigma = -inverse * DomainMatrix(rate_sigma, (size, size), QQ_I) * inverse
        inverse_zeta = -inverse * DomainMatrix(rate_zeta, (size, size), QQ_I) * inverse
        rates = [
            [(rate_sigma[i][j], rate_zeta[i][j]) for j in range(size)]
            for i in range(size)
        ]
        f, _, f_zeta = pfaffian(values, rates)
        sign = (-1) ** modes

        def wave_jet(border):
            value = pairing(d, inverse, border)
            sigma = pairing(d_sigma, inverse, border) + pairing(d, inverse_sigma, border)
            return value, sigma

        return {
            "f": sign * f,
            "log_f_zeta": f_zeta / f,
            "u": wave_jet(short_border),
            "v": wave_jet(adjoint_border),
            "test": wave_jet(test),
            "test_zeta": pairing(d, inverse_zeta, test),
            "short_potential": (pairing(short_border, inverse, test), pairing(short_border, inverse_sigma, test)),
            "adjoint_potential": (pairing(adjoint_border, inverse, test), pairing(adjoint_border, inverse_sigma, test)),
        }

    @cache
    def fields(n):
        here = state(n)
        theta = I**n
        u, u_sigma = here["u"]
        v, v_sigma = here["v"]
        return (
            theta * u, theta * (u_sigma + 2 * I * u),
            kappa * conjugate(theta) * v, kappa * conjugate(theta) * (v_sigma - 2 * I * v),
        )

    @cache
    def linear_wave(n):
        here = state(n)
        theta = I**n
        test_value, test_sigma = here["test"]
        test_minus, test_minus_sigma = state(n - 1)["test"]
        u, u_sigma = here["u"]
        v, v_sigma = here["v"]
        sa, sa_sigma = here["adjoint_potential"]
        ss, ss_sigma = here["short_potential"]
        phi = zeta_y * (sa - v * test_minus)
        phi_sigma = zeta_y * (sa_sigma - v_sigma * test_minus - v * test_minus_sigma)
        chi = I * theta**2 * (ss - u * test_minus) / 2
        chi_sigma = 4 * I * chi + I * theta**2 * (
            ss_sigma - u_sigma * test_minus - u * test_minus_sigma
        ) / 2
        return {
            "psi": theta * test_value,
            "psi_sigma": theta * (test_sigma + 2 * I * test_value),
            "psi_y": zeta_y * theta * here["test_zeta"],
            "phi": phi,
            "phi_sigma": phi_sigma,
            "chi": chi,
            "chi_sigma": chi_sigma,
        }

    def weight(n):
        return state(n + 1)["f"] * state(n - 1)["f"] / state(n)["f"]**2

    n = site
    q, qt, r, rt = fields(n)
    qm, _, rm, _ = fields(n - 1)
    qp, _, rp, _ = fields(n + 1)
    a, am = weight(n), weight(n - 1)
    ay = a * zeta_y * (
        state(n + 1)["log_f_zeta"] + state(n - 1)["log_f_zeta"] - 2 * state(n)["log_f_zeta"]
    )
    assert r == kappa * conjugate(q)
    assert I * qt == a * (qp + qm) - 2 * q
    assert I * rt == -a * (rp + rm) + 2 * r
    assert ay == a * (q * rm + qm * r - qp * r - q * rp) / 2

    current, plus, minus, minus2 = (linear_wave(j) for j in (n, n + 1, n - 1, n - 2))
    symmetric = plus["psi"] + minus["psi"]
    symmetric_minus = current["psi"] + minus2["psi"]
    assert current["psi_y"] == q * current["phi"] + r * current["chi"]
    assert plus["phi"] - current["phi"] == r * symmetric / 2
    assert plus["chi"] + current["chi"] == q * symmetric / 2
    assert I * current["psi_sigma"] == a * symmetric - 2 * current["psi"]
    assert I * current["phi_sigma"] == (a * rm * symmetric - am * r * symmetric_minus) / 2
    assert I * current["chi_sigma"] == (
        a * qm * symmetric + am * q * symmetric_minus
    ) / 2 - 4 * current["chi"]

    physical_lattice = [I * r for r in lattice[:modes]]
    physical_lattice += [conjugate(value) for value in physical_lattice]
    frequencies = [zeta_y * p for p in sources]
    physical_waves = [f * factor**n for f, factor in zip(amplitudes, physical_lattice)]
    f, g = published_pair(physical_lattice, physical_waves, frequencies, epsilon)
    assert f == state(n)["f"] and g == f * q
    assert current["psi"] != ZERO


def main():
    def exact(a, b, c, d):
        return QQ_I(QQ(a, b), QQ(c, d))

    lattice = [exact(4, 3, 1, 5), exact(5, 4, -1, 3), exact(3, 2, 2, 7)]
    sources = [exact(2, 5, -1, 4), exact(4, 5, -2, 7), exact(6, 5, -3, 10)]
    amplitudes = [exact(1, 2, 1, 9), exact(2, 3, 1, 6), exact(3, 4, -1, 8)]
    cases = 0
    for modes in (1, 2, 3):
        test = [QQ_I(QQ(j + 1, 7), QQ((-1) ** j, 9)) for j in range(4 * modes)]
        rr = lattice[:modes] + [conjugate(value) for value in lattice[:modes]]
        pp = sources[:modes] + [-conjugate(value) for value in sources[:modes]]
        aa = amplitudes[:modes] + [conjugate(value) for value in amplitudes[:modes]]
        for epsilon in (ONE, QQ_I(QQ(2, 3))):
            for n in (-1, 0, 2):
                verify(rr, pp, aa, epsilon, n, test)
                cases += 1
    print(f"{cases} exact cases: all six DS II linear equations, field equations, and Yu–Xu tau match.")


if __name__ == "__main__":
    main()
