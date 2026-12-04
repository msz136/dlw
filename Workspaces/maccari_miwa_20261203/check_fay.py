"""Exact spot checks for the two Miwa limits of the Maccari lattice."""

from functools import cache
from itertools import combinations
from math import prod

from sympy import QQ, QQ_I


I = QQ_I(0, 1)
ONE = QQ_I(1, 0)
ZERO = QQ_I(0, 0)


def conjugate(value):
    return QQ_I(value.x, -value.y)


def pfaffian(matrix, rates):
    """Evaluate the Pfaffian and its two directional derivatives."""

    @cache
    def expansion(indices):
        if not indices:
            return ONE, ZERO, ZERO
        first, *rest = indices
        value = first_flow = second_flow = ZERO
        for k, other in enumerate(rest):
            entry = matrix[first][other]
            d_first, d_second = rates[first][other]
            if entry == d_first == d_second == ZERO:
                continue
            minor, minor_first, minor_second = expansion(tuple(rest[:k] + rest[k + 1 :]))
            sign = (-1) ** k
            value += sign * entry * minor
            first_flow += sign * (d_first * minor + entry * minor_first)
            second_flow += sign * (d_second * minor + entry * minor_second)
        return value, first_flow, second_flow

    return expansion(tuple(range(len(matrix))))


class TauFamily:
    def __init__(self, lattice_spectrum, source_spectrum, phi, psi):
        self.lattice_spectrum = lattice_spectrum
        self.source_spectrum = source_spectrum
        self.phi = phi
        self.psi = psi
        self.count = len(phi)
        self.group_size = self.count // 2
        self.lattice_factors = [self.miwa(ONE, z) for z in lattice_spectrum]

    @staticmethod
    def miwa(step, spectral):
        return (ONE + step * spectral) / (ONE - step * spectral)

    def at(self, site, shifts=(), source=ZERO, averaging=ZERO):
        """Return F, Q, H with their derivatives at zero continuous times."""
        phi = [amplitude * factor**site for amplitude, factor in zip(self.phi, self.lattice_factors)]
        for step in shifts:
            phi = [value * self.miwa(step, spectral) for value, spectral in zip(phi, self.lattice_spectrum)]
        psi = [amplitude * self.miwa(source, spectral) for amplitude, spectral in zip(self.psi, self.source_spectrum)]
        wave_rates = [factor - ONE / factor for factor in self.lattice_factors]

        size = 2 * self.count + 2
        matrix = [[ZERO for _ in range(size)] for _ in range(size)]
        rates = [[(ZERO, ZERO) for _ in range(size)] for _ in range(size)]

        def entry(i, j, value, first=ZERO, second=ZERO):
            matrix[i][j], matrix[j][i] = value, -value
            rates[i][j], rates[j][i] = (first, second), (-first, -second)

        d, border = size - 2, size - 1
        for i in range(self.count):
            bi = 2 * self.count - 1 - i
            entry(i, bi, ONE)
            entry(d, i, phi[i], phi[i] * wave_rates[i])
            for j in range(i + 1, self.count):
                zi, zj = self.lattice_spectrum[i], self.lattice_spectrum[j]
                value = (zi - zj) * phi[i] * phi[j] / (zi + zj)
                entry(i, j, value, value * (wave_rates[i] + wave_rates[j]))
                if i < self.group_size <= j:
                    pj_sum = self.source_spectrum[i] + self.source_spectrum[j]
                    value = -psi[i] * psi[j] / pj_sum
                    entry(bi, 2 * self.count - 1 - j, value, second=value * pj_sum)

        def evaluate(indices):
            return pfaffian(
                [[matrix[i][j] for j in indices] for i in indices],
                [[rates[i][j] for j in indices] for i in indices],
            )

        core = tuple(range(size - 2))
        f = evaluate(core)

        def wave(group):
            for i, spectral in enumerate(self.source_spectrum):
                value = psi[i] / (ONE - averaging * spectral) if i in group else ZERO
                entry(border, 2 * self.count - 1 - i, value, second=spectral * value)
            return evaluate((d, border, *core))

        return f, wave(range(self.group_size)), wave(range(self.group_size, self.count))


