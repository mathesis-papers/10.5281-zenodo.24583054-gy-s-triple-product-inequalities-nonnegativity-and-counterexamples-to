import argparse
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
import json
from math import prod
from pathlib import Path


class Polynomial:
    dimensions = 4

    def __init__(self, value=0):
        if isinstance(value, Polynomial):
            self.terms = dict(value.terms)
        elif isinstance(value, dict):
            self.terms = {powers: Fraction(coefficient) for powers, coefficient in value.items() if coefficient}
        else:
            self.terms = {(0, 0, 0, 0): Fraction(value)} if value else {}

    @classmethod
    def variable(cls, axis):
        powers = [0] * cls.dimensions
        powers[axis] = 1
        return cls({tuple(powers): Fraction(1)})

    def __add__(self, other):
        terms = dict(self.terms)
        for powers, coefficient in Polynomial(other).terms.items():
            terms[powers] = terms.get(powers, 0) + coefficient
        return Polynomial(terms)

    __radd__ = __add__

    def __neg__(self):
        return Polynomial({powers: -coefficient for powers, coefficient in self.terms.items()})

    def __sub__(self, other):
        return self + -Polynomial(other)

    def __rsub__(self, other):
        return Polynomial(other) + -self

    def __mul__(self, other):
        terms = {}
        for left_powers, left_coefficient in self.terms.items():
            for right_powers, right_coefficient in Polynomial(other).terms.items():
                powers = tuple(left + right for left, right in zip(left_powers, right_powers))
                terms[powers] = terms.get(powers, 0) + left_coefficient * right_coefficient
        return Polynomial(terms)

    __rmul__ = __mul__

    def __truediv__(self, scalar):
        return self * (1 / Fraction(scalar))

    def __pow__(self, exponent):
        assert isinstance(exponent, int) and exponent >= 0
        result = Polynomial(1)
        for _ in range(exponent):
            result = result * self
        return result

    def __eq__(self, other):
        return self.terms == Polynomial(other).terms

    def coefficient(self, axis, exponent):
        terms = {}
        for powers, coefficient in self.terms.items():
            if powers[axis] == exponent:
                reduced = list(powers)
                reduced[axis] = 0
                terms[tuple(reduced)] = coefficient
        return Polynomial(terms)

    def scalar(self):
        assert all(powers == (0, 0, 0, 0) for powers in self.terms)
        return self.terms.get((0, 0, 0, 0), Fraction(0))

    def q_coefficients(self):
        assert all(powers[:3] == (0, 0, 0) for powers in self.terms)
        degree = max((powers[3] for powers in self.terms), default=0)
        return [self.terms.get((0, 0, 0, exponent), Fraction(0)) for exponent in range(degree + 1)]


def moment_one(shift, length):
    return length * (length + 1 + 2 * shift) / 2


def moment_two(shift, length):
    return length * (length + 1) * (2 * length + 1) / 6 + shift * length * (length + 1) + length * shift ** 2


def elementary_second(values):
    return sum((left * right for position, left in enumerate(values) for right in values[position + 1:]), Polynomial())


def homogeneous_second(values):
    return sum((left * right for position, left in enumerate(values) for right in values[position:]), Polynomial())


def log_concave(coefficients):
    return all(coefficients[index] ** 2 >= coefficients[index - 1] * coefficients[index + 1] for index in range(1, len(coefficients) - 1))


def check_stirling_nonnegativity(indeterminate):
    case_counts = {}
    for case, exponent_step, offset in [('ordinary', 1, 0), ('type_B', 2, 1)]:
        values = [sum((indeterminate ** (exponent_step * exponent) for exponent in range(index + offset)), Polynomial()) for index in range(1, 8)]
        elementary = {}
        homogeneous = {}
        for length in range(8):
            for degree in range(7):
                elementary[length, degree] = sum((prod(terms, start=Polynomial(1)) for terms in combinations(values[:length], degree)), Polynomial())
                homogeneous[length, degree] = sum((prod(terms, start=Polynomial(1)) for terms in combinations_with_replacement(values[:length], degree)), Polynomial()) if length + degree <= 8 else None
        case_counts[case] = 0
        for final in range(1, 7):
            for middle in range(1, final + 1):
                for start in range(1, middle + 1):
                    first_gap, second_gap, total_gap = final - middle, middle - start, final - start
                    elementary_value = (elementary[final, first_gap] * elementary[middle, second_gap] * elementary[final - 1, total_gap]
                                        - elementary[final - 1, first_gap] * elementary[middle - 1, second_gap] * elementary[final, total_gap])
                    homogeneous_value = (homogeneous[middle, first_gap] * homogeneous[start, second_gap] * homogeneous[start + 1, total_gap]
                                         - homogeneous[middle + 1, first_gap] * homogeneous[start + 1, second_gap] * homogeneous[start, total_gap])
                    assert all(value >= 0 for output in (elementary_value, homogeneous_value) for value in output.q_coefficients())
                    if start == middle or middle == final:
                        assert elementary_value == homogeneous_value == 0
                    case_counts[case] += 1
    return {'indices': 'all integers 1 <= j <= p <= n <= 6', 'case_counts': case_counts}


