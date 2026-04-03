"""Trainer API routes."""

from django.urls import path

from lms.views_trainer import (
    TrainerAssignmentDetailView,
    TrainerAssignmentListCreateView,
    TrainerHomeView,
    TrainerMaterialListCreateView,
    TrainerSessionListCreateView,
    TrainerSessionVerifyView,
    TrainerStudentsProgressView,
    TrainerVideoListCreateView,
)

urlpatterns = [
    path("home/", TrainerHomeView.as_view(), name="trainer-home"),
    path("students/progress/", TrainerStudentsProgressView.as_view(), name="trainer-students-progress"),
    path("materials/", TrainerMaterialListCreateView.as_view(), name="trainer-materials"),
    path("videos/", TrainerVideoListCreateView.as_view(), name="trainer-videos"),
    path("assignments/", TrainerAssignmentListCreateView.as_view(), name="trainer-assignments"),
    path("assignments/<int:pk>/", TrainerAssignmentDetailView.as_view(), name="trainer-assignment-detail"),
    path("sessions/", TrainerSessionListCreateView.as_view(), name="trainer-sessions"),
    path("sessions/verify/", TrainerSessionVerifyView.as_view(), name="trainer-sessions-verify"),
]
