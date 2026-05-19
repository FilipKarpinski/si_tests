import datetime
from http import HTTPStatus

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from apps.assessments.forms import (
    DEFAULT_CHILD_AGE_YEARS,
    AgeDatesForm,
    ChildHeaderForm,
)
from apps.assessments.scoring.categories import CATEGORIES
from apps.assessments.scoring.engine import calculate_age, classify, lookup


def index(request: HttpRequest) -> HttpResponse:
    today = datetime.datetime.now(tz=datetime.UTC).date()
    birthday_default = today.replace(year=today.year - DEFAULT_CHILD_AGE_YEARS)
    default_age = calculate_age(birthday_default, today)
    return render(
        request,
        "assessments/index.html",
        {
            "form": ChildHeaderForm(),
            "categories": CATEGORIES,
            "default_age": default_age,
        },
    )


def api_age(request: HttpRequest) -> HttpResponse:
    if request.method != "POST":
        return HttpResponse(status=HTTPStatus.METHOD_NOT_ALLOWED)

    form = AgeDatesForm(request.POST)
    if not form.is_valid():
        return HttpResponse(status=HTTPStatus.UNPROCESSABLE_ENTITY)

    age = calculate_age(
        form.cleaned_data["birthday"],
        form.cleaned_data["diagnosis_date"],
    )
    return render(request, "assessments/_age_display.html", {"age": age})


def api_normalize(request: HttpRequest) -> HttpResponse:
    if request.method != "POST":
        return HttpResponse(status=HTTPStatus.METHOD_NOT_ALLOWED)

    category_key = request.POST.get("category_key", "")
    age_raw = request.POST.get("age", "")
    score_raw = request.POST.get("score", "")

    try:
        age = float(age_raw)
        score = float(score_raw)
        normalized = lookup(category_key, age, score)
        classification = classify(normalized)
    except (ValueError, KeyError):
        return render(request, "assessments/_score_result.html", {"result": None})

    return render(
        request,
        "assessments/_score_result.html",
        {
            "result": {
                "category_key": category_key,
                "normalized": normalized,
                "classification": classification,
            },
        },
    )
