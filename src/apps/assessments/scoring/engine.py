import datetime
from enum import StrEnum

from apps.assessments.scoring.tables import LOOKUP

DISORDER_THRESHOLD: float = 2.0
BELOW_NORM_THRESHOLD: float = 1.0


class Classification(StrEnum):
    IN_NORM = "IN_NORM"
    BELOW_NORM = "BELOW_NORM"
    DISORDER = "DISORDER"

    @property
    def label(self) -> str:
        """Human-readable classification label."""
        match self:
            case Classification.IN_NORM:
                return "In norm"
            case Classification.BELOW_NORM:
                return "Below norm"
            case Classification.DISORDER:
                return "Disorder"

    @property
    def css_class(self) -> str:
        """CSS class derived from enum value."""
        return self.value.lower().replace("_", "-")

    @property
    def badge_classes(self) -> str:
        """Tailwind classes for the result badge."""
        base = "px-2 py-0.5 rounded text-sm font-bold"
        match self:
            case Classification.IN_NORM:
                return f"{base} bg-green-100 text-green-800"
            case Classification.BELOW_NORM:
                return f"{base} bg-yellow-100 text-yellow-800"
            case Classification.DISORDER:
                return f"{base} bg-red-100 text-red-800"


def classify(normalized: float) -> Classification:
    abs_val = abs(normalized)
    if abs_val >= DISORDER_THRESHOLD:
        return Classification.DISORDER
    if abs_val >= BELOW_NORM_THRESHOLD:
        return Classification.BELOW_NORM
    return Classification.IN_NORM


def calculate_age(birthday: datetime.date, diagnosis_date: datetime.date) -> float:
    """Return child's age at time of diagnosis, rounded to nearest 0.5 yr."""
    days = (diagnosis_date - birthday).days
    age_years = days / 365.25
    return round(age_years * 2) / 2


def lookup(category_key: str, age: float, score: float) -> float:
    """Return normalized value, snapping score to nearest defined row."""
    category_table = LOOKUP[category_key]  # raises KeyError for unknown category
    age_table = category_table[age]  # raises KeyError for unknown age
    defined_scores = list(age_table.keys())
    nearest = min(defined_scores, key=lambda s: abs(s - score))
    return age_table[nearest]
