from django.urls import path

from apps.calendar.views import EconomicEventListView

urlpatterns = [
    path("events/", EconomicEventListView.as_view(), name="calendar-events"),
]
