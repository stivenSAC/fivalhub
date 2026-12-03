import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.academy.models import Course, GlossaryTerm, Lesson
from apps.accounts import services as account_services


def _login(email: str, enforce_csrf: bool = False) -> APIClient:
    _user, token = account_services.register_user(
        email=email,
        password="S3cure!Password",
        first_name="Elena",
        last_name="Learner",
        ip_address="127.0.0.1",
        user_agent="pytest",
    )
    account_services.verify_user_email(token)
    api_client = APIClient(enforce_csrf_checks=enforce_csrf)
    assert (
        api_client.post(
            reverse("auth-login"),
            {"email": email, "password": "S3cure!Password"},
            format="json",
        ).status_code
        == 200
    )
    return api_client


@pytest.mark.django_db
def test_academy_courses_glossary_and_user_progress_isolation() -> None:
    course = Course.objects.create(
        slug="investing-101",
        title_es="Inversión 101",
        title_en="Investing 101",
        summary_es="Fundamentos de inversión.",
        summary_en="Investing fundamentals.",
        level=Course.Level.BEGINNER,
        estimated_minutes=20,
        order=1,
        is_published=True,
    )
    Course.objects.create(
        slug="draft-course",
        title_es="Borrador",
        title_en="Draft",
        level=Course.Level.ADVANCED,
        is_published=False,
    )
    l1 = Lesson.objects.create(
        course=course,
        slug="compound-interest",
        title_es="Interés compuesto",
        title_en="Compound interest",
        content_es="Contenido 1",
        content_en="Content 1",
        order=1,
    )
    l2 = Lesson.objects.create(
        course=course,
        slug="diversification",
        title_es="Diversificación",
        title_en="Diversification",
        content_es="Contenido 2",
        content_en="Content 2",
        order=2,
    )
    GlossaryTerm.objects.create(
        slug="pe-ratio",
        term_es="Ratio PER",
        term_en="P/E Ratio",
        short_definition_es="Relación precio sobre beneficio por acción.",
        short_definition_en="Price to earnings per share ratio.",
        category="VALUATION",
        is_published=True,
    )

    anon = APIClient()

    # Public courses
    courses = anon.get(reverse("academy-courses")).json()
    assert len(courses) == 1
    assert courses[0]["slug"] == "investing-101"
    assert courses[0]["lessons_count"] == 2

    assert anon.get(reverse("academy-courses"), {"level": "INVALID"}).status_code == 400
    assert anon.get(reverse("academy-course-detail", kwargs={"slug": "draft-course"})).status_code == 404

    detail = anon.get(reverse("academy-course-detail", kwargs={"slug": "investing-101"})).json()
    assert len(detail["lessons"]) == 2

    # Public glossary + tooltip lookup
    terms = anon.get(reverse("academy-glossary"), {"q": "PER"}).json()
    assert len(terms) == 1 and terms[0]["slug"] == "pe-ratio"
    term_detail = anon.get(reverse("academy-glossary-detail", kwargs={"slug": "pe-ratio"}))
    assert term_detail.status_code == 200
    assert anon.get(reverse("academy-glossary-detail", kwargs={"slug": "missing"})).status_code == 404

    # Progress requires authentication
    assert anon.get(reverse("academy-progress")).status_code == 401
    assert (
        anon.post(
            reverse("academy-progress"),
            {"lesson_id": str(l1.id), "is_completed": True},
            format="json",
        ).status_code
        == 401
    )

    # Authenticated progress tracking + user isolation
    client_a = _login("acad-a@example.com")
    client_b = _login("acad-b@example.com")

    p1 = client_a.post(
        reverse("academy-progress"),
        {"lesson_id": str(l1.id), "is_completed": True},
        format="json",
    )
    assert p1.status_code == 200
    assert p1.json()["is_completed"] is True

    summary_a = client_a.get(reverse("academy-progress")).json()
    assert summary_a["completed_lesson_ids"] == [str(l1.id)]
    assert summary_a["courses"][0]["progress_percent"] == "50.00"

    # Complete second lesson -> 100.00%
    client_a.post(
        reverse("academy-progress"),
        {"lesson_id": str(l2.id), "is_completed": True},
        format="json",
    )
    assert client_a.get(reverse("academy-progress")).json()["courses"][0]["progress_percent"] == "100.00"

    # User B has 0% (strict isolation)
    summary_b = client_b.get(reverse("academy-progress")).json()
    assert summary_b["completed_lesson_ids"] == []
    assert summary_b["courses"][0]["progress_percent"] == "0.00"

    # CSRF check
    csrf_client = _login("acad-csrf@example.com", enforce_csrf=True)
    assert (
        csrf_client.post(
            reverse("academy-progress"),
            {"lesson_id": str(l1.id), "is_completed": True},
            format="json",
        ).status_code
        == 403
    )
    token = csrf_client.cookies["csrftoken"].value
    assert (
        csrf_client.post(
            reverse("academy-progress"),
            {"lesson_id": str(l1.id), "is_completed": True},
            format="json",
            HTTP_X_CSRFTOKEN=token,
        ).status_code
        == 200
    )


@pytest.mark.django_db
def test_openapi_schema_includes_academy_endpoints() -> None:
    client = APIClient()
    res = client.get(reverse("schema"), {"format": "json"})
    assert res.status_code == 200
    paths = res.json()["paths"]
    for path in [
        "/api/v1/academy/courses/",
        "/api/v1/academy/courses/{slug}/",
        "/api/v1/academy/glossary/",
        "/api/v1/academy/glossary/{slug}/",
        "/api/v1/academy/progress/",
    ]:
        assert path in paths, f"Missing OpenAPI path: {path}"
