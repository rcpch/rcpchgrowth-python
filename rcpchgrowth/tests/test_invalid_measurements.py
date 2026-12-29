"""
Tests that a measurement which is not a finite number above zero is rejected
before an SDS is calculated (issue #140).
"""

from datetime import date

import pytest

from rcpchgrowth import Measurement, mid_parental_height_z, sds_for_measurement

REFERENCE_CASES = [
    *(
        (reference, method, sex, age)
        for reference in ("uk-who", "trisomy-21", "trisomy-21-aap", "cdc", "who")
        for method in ("height", "weight", "bmi", "ofc")
        for sex in ("male", "female")
        for age in (0.4, 2.4)
        if not (reference == "cdc" and method == "bmi" and age < 2)
        if not (reference == "trisomy-21-aap" and method == "bmi" and age < 2)
    ),
    ("uk-who", "height", "male", 15.0),
    ("cdc", "ofc", "male", 0.0),
    ("cdc", "bmi", "female", 15.0),
    ("turners-syndrome", "height", "female", 10.0),
]

NOT_ABOVE_ZERO_OR_NOT_FINITE = [
    0,
    0.0,
    -5,
    -0.1,
    float("nan"),
    float("inf"),
    float("-inf"),
]


@pytest.mark.parametrize("observation_value", NOT_ABOVE_ZERO_OR_NOT_FINITE)
@pytest.mark.parametrize("reference,method,sex,age", REFERENCE_CASES)
def test_sds_rejects_measurements_not_finite_and_above_zero(
    reference, method, sex, age, observation_value
):
    with pytest.raises(ValueError, match="must be a finite number above zero"):
        sds_for_measurement(
            reference=reference,
            age=age,
            measurement_method=method,
            observation_value=observation_value,
            sex=sex,
        )


@pytest.mark.parametrize("observation_value", [None, "12.5", True, [12.5]])
def test_sds_rejects_measurements_that_are_not_numbers(observation_value):
    with pytest.raises(ValueError, match="must be a number"):
        sds_for_measurement(
            reference="uk-who",
            age=2.4,
            measurement_method="weight",
            observation_value=observation_value,
            sex="male",
        )


@pytest.mark.parametrize("observation_value", [0, -5, float("nan")])
@pytest.mark.parametrize(
    "reference,method,sex,observation_date",
    [
        ("uk-who", "weight", "male", date(2022, 6, 1)),
        ("uk-who", "height", "male", date(2035, 1, 1)),
        ("cdc", "ofc", "male", date(2020, 1, 1)),
        ("trisomy-21", "bmi", "male", date(2020, 1, 1)),
        ("trisomy-21-aap", "weight", "female", date(2039, 12, 30)),
        ("who", "bmi", "female", date(2035, 6, 1)),
    ],
)
def test_measurement_rejects_measurements_not_finite_and_above_zero(
    reference, method, sex, observation_date, observation_value
):
    with pytest.raises(ValueError, match="must be a finite number above zero"):
        Measurement(
            reference=reference,
            measurement_method=method,
            sex=sex,
            birth_date=date(2020, 1, 1),
            observation_date=observation_date,
            observation_value=observation_value,
        )


@pytest.mark.parametrize("reference", ["uk-who", "cdc", "who"])
def test_mid_parental_height_rejects_negative_height(reference):
    with pytest.raises(ValueError, match="must be a finite number above zero"):
        mid_parental_height_z(
            maternal_height=-160.0, paternal_height=175.0, reference=reference
        )