def exact_checks(family, site, step):
    def values(at_site=site, **shifts):
        return tuple(jet[0] for jet in family.at(at_site, **shifts))

    a, b, c = QQ_I(QQ(1, 2)), QQ_I(QQ(1, 3)), QQ_I(QQ(1, 4))
    kab, kac, kbc = (b - a) / (a + b), (c - a) / (a + c), (c - b) / (b + c)
    f, q, h = values()
    fa, qa, ha = values(shifts=(a,))
    fb, qb, hb = values(shifts=(b,))
    fc, *_ = values(shifts=(c,))
    fab, qab, hab = values(shifts=(a, b))
    fac, *_ = values(shifts=(a, c))
    fbc, *_ = values(shifts=(b, c))
    fabc, *_ = values(shifts=(a, b, c))
    assert kab * kac * kbc * f * fabc == kbc * fa * fbc - kac * fb * fac + kab * fc * fab
    assert -kab * (f * qab - q * fab) == fb * qa - fa * qb
    assert -kab * (f * hab - h * fab) == fb * ha - fa * hb

    sf, *_ = values(source=c)
    fs, *_ = values(site + 1)
    sfs, *_ = values(site + 1, source=c)
    _, qbar, hbar = values(averaging=c)
    _, qsbar, hsbar = values(site + 1, averaging=c)
    assert sfs * f - fs * sf == 2 * c * (qsbar * hbar - qbar * hsbar)

    (f, f_a, f_b), (q, q_a, _), (h, h_a, _) = family.at(site)
    (fp, _, fp_b), (qp, _, _), (hp, _, _) = family.at(site + 1)
    (fm, _, fm_b), (qm, _, _), (hm, _, _) = family.at(site - 1)
    assert q_a * f - q * f_a == qp * fm - qm * fp
    assert h_a * f - h * f_a == hp * fm - hm * fp
    assert fp_b * f - fp * f_b == qp * h - q * hp
    assert f == conjugate(f) and fp == conjugate(fp) and fm == conjugate(fm)
    assert h == conjugate(q) and hp == conjugate(qp) and hm == conjugate(qm)

    g, gp, gm = I**site * q, I ** (site + 1) * qp, I ** (site - 1) * qm
    gt = I**site * (-q_a - 2 * I * q) / step**2
    ft = -f_a / step**2
    scale = -I * step / 4
    edge_plus = gp * conjugate(g) + g * conjugate(gp)
    edge_minus = g * conjugate(gm) + gm * conjugate(g)
    assert I * (gt * f - g * ft) + (gp * fm + gm * fp - 2 * g * f) / step**2 == ZERO
    assert (4 / step) * scale * (fp_b * f - fp * f_b) + edge_plus == ZERO

    u, up, um = g / f, gp / fp, gm / fm
    ut = (gt * f - g * ft) / f**2
    weight = fp * fm / f**2
    v = 2 * (weight - ONE) / step**2
    v_y_plus_t = 2 * scale * ((fp_b * fm + fp * fm_b) / f**2 - 2 * fp * fm * f_b / f**3) / step**2
    assert I * ut + (up + um - 2 * u) / step**2 + v * (up + um) / 2 == ZERO
    assert v_y_plus_t + weight * (edge_plus / (fp * f) - edge_minus / (fm * f)) / (2 * step) == ZERO


def physical_spectrum(family, step):
    directions = [I] * family.group_size + [-I] * family.group_size
    lattice = [direction * r for direction, r in zip(directions, family.lattice_factors)]
    amplitudes = [phi * psi for phi, psi in zip(family.phi, family.psi)]
    frequencies = [-I * step * source / 4 for source in family.source_spectrum]
    return lattice, amplitudes, frequencies


def published_pair(lattice, waves, frequencies, step, border_weights=None):
    """Evaluate Yu–Xu's Pfaffians with their constant-term normalization."""
    count = len(lattice)
    group_size = count // 2
    size = 2 * count + 2
    d, beta = size - 2, size - 1
    appendix = [[ZERO for _ in range(size)] for _ in range(size)]
    rates = [[(ZERO, ZERO) for _ in range(size)] for _ in range(size)]
    if border_weights is None:
        border_weights = [ONE] * group_size

    def entry(i, j, value):
        appendix[i][j], appendix[j][i] = value, -value

    for i, li in enumerate(lattice):
        entry(i, count + i, ONE)
        entry(d, i, waves[i])
        if i < group_size:
            entry(count + i, beta, border_weights[i])
        for j in range(i + 1, count):
            lj, wi, wj = lattice[j], frequencies[i], frequencies[j]
            if i < group_size <= j:
                kernel = -I * (li + lj) / (li * lj - ONE)
                entry(count + i, count + j, I * step / (4 * (wi + wj)))
            else:
                direction = I if i < group_size else -I
                kernel = direction * (li - lj) / (ONE + li * lj)
            entry(i, j, kernel * waves[i] * waves[j])

    core = tuple(range(2 * count))

    def evaluate(indices):
        return pfaffian(
            [[appendix[i][j] for j in indices] for i in indices],
            [[rates[i][j] for j in indices] for i in indices],
        )[0]

    # Reversing the C indices normalizes the common sign in (A5) and (A6).
    sign = (-1) ** group_size
    return sign * evaluate(core), sign * evaluate((d, beta, *core))


