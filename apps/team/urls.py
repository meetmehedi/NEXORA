from django.urls import path

from apps.team import views

app_name = "team"

urlpatterns = [
    path("", views.TeamListView.as_view(), name="list"),
]
