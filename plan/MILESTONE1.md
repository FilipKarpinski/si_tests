# MILESTONE 1 — Core Scoring (Stateless)

## Goal

Therapist opens app, fills in child details and enters raw scores per sensory category. Normalized value + classification badge appear **live as they type** — no submit button needed. No login. No DB writes.

---

## Scope

- Single-page HTMX form with live per-field feedback
- Child header: name, birthday, diagnosis date → auto-calculated age (rounded to 0.5 yr)
- Hardcoded category list and 2D lookup tables
- Pure scoring logic (lookup + classify)
- Color/icon coding for IN_NORM / BELOW_NORM / DISORDER
- Tests for scoring logic and views

**Out of scope for M1:** auth, persistence, child profiles, reports, PDF export.

---

## Domain Rules

### Classification thresholds

| Normalized value range | Result     | Color  | Icon |
|------------------------|------------|--------|------|
| ≤ −2                   | DISORDER   | red    | ✗    |
| (−2, −1]               | BELOW_NORM | orange | ▼    |
| (−1, +1)               | IN_NORM    | green  | ✓    |
| [+1, +2)               | BELOW_NORM | orange | ▲    |
| ≥ +2                   | DISORDER   | red    | ✗    |

### Age calculation

`age = (diagnosis_date − birthday).days / 365.25`, then rounded to nearest 0.5.
Age is a `float` (e.g. 4.0, 4.5, 5.0). Clamped to table range [2.0, 6.0].

### 2D lookup

Each category has a table: `age (float, 0.5 step) → {score (float): normalized (float)}`.
Scores are discrete. Lookup snaps to nearest defined score row.

---

## App Structure

New Django app: `src/apps/assessments/`

```
src/apps/assessments/
├── __init__.py
├── apps.py
├── urls.py
├── views.py
├── forms.py
├── scoring/
│   ├── __init__.py
│   ├── tables.py          # Hardcoded 2D lookup tables per category
│   ├── categories.py      # Ordered list of categories + metadata
│   └── engine.py          # lookup(), classify(), calculate_age() pure functions
├── templates/
│   └── assessments/
│       ├── index.html              # Full page shell
│       ├── _age_display.html       # HTMX partial: computed age badge
│       └── _score_result.html      # HTMX partial: normalized value + classification badge
└── tests/
    ├── __init__.py
    ├── test_engine.py
    └── test_views.py
```

---

## Data Structures

### `categories.py`

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Category:
    key: str          # slug used as form field name
    label: str        # display name

CATEGORIES: list[Category] = [
    Category(key="kinesthesis",          label="Kinesthesis"),
    Category(key="finger_identification", label="Finger Identification"),
    Category(key="pose_imitation",        label="Pose Imitation"),
    # more added later
]
```

### `tables.py`

```python
# Structure: {category_key: {age_years: {score: normalized_value}}}
# Ages: 2.0, 2.5, 3.0, ..., 6.0 (6-month steps, 9 columns)
# Scores: discrete values; lookup snaps to nearest row.
# M1 uses mock values — real normative data swapped in later.

LOOKUP: dict[str, dict[float, dict[float, float]]] = {
    "kinesthesis": {
        2.0: {-3.0: -2.5, -1.0: -1.2, 0.0: 0.1, 1.0: 1.1, 3.0: 2.2},
        2.5: {-3.0: -2.4, -1.0: -1.1, 0.0: 0.0, 1.0: 1.0, 3.0: 2.1},
        # ... through 6.0
    },
    "finger_identification": { ... },
    "pose_imitation": { ... },
}
```

### `engine.py`

```python
import datetime
from enum import StrEnum

class Classification(StrEnum):
    IN_NORM    = "IN_NORM"
    BELOW_NORM = "BELOW_NORM"
    DISORDER   = "DISORDER"

DISORDER_THRESHOLD   = 2.0
BELOW_NORM_THRESHOLD = 1.0

def calculate_age(birthday: datetime.date, diagnosis_date: datetime.date) -> float:
    """Return child's age at time of diagnosis, rounded to nearest 0.5 yr."""
    ...

def lookup(category_key: str, age: float, score: float) -> float:
    """Snap score to nearest defined row, return normalized value."""
    ...

