from http import HTTPStatus

import pytest
from django.test import Client


@pytest.mark.django_db
class TestIndexView:
    def test_get_returns_200(self, client: Client) -> None:
        response = client.get("/")
        assert response.status_code == HTTPStatus.OK

    def test_get_renders_score_inputs(self, client: Client) -> None:
        response = client.get("/")
        assert b"Kinesthesis" in response.content
        assert b"Finger Identification" in response.content
        assert b"Pose Imitation" in response.content

    def test_get_renders_child_header_fields(self, client: Client) -> None:
        response = client.get("/")
        assert b"birthday" in response.content
        assert b"diagnosis_date" in response.content


@pytest.mark.django_db
class TestAgeView:
    def test_valid_dates_returns_200(self, client: Client) -> None:
        response = client.post(
            "/api/age/",
            {"birthday": "2020-01-01", "diagnosis_date": "2024-06-01"},
        )
        assert response.status_code == HTTPStatus.OK

    def test_valid_dates_returns_calculated_age(self, client: Client) -> None:
        response = client.post(
            "/api/age/",
            {"birthday": "2020-01-01", "diagnosis_date": "2024-06-01"},
        )
        assert b"4.5" in response.content

    def test_invalid_dates_returns_422(self, client: Client) -> None:
        response = client.post(
            "/api/age/",
            {"birthday": "not-a-date", "diagnosis_date": "2024-01-01"},
        )
        assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY

    def test_get_returns_405_with_allow_header(self, client: Client) -> None:
        response = client.get("/api/age/")
        assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED
        # RFC 9110 requires a 405 to advertise the methods that are allowed.
        assert response["Allow"] == "POST"


@pytest.mark.django_db
class TestNormalizeView:
    def test_valid_input_returns_200(self, client: Client) -> None:
        response = client.post(
            "/api/normalize/",
            {"category_key": "kinesthesis", "score": "0.0", "age": "4.0"},
        )
        assert response.status_code == HTTPStatus.OK

    def test_valid_input_returns_classification(self, client: Client) -> None:
        response = client.post(
            "/api/normalize/",
            {"category_key": "kinesthesis", "score": "0.0", "age": "4.0"},
        )
        assert (
            b"In norm" in response.content
            or b"Below norm" in response.content
            or b"Disorder" in response.content
        )

    def test_empty_score_returns_200_with_empty_state(self, client: Client) -> None:
        response = client.post(
            "/api/normalize/",
            {"category_key": "kinesthesis", "score": "", "age": "4.0"},
        )
        assert response.status_code == HTTPStatus.OK

    def test_invalid_score_returns_200_with_empty_state(self, client: Client) -> None:
        response = client.post(
            "/api/normalize/",
            {"category_key": "kinesthesis", "score": "abc", "age": "4.0"},
        )
        assert response.status_code == HTTPStatus.OK

    def test_get_returns_405_with_allow_header(self, client: Client) -> None:
        response = client.get("/api/normalize/")
        assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED
        # RFC 9110 requires a 405 to advertise the methods that are allowed.
        assert response["Allow"] == "POST"
