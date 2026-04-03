"""Admin API routes — maps to admin module requirements."""

from django.urls import path

from lms.views_admin import (
    AdminAnalyticsView,
    AdminContentBrowseView,
    AdminCourseListCreateView,
    AdminDashboardView,
    AdminNotificationListView,
    AdminProfileView,
    AdminSettingsView,
    AdminStaticPageView,
    AdminStudentDetailView,
    AdminStudentListCreateView,
    AdminTrainerDetailView,
    AdminTrainerListCreateView,
)

urlpatterns = [
    path("profile/", AdminProfileView.as_view(), name="admin-profile"),
    path("dashboard/", AdminDashboardView.as_view(), name="admin-dashboard"),
    path("trainers/", AdminTrainerListCreateView.as_view(), name="admin-trainers"),
    path("trainers/<int:user_id>/", AdminTrainerDetailView.as_view(), name="admin-trainer-detail"),
    path("students/", AdminStudentListCreateView.as_view(), name="admin-students"),
    path("students/<int:user_id>/", AdminStudentDetailView.as_view(), name="admin-student-detail"),
    path("courses/", AdminCourseListCreateView.as_view(), name="admin-courses"),
    path("analytics/", AdminAnalyticsView.as_view(), name="admin-analytics"),
    path("pages/<slug:page>/", AdminStaticPageView.as_view(), name="admin-static-page"),
    path("notifications/", AdminNotificationListView.as_view(), name="admin-notifications"),
    path("settings/", AdminSettingsView.as_view(), name="admin-settings"),
    path("content/<slug:kind>/", AdminContentBrowseView.as_view(), name="admin-content"),
]
