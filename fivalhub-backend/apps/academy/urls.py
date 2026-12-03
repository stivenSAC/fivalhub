from django.urls import path

from apps.academy.views import (
    AcademyProgressView,
    CourseDetailView,
    CourseListView,
    GlossaryTermDetailView,
    GlossaryTermListView,
)

urlpatterns = [
    path("courses/", CourseListView.as_view(), name="academy-courses"),
    path("courses/<slug:slug>/", CourseDetailView.as_view(), name="academy-course-detail"),
    path("glossary/", GlossaryTermListView.as_view(), name="academy-glossary"),
    path("glossary/<slug:slug>/", GlossaryTermDetailView.as_view(), name="academy-glossary-detail"),
    path("progress/", AcademyProgressView.as_view(), name="academy-progress"),
]
