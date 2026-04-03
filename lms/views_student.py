from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from lms.models import Assignment, Course, Material, Notification, Student, Trainer, Video
from lms.serializers import (
    AssignmentSerializer,
    MaterialSerializer,
    NotificationSerializer,
    TrainerSerializer,
    VideoSerializer,
)
from lms.utils.authorization import IsStudent


class StudentHomeView(APIView):
    permission_classes = [IsStudent]

    def get(self, request):
        profile = get_object_or_404(Student, user=request.user)
        return Response(
            {
                "student": {
                    "user_id": profile.user_id,
                    "name": profile.name,
                    "domain": profile.domain,
                }
            }
        )


class StudentMyTrainersView(APIView):
    permission_classes = [IsStudent]

    def get(self, request):
        profile = get_object_or_404(Student, user=request.user)
        rows = Trainer.objects.filter(domain=profile.domain).select_related("user")
        return Response(TrainerSerializer(rows, many=True).data)


class StudentMaterialsView(APIView):
    permission_classes = [IsStudent]

    def get(self, request):
        profile = get_object_or_404(Student, user=request.user)
        course_ids = Course.objects.filter(domain=profile.domain).values_list("id", flat=True)
        rows = Material.objects.filter(course_id__in=course_ids).select_related("course")
        return Response(MaterialSerializer(rows, many=True, context={"request": request}).data)


class StudentVideosView(APIView):
    permission_classes = [IsStudent]

    def get(self, request):
        profile = get_object_or_404(Student, user=request.user)
        course_ids = Course.objects.filter(domain=profile.domain).values_list("id", flat=True)
        rows = Video.objects.filter(course_id__in=course_ids).select_related("course")
        return Response(VideoSerializer(rows, many=True, context={"request": request}).data)


class StudentAssignmentsView(APIView):
    permission_classes = [IsStudent]

    def get(self, request):
        profile = get_object_or_404(Student, user=request.user)
        course_ids = Course.objects.filter(domain=profile.domain).values_list("id", flat=True)
        rows = Assignment.objects.filter(course_id__in=course_ids).select_related("course")
        return Response(AssignmentSerializer(rows, many=True, context={"request": request}).data)


class StudentNotificationListView(APIView):
    permission_classes = [IsStudent]

    def get(self, request):
        rows = Notification.objects.filter(user=request.user)[:50]
        return Response(NotificationSerializer(rows, many=True).data)
