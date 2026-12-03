from django.urls import path

from apps.alerts.views import FavoriteDetailView, FavoriteListCreateView

urlpatterns = [
    path("", FavoriteListCreateView.as_view(), name="favorite-list"),
    path("<uuid:pk>/", FavoriteDetailView.as_view(), name="favorite-detail"),
]
