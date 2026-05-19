# Mock normative tables — real values to be provided later.
# Structure: {category_key: {age_years: {score: normalized_value}}}  # noqa: ERA001
# Ages: 2.0 - 6.0 in 0.5-year steps (9 columns).
# Scores: discrete; lookup snaps to nearest defined row.

_AGES: list[float] = [2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0]


def _mock_age_table(offset: float) -> dict[float, dict[float, float]]:
    return {
        age: {
            -3.0: round(-2.5 + offset * 0.1, 2),
            -1.0: round(-1.2 + offset * 0.1, 2),
            0.0: round(0.0 + offset * 0.1, 2),
            1.0: round(1.1 + offset * 0.1, 2),
            3.0: round(2.2 + offset * 0.1, 2),
        }
        for age in _AGES
    }


LOOKUP: dict[str, dict[float, dict[float, float]]] = {
    "kinesthesis": _mock_age_table(0.0),
    "finger_identification": _mock_age_table(1.0),
    "pose_imitation": _mock_age_table(2.0),
}