def classify(normalized: float) -> Classification:
    abs_val = abs(normalized)
    if abs_val >= DISORDER_THRESHOLD:
        return Classification.DISORDER
    if abs_val >= BELOW_NORM_THRESHOLD:
        return Classification.BELOW_NORM
    return Classification.IN_NORM
```

---

## Form & Views

### `forms.py`

- `ChildHeaderForm`:
  - `name` (CharField)
  - `birthday` (DateField, widget=`DateInput(type="date")`, default = today − 4 years)
  - `diagnosis_date` (DateField, widget=`DateInput(type="date")`, default = today)
  - Both date fields render as native HTML `<input type="date">` calendar pickers
- `ScoreEntryForm`: one `FloatField` per category (field name = `category.key`), all optional

### `views.py`

```
GET  /                    → render index.html (blank form, no results)
POST /api/age/            → ChildHeaderForm → render _age_display.html
POST /api/normalize/      → score + age → render _score_result.html (single row)
```

- All FBV
- `/api/normalize/` receives: `category_key`, `score` (float), `age` (float)
- Returns the badge partial for that one category row
- On invalid input: return empty/dash state (no crash)

---

## UI Flow

```
┌─────────────────────────────────────────────────────┐
│ Child name: [_______________]                        │
│ Birthday:   [__/__/____]                            │
│ Diagnosis:  [__/__/____]   Age: 4.5 yrs  ← live    │
└─────────────────────────────────────────────────────┘

┌──────────────────────┬────────┬──────────┬─────────┐
│ Category             │ Score  │ Norm.    │ Result  │
├──────────────────────┼────────┼──────────┼─────────┤
│ Kinesthesis          │ [1.5_] │  +0.5    │ ✓ green │
│ Finger Identification│ [-2.7] │  -1.9    │ ▼ orange│
│ Pose Imitation       │ [____] │   —      │         │
└──────────────────────┴────────┴──────────┴─────────┘
```

**HTMX wiring:**
- Birthday or diagnosis date `change` → `hx-post="/api/age/"` → swaps `#age-display`
- Each score input `input` with `delay:400ms` → `hx-post="/api/normalize/"` → swaps that row's `#result-{key}` span
- Age value piped into each score request via hidden input or `hx-vals`

---

## Tests (TDD order)

### `test_engine.py`

- `classify()` boundary values: −2.0, −1.0, +1.0, +2.0 exact
- `calculate_age()`: basic case, boundary at half-year rounding
- `lookup()` happy path for each category
- `lookup()` snaps to nearest score (not exact match required)

### `test_views.py`

- GET `/` → 200
- POST `/api/age/` valid dates → 200, age displayed
- POST `/api/age/` invalid dates → 422
- POST `/api/normalize/` valid → 200, badge in response
- POST `/api/normalize/` empty score → 200, empty/dash state returned (no 500)

---

## Implementation Order

1. Create app skeleton, register in `INSTALLED_APPS`, wire root URL
2. `categories.py` — 3 categories
3. `tables.py` — mock data, all 3 categories, all 9 age columns
4. `engine.py` — TDD: `classify()` → `calculate_age()` → `lookup()` with snap logic
5. `forms.py`
6. `views.py` — 3 endpoints
7. `index.html` — layout with header section + score table shell
8. `_age_display.html` + `_score_result.html` partials
9. Wire HTMX attributes in template
10. Manual smoke test in browser

---

## Resolved Design Decisions

- **Categories (initial set):** Kinesthesis, Finger Identification, Pose Imitation
- **Age range:** 2.0 – 6.0 years, step = 0.5 → 9 columns
- **Age calculation:** child's age at time of diagnosis (`diagnosis_date − birthday`), rounded to nearest 0.5 yr
- **Date defaults:** `diagnosis_date` = today; `birthday` = today − 4 years
- **Date widgets:** native `<input type="date">` calendar pickers (no JS datepicker library needed)
- **Score lookup:** snap to nearest defined row (no interpolation)
- **Table values:** mock for M1, real normative data swapped in later
- **Live feedback:** per-field HTMX on `input` with 400 ms delay, no submit button needed
