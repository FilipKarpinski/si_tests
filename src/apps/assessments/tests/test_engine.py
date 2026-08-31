import datetime

import pytest

from apps.assessments.scoring.engine import (
    BELOW_NORM_THRESHOLD,
    DISORDER_THRESHOLD,
    Classification,
    calculate_age,
    classify,
    lookup,
)


class TestClassify:
    def test_in_norm_zero(self) -> None:
        assert classify(0.0) == Classification.IN_NORM

    def test_in_norm_positive_boundary(self) -> None:
        assert classify(0.99) == Classification.IN_NORM

    def test_in_norm_negative_boundary(self) -> None:
        assert classify(-0.99) == Classification.IN_NORM

    def test_below_norm_at_positive_threshold(self) -> None:
        assert classify(BELOW_NORM_THRESHOLD) == Classification.BELOW_NORM

    def test_below_norm_at_negative_threshold(self) -> None:
        assert classify(-BELOW_NORM_THRESHOLD) == Classification.BELOW_NORM

    def test_below_norm_between_thresholds_positive(self) -> None:
        assert classify(1.5) == Classification.BELOW_NORM

    def test_below_norm_between_thresholds_negative(self) -> None:
        assert classify(-1.5) == Classification.BELOW_NORM

    def test_disorder_at_positive_threshold(self) -> None:
        assert classify(DISORDER_THRESHOLD) == Classification.DISORDER

    def test_disorder_at_negative_threshold(self) -> None:
        assert classify(-DISORDER_THRESHOLD) == Classification.DISORDER

    def test_disorder_above_positive_threshold(self) -> None:
        assert classify(3.0) == Classification.DISORDER

    def test_disorder_below_negative_threshold(self) -> None:
        assert classify(-3.0) == Classification.DISORDER


class TestCalculateAge:
    def test_exact_years(self) -> None:
        birthday = datetime.date(2020, 1, 1)
        diagnosis = datetime.date(2024, 1, 1)
        assert calculate_age(birthday, diagnosis) == 4.0

    def test_rounds_to_half_year_up(self) -> None:
        birthday = datetime.date(2020, 1, 1)
        diagnosis = datetime.date(
            2024, 6, 1
        )  # ~5 months past 4th birthday -> 4.4 yrs -> 4.5
        assert calculate_age(birthday, diagnosis) == 4.5

    def test_rounds_to_half_year_down(self) -> None:
        birthday = datetime.date(2020, 1, 1)
        diagnosis = datetime.date(2024, 2, 1)  # ~1 month past 4th birthday -> 4.0
        assert calculate_age(birthday, diagnosis) == 4.0

    def test_age_at_diagnosis_not_today(self) -> None:
        birthday = datetime.date(2018, 6, 1)
        diagnosis = datetime.date(2022, 6, 1)
        assert calculate_age(birthday, diagnosis) == 4.0


class TestLookup:
    def test_exact_score_match_kinesthesis(self) -> None:
        result = lookup("kinesthesis", 4.0, 0.0)
        assert isinstance(result, float)

    def test_exact_score_match_finger_identification(self) -> None:
        result = lookup("finger_identification", 3.0, 0.0)
        assert isinstance(result, float)

    def test_snaps_to_nearest_score_below(self) -> None:
        result_exact = lookup("kinesthesis", 4.0, 0.0)
        result_near = lookup("kinesthesis", 4.0, 0.1)
        assert result_exact == result_near

    def test_snaps_to_nearest_score_above(self) -> None:
        result_exact = lookup("kinesthesis", 4.0, 1.0)
        result_near = lookup("kinesthesis", 4.0, 0.9)
        assert result_exact == result_near

    def test_unknown_category_raises(self) -> None:
        with pytest.raises(KeyError):
            lookup("nonexistent_category", 4.0, 0.0)

    def test_age_out_of_range_raises(self) -> None:
        with pytest.raises(KeyError):
            lookup("kinesthesis", 99.0, 0.0)
