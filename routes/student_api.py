"""Student API routes."""

from django.urls import path

from lms.views_student import (
    StudentAssignmentsView,
    StudentHomeView,
    StudentMaterialsView,
    StudentMyTrainersView,
    StudentNotificationListView,
    StudentVideosView,
)

urlpatterns = [
    path("home/", StudentHomeView.as_view(), name="student-home"),
    path("trainers/", StudentMyTrainersView.as_view(), name="student-trainers"),
    path("materials/", StudentMaterialsView.as_view(), name="student-materials"),
    path("videos/", StudentVideosView.as_view(), name="student-videos"),
    path("assignments/", StudentAssignmentsView.as_view(), name="student-assignments"),
    path("notifications/", StudentNotificationListView.as_view(), name="student-notifications"),
]
