import pytest

from iris.services.scenarios import future_value, run_scenarios


def test_zero_return_scenario_equals_total_contributions() -> None:
    assert future_value(1000, 100, 0, 2) == pytest.approx(3400)


def test_scenarios_are_ordered_and_include_real_values() -> None:
    result = run_scenarios(5000, 300, 0.06, 12, 0.025)
    cases = result["scenarios"]
    assert cases["bear"]["nominal_value"] < cases["base"]["nominal_value"] < cases["bull"]["nominal_value"]
    assert cases["base"]["inflation_adjusted_value"] < cases["base"]["nominal_value"]
    assert result["total_contributions"] == 48_200


@pytest.mark.parametrize(
    "arguments",
    [
        (-1, 100, 0.05, 10, 0.02),
        (100, -1, 0.05, 10, 0.02),
        (100, 100, 0.6, 10, 0.02),
        (100, 100, 0.05, 51, 0.02),
        (100, 100, 0.05, 10, 0.21),
    ],
)
def test_scenarios_reject_out_of_bounds_inputs(arguments) -> None:
    with pytest.raises(ValueError):
        run_scenarios(*arguments)
