from django.urls import path

from apps.news.views import NewsArticleListView, NewsSourceListView

urlpatterns = [
    path("", NewsArticleListView.as_view(), name="news-list"),
    path("sources/", NewsSourceListView.as_view(), name="news-sources"),
]