def check_published_tau(family, site, step):
    """Compare with the published Pfaffian and exponential series at T = Y = 0."""
    count = family.count
    group_size = family.group_size
    lattice, amplitudes, frequencies = physical_spectrum(family, step)
    waves = [amplitude * factor**site for amplitude, factor in zip(amplitudes, lattice)]
    f, q, _ = (jet[0] for jet in family.at(site))
    g = -I**site * q
    assert published_pair(lattice, waves, frequencies, step) == (f, g)

    coefficients = {}
    for i, j in combinations(range(count), 2):
        li, lj = lattice[i], lattice[j]
        wi, wj = frequencies[i], frequencies[j]
        if i < group_size <= j:
            coefficients[i, j] = -step * (li + lj) / (4 * (li * lj - ONE) * (wi + wj))
        else:
            coefficients[i, j] = -4 * (li - lj) * (wi - wj) / (step * (ONE + li * lj))

    # Equations (61) and (62) use f's constant coefficient and g's linear
    # coefficients equal to +1.
    series_f = series_g = ZERO
    for count_selected in range(count + 1):
        for selection in combinations(range(count), count_selected):
            balance = sum(1 if i < group_size else -1 for i in selection)
            if balance not in (0, 1):
                continue
            coefficient = prod(coefficients[i, j] for i, j in combinations(selection, 2))
            term = coefficient * prod(waves[i] for i in selection)
            if balance == 0:
                series_f += term
            else:
                series_g += term
    assert series_f == f
    assert series_g == g


def check_direct_miwa(family, site, step):
    """Check both finite relations directly on the normalized spectral factors."""
    lattice, amplitudes, frequencies = physical_spectrum(family, step)
    eta = QQ_I(QQ(1, 13))
    dy = QQ_I(QQ(1, 9))
    b = (ONE - eta) / (ONE + eta)
    time_factors = []
    for i, (value, z, r) in enumerate(
        zip(lattice, family.lattice_spectrum, family.lattice_factors)
    ):
        direction = I if i < family.group_size else -I
        numerator = (ONE + direction * eta / value) * (ONE - direction * eta)
        denominator = (ONE - direction * eta * value) * (ONE + direction * eta)
        factor = numerator / denominator
        vacuum = family.miwa(b, -direction) / family.miwa(ONE, -direction)
        assert factor == family.miwa(b, z) / (r * vacuum)
        time_factors.append(factor)

    long_factors = [family.miwa(dy / 2, w) for w in frequencies]
    edge_weights = [ONE / (ONE - dy * w / 2) for w in frequencies]

    def at(n, time_steps=0, long_steps=0, weights=None):
        waves = [
            amplitude * value**n * time_factor**time_steps * long_factor**long_steps
            for amplitude, value, time_factor, long_factor in zip(
                amplitudes, lattice, time_factors, long_factors
            )
        ]
        return published_pair(lattice, waves, frequencies, step, weights)

    f, g = at(site)
    fm, gm = at(site - 1)
    f_time, g_time = at(site, time_steps=1)
    fp_time, gp_time = at(site + 1, time_steps=1)
    short = I * (g_time * f - g * f_time) / eta
    short += (ONE + I * eta) * gp_time * fm + (ONE - I * eta) * gm * fp_time
    short -= g_time * f + g * f_time
    assert short == ZERO

    fp, _ = at(site + 1)
    f_long, _ = at(site, long_steps=1)
    fp_long, _ = at(site + 1, long_steps=1)
    _, edge = at(site, weights=edge_weights)
    _, edge_plus = at(site + 1, weights=edge_weights)
    source = edge_plus * conjugate(edge) + edge * conjugate(edge_plus)
    assert 4 * (fp_long * f - fp * f_long) / (step * dy) + source == ZERO


def main():
    z = [QQ_I(QQ(2, 7), QQ(1, 11)), QQ_I(QQ(4, 9), QQ(-2, 13)), QQ_I(QQ(5, 12), QQ(3, 17))]
    p = [QQ_I(QQ(3, 8), QQ(1, 9)), QQ_I(QQ(5, 6), QQ(2, 7)), QQ_I(QQ(7, 10), QQ(4, 11))]
    phi = [QQ_I(QQ(2, 5), QQ(1, 8)), QQ_I(QQ(5, 7), QQ(1, 6)), QQ_I(QQ(3, 7), QQ(-1, 10))]
    psi = [QQ_I(QQ(3, 8), QQ(-2, 9)), QQ_I(QQ(1, 2), QQ(3, 7)), QQ_I(QQ(4, 9), QQ(1, 5))]

    def pair(values, size, sign=1):
        first = values[:size]
        return first + [sign * conjugate(value) for value in first]

    for size in (1, 2, 3):
        family = TauFamily(pair(z, size), pair(p, size, -1), pair(phi, size), pair(psi, size))
        for site in (-1, 0, 2):
            exact_checks(family, site, QQ_I(QQ(2, 3)))
            for step in (ONE, QQ_I(QQ(2, 3))):
                check_published_tau(family, site, step)
                check_direct_miwa(family, site, step)
    print("Nine exact cases over Q(i) passed: finite BKP, mixed Fay, both flows, reality, (32), (42).")
    print("Eighteen exact tau comparisons passed: appendix Pfaffian and (54)-(56), (61)-(62).")
    print("Eighteen exact checks passed on both vacuum-normalized finite relations.")


if __name__ == "__main__":
    main()
