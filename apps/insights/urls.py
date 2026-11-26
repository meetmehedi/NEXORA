from django.urls import path

from apps.insights import views

app_name = "insights"

urlpatterns = [
    path("", views.InsightListView.as_view(), name="list"),
    path("category/<slug:slug>/", views.InsightCategoryView.as_view(), name="category"),
    path("tag/<slug:slug>/", views.InsightTagView.as_view(), name="tag"),
    path("<slug:slug>/", views.InsightDetailView.as_view(), name="detail"),
]
