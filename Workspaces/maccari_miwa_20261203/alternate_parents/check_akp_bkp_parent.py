"""Exact tests of the Hirota–Miwa lift and the two-scale Pfaffian limit."""

from itertools import combinations
from math import prod
from pathlib import Path
import sys

from sympy import QQ, QQ_I
from sympy.polys.matrices import DomainMatrix

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_fay import I, ONE, ZERO, TauFamily, conjugate, pfaffian


def background(count):
    matrix = [[ZERO] * (2 * count) for _ in range(2 * count)]
    for i in range(count):
        matrix[i][count + i], matrix[count + i][i] = ONE, -ONE
    return matrix


def exact_pfaffian(matrix):
    rates = [[(ZERO, ZERO)] * len(matrix) for _ in matrix]
    return pfaffian(matrix, rates)[0]


def gram_tau(constant, spectra, waves, shifts):
    rows = [w * prod((p / (p - z)) ** power for p, power in shifts)
            for z, w in zip(spectra, waves)]
    cols = [w * prod(((p + z) / p) ** power for p, power in shifts)
            for z, w in zip(spectra, waves)]
    matrix = [
        [fixed + 2 * z * left * right / (z + w)
         for fixed, w, right in zip(row, spectra, cols)]
        for row, z, left in zip(constant, spectra, rows)
    ]
    return DomainMatrix(matrix, (len(spectra), len(spectra)), QQ_I).det()


def paired_shift(p, z):
    return (p + z) / (p - z)


def check_finite_parent(lattice, sources, phi, psi):
    h = QQ_I(QQ(1, 47))
    rho = 2 * h * h
    groups = [ONE] * (len(sources) // 2) + [-ONE] * (len(sources) // 2)
    spectra = lattice + [rho * (sign + rho * p) for sign, p in zip(groups, sources)]
    waves = phi + [I * h * w for w in psi]
    constant = background(len(lattice))
    p, q, r = map(QQ_I, (2, 3, 5))

    def tau(*parameters):
        return gram_tau(constant, spectra, waves, [(a, 1) for a in parameters])

    assert (p - q) * tau(p, q) * tau(r) + (q - r) * tau(q, r) * tau(p) + (
        r - p
    ) * tau(p, r) * tau(q) == ZERO

    paired = [(p, 1), (-p, -1), (q, -1), (-q, 1)]
    shifted = [w * paired_shift(p, z) / paired_shift(q, z)
               for z, w in zip(spectra, waves)]
    matrix = [
        [fixed + (z - w) * left * right / (z + w)
         for fixed, w, right in zip(row, spectra, shifted)]
        for row, z, left in zip(constant, spectra, shifted)
    ]
    assert gram_tau(constant, spectra, waves, paired) == exact_pfaffian(matrix)**2


def check_two_scale_limit(family, site, c, b):
    """Specialize the rational Gram data at h=0 after cancelling poles."""
    field = QQ_I.frac_field("h")
    h, = field.gens
    rho = 2 * h * h
    count = family.count
    modes = family.group_size
    lattice = list(map(field.convert, family.lattice_spectrum))
    sources = list(map(field.convert, family.source_spectrum))
    source_poles = [rho * ((1 if i < modes else -1) + rho * p)
                    for i, p in enumerate(sources)]
    spectra = lattice + source_poles
    scales = [field.one] * count + [field.convert(I) * h] * count
    constant = background(count)
    p_high = rho * (1 + rho / field.convert(c))
    p_low = rho * (1 - rho / field.convert(c))

    def at_zero(value):
        denominator = value.denom.evaluate(0, ZERO)
        assert denominator != ZERO
        return value.numer.evaluate(0, ZERO) / denominator

    waves = [
        field.convert(amplitude) * paired_shift(field.one, z) ** site
        * paired_shift(1 / field.convert(b), z)
        * paired_shift(p_high, z) / paired_shift(p_low, z)
        for z, amplitude in zip(spectra, family.phi + family.psi)
    ]
    phi = list(map(at_zero, waves[:count]))
    psi = [-at_zero(wave) for wave in waves[count:]]
    assert phi == [base * step**site * family.miwa(b, z) for base, step, z in
                   zip(family.phi, family.lattice_factors, family.lattice_spectrum)]
    assert psi == [base * family.miwa(c, p) for base, p in
                   zip(family.psi, family.source_spectrum)]

    core = [row[:] for row in constant]
    for i, j in combinations(range(2 * count), 2):
        correction = (spectra[i] - spectra[j]) * scales[i] * scales[j] / (
            spectra[i] + spectra[j]
        )
        entry = at_zero(correction * waves[i] * waves[j])
        core[i][j] += entry
        core[j][i] -= entry

    normal = (-1) ** modes
    d = phi + [ZERO] * count

    def bordered(group):
        border = [ZERO] * count + [-value if i in group else ZERO
                                    for i, value in enumerate(psi)]
        return normal * exact_pfaffian([
            [ZERO, ZERO, *d],
            [ZERO, ZERO, *border],
            *[[-d_i, -border_i, *row] for d_i, border_i, row in zip(d, border, core)],
        ])

    obtained = (
        normal * exact_pfaffian(core),
        bordered(range(modes)),
        bordered(range(modes, count)),
    )
    f, short, adjoint = (jet[0] for jet in family.at(site, shifts=(b,), source=c))
    # The reference checker stores the two border rows with the opposite sign.
    expected = f, -short, -adjoint
    assert obtained == expected


def main():
    base_r = [QQ_I(QQ(4, 3), QQ(1, 5)), QQ_I(QQ(5, 4), QQ(-1, 3)),
              QQ_I(QQ(3, 2), QQ(2, 7))]
    base_z = [(r - ONE) / (r + ONE) for r in base_r]
    base_p = [QQ_I(QQ(2, 5), QQ(-1, 4)), QQ_I(QQ(4, 5), QQ(-2, 7)),
              QQ_I(QQ(6, 5), QQ(-3, 10))]
    base_phi = [QQ_I(QQ(1, 2), QQ(1, 9)), QQ_I(QQ(2, 3), QQ(1, 6)),
                QQ_I(QQ(3, 4), QQ(-1, 8))]
    base_psi = [QQ_I(QQ(2, 3)), ONE, QQ_I(QQ(5, 4))]
    cases = 0
    for modes in (1, 2, 3):
        z = base_z[:modes] + [conjugate(v) for v in base_z[:modes]]
        p = base_p[:modes] + [-conjugate(v) for v in base_p[:modes]]
        phi = base_phi[:modes] + [conjugate(v) for v in base_phi[:modes]]
        psi = base_psi[:modes] + base_psi[:modes]
        check_finite_parent(z, p, phi, psi)
        family = TauFamily(z, p, phi, psi)
        for c in (I * QQ(1, 9), -I * QQ(2, 7)):
            for site in (-1, 0, 2):
                check_two_scale_limit(family, site, c, QQ_I(QQ(3, 5)))
                cases += 1
    print("3 exact checks of scalar Hirota–Miwa and its paired Pfaffian square.")
    print(f"{cases} exact rational-function limits match all three mixed Pfaffians.")


if __name__ == "__main__":
    main()