def verify():
    shift = Polynomial.variable(0)
    index = Polynomial.variable(1)
    parameter = Polynomial.variable(2)
    indeterminate = Polynomial.variable(3)
    quadratic = 1 + indeterminate + parameter * indeterminate ** 2
    first = lambda length: moment_one(shift, length)
    elementary = lambda length: (first(length) ** 2 - moment_two(shift, length)) / 2
    homogeneous = lambda length: (first(length) ** 2 + moment_two(shift, length)) / 2
    scale = index * (index + 1) ** 2 * (index + 2) * (2 * shift + index + 2) * (4 * shift + index + 3) / 48
    elementary_scale = first(index + 1) * (first(index + 2) * elementary(index + 1) - first(index) * elementary(index + 2))
    homogeneous_scale = first(index + 1) * (first(index) * homogeneous(index + 1) - first(index + 2) * homogeneous(index))
    assert elementary_scale == scale
    assert homogeneous_scale == scale
    assert (index + 1 + shift) * (shift + 1) - (index + 2 + shift) * shift == index + 1
    coefficients = [(quadratic ** 4).coefficient(3, exponent) for exponent in range(9)]
    expected_coefficients = [1, 4, 6 + 4 * parameter, 4 + 12 * parameter,
                             1 + 12 * parameter + 6 * parameter ** 2,
                             4 * parameter + 12 * parameter ** 2,
                             6 * parameter ** 2 + 4 * parameter ** 3,
                             4 * parameter ** 3, parameter ** 4]
    assert all(actual == expected for actual, expected in zip(coefficients, expected_coefficients))
    determinants = [coefficients[position] ** 2 - coefficients[position - 1] * coefficients[position + 1] for position in range(1, 8)]
    expected_determinants = [10 - 4 * parameter, 20 + 16 * parameter ** 2,
                             10 + 20 * parameter + 60 * parameter ** 2 - 24 * parameter ** 3,
                             1 + 8 * parameter + 60 * parameter ** 2 + 36 * parameter ** 4]
    assert all(actual == expected for actual, expected in zip(determinants[:4], expected_determinants))
    for position in range(1, 4):
        assert coefficients[8 - position] == parameter ** (4 - position) * coefficients[position]
        assert determinants[7 - position] == parameter ** (8 - 2 * position) * determinants[position - 1]
    shifts = [Fraction(1, 2), Fraction(1), Fraction(3)]
    parameters = [Fraction(0), Fraction(1, 2), Fraction(1), Fraction(2499, 1000), Fraction(5, 2), Fraction(2501, 1000), Fraction(3), Fraction(5)]
    family_cases = 0
    pair_cases = 0
    for selected_shift in shifts:
        for selected_parameter in parameters:
            selected_quadratic = 1 + indeterminate + selected_parameter * indeterminate ** 2
            inputs = [(position + selected_shift) * selected_quadratic for position in range(23)]
            for left in range(21):
                for right in range(left, 21):
                    gap = inputs[left + 1] * inputs[right] - inputs[left] * inputs[right + 1]
                    assert gap == (right - left) * selected_quadratic ** 2
                    assert all(coefficient >= 0 for coefficient in gap.q_coefficients())
                    pair_cases += 1
            for selected_index in range(1, 17):
                prefixes = {length: inputs[1:length + 1] for length in (selected_index, selected_index + 1, selected_index + 2)}
                sums = {length: sum(values, Polynomial()) for length, values in prefixes.items()}
                elementary_value = sums[selected_index + 1] * (
                    sums[selected_index + 2] * elementary_second(prefixes[selected_index + 1])
                    - sums[selected_index] * elementary_second(prefixes[selected_index + 2]))
                homogeneous_value = sums[selected_index + 1] * (
                    sums[selected_index] * homogeneous_second(prefixes[selected_index + 1])
                    - sums[selected_index + 2] * homogeneous_second(prefixes[selected_index]))
                selected_scale = Fraction(selected_index * (selected_index + 1) ** 2 * (selected_index + 2), 48) * (2 * selected_shift + selected_index + 2) * (4 * selected_shift + selected_index + 3)
                expected = selected_scale * selected_quadratic ** 4
                assert selected_scale > 0
                assert elementary_value == homogeneous_value == expected
                values = elementary_value.q_coefficients()
                assert all(coefficient >= 0 for coefficient in values)
                assert log_concave(values) == (selected_parameter <= Fraction(5, 2))
                family_cases += 1
    witness = 10 * (1 + indeterminate + 3 * indeterminate ** 2) ** 4
    witness_coefficients = witness.q_coefficients()
    assert witness_coefficients[:3] == [10, 40, 180]
    witness_determinant = witness_coefficients[1] ** 2 - witness_coefficients[0] * witness_coefficients[2]
    assert witness_determinant == -200
    offsets = [Fraction(1, 10), Fraction(1), Fraction(5)]
    coprime_parameters = [value for value in parameters if value >= Fraction(5, 2)]
    coprime_cases = 0
    for selected_shift in shifts:
        for offset in offsets:
            for selected_parameter in coprime_parameters:
                selected_quadratic = 1 + indeterminate + selected_parameter * indeterminate ** 2
                inputs = [(position + selected_shift) * selected_quadratic + offset for position in range(19)]
                for selected_index in range(1, 17):
                    short = inputs[1:selected_index + 1]
                    middle = inputs[1:selected_index + 2]
                    long = inputs[1:selected_index + 3]
                    middle_sum = sum(middle, Polynomial())
                    elementary_value = middle_sum * (sum(long, Polynomial()) * elementary_second(middle) - sum(short, Polynomial()) * elementary_second(long))
                    homogeneous_value = middle_sum * (sum(short, Polynomial()) * homogeneous_second(middle) - sum(long, Polynomial()) * homogeneous_second(short))
                    prefactor = Fraction(selected_index * (selected_index + 1) ** 2 * (selected_index + 2), 48)
                    expected = prefactor * selected_quadratic ** 2 * (
                        (2 * selected_shift + selected_index + 2) * selected_quadratic + 2 * offset
                    ) * ((4 * selected_shift + selected_index + 3) * selected_quadratic + 4 * offset)
                    assert elementary_value == homogeneous_value == expected
                    coefficients = expected.q_coefficients()
                    assert all(value > 0 for value in coefficients)
                    assert coefficients[1] ** 2 - coefficients[0] * coefficients[2] < 0
                    if (selected_shift, offset, selected_parameter, selected_index) == (1, 1, 3, 1):
                        assert coefficients[:3] == [21, 71, 302]
                    coprime_cases += 1
    return {
        'arithmetic': 'exact rational sparse polynomial arithmetic; no floating point',
        'symbolic_identities': ['elementary affine scale', 'complete homogeneous affine scale', 'all nine quartic coefficients', 'four central determinant formulas', 'coefficient and determinant reflection identities'],
        'finite_domain': {'a': [str(value) for value in shifts], 't': [str(value) for value in parameters], 'j': {'min': 1, 'max': 16}, 'strong_pairs': 'all integers 0 <= i <= r <= 20'},
        'family_cases': family_cases,
        'strong_pair_cases': pair_cases,
        'witness': {'a': '1', 't': '3', 'j': 1, 'scale': '10', 'coefficients': [str(value) for value in witness_coefficients], 'first_determinant': str(witness_determinant)},
        'coprime_finite_domain': {'a': [str(value) for value in shifts], 'epsilon': [str(value) for value in offsets], 't': [str(value) for value in coprime_parameters], 'j': {'min': 1, 'max': 16}},
        'coprime_family_cases': coprime_cases,
        'coprime_witness': {'a': '1', 'epsilon': '1', 't': '3', 'j': 1, 'first_three_coefficients': [21, 71, 302], 'first_determinant': -1301},
        'Stirling_nonnegativity': check_stirling_nonnegativity(indeterminate),
        'coverage': 'The symbolic identities support the written proof for all real parameters in its stated domain; finite tests independently evaluate the symmetric sums on the displayed rational domain.'
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path)
    arguments = parser.parse_args()
    result = verify()
    text = json.dumps(result, indent=2, ensure_ascii=False) + '\n'
    if arguments.output:
        arguments.output.write_text(text)
    print(text, end='')


if __name__ == '__main__':
    main()
