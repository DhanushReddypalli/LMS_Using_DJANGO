from django.contrib.auth import get_user_model
from django.db.models import Count
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from lms.models import Assignment, Course, Material, Notification, Role, Student, Trainer, User, Video
from lms.serializers import (
    AssignmentSerializer,
    CourseSerializer,
    MaterialSerializer,
    NotificationSerializer,
    StudentSerializer,
    StudentWriteSerializer,
    TrainerSerializer,
    TrainerWriteSerializer,
    UserSerializer,
    VideoSerializer,
)
from lms.utils.authorization import IsAdmin

User = get_user_model()


class AdminProfileView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        return Response(UserSerializer(request.user).data)


class AdminDashboardView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        data = {
            "trainers_count": Trainer.objects.count(),
            "students_count": Student.objects.count(),
            "courses_count": Course.objects.count(),
            "assignments_count": Assignment.objects.count(),
        }
        return Response(data)


class AdminTrainerListCreateView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        rows = Trainer.objects.select_related("user").all()
        return Response(TrainerSerializer(rows, many=True).data)

    def post(self, request):
        raw = dict(request.data)
        user_name = raw.pop("user_name", None)
        password = raw.pop("password", None)
        if not user_name or not password:
            return Response(
                {"detail": "user_name and password are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if User.objects.filter(user_name=user_name).exists():
            return Response({"detail": "user_name already exists"}, status=status.HTTP_400_BAD_REQUEST)
        ser = TrainerWriteSerializer(data=raw)
        ser.is_valid(raise_exception=True)
        user = User.objects.create_user(user_name=user_name, password=password, role=Role.TRAINER)
        Trainer.objects.create(user=user, **ser.validated_data)
        row = Trainer.objects.select_related("user").get(pk=user.pk)
        return Response(TrainerSerializer(row).data, status=status.HTTP_201_CREATED)


class AdminTrainerDetailView(APIView):
    permission_classes = [IsAdmin]

    def get_object(self, user_id):
        return Trainer.objects.select_related("user").get(pk=user_id)

    def get(self, request, user_id):
        row = self.get_object(user_id)
        return Response(TrainerSerializer(row).data)

    def patch(self, request, user_id):
        row = self.get_object(user_id)
        ser = TrainerWriteSerializer(row, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        row.refresh_from_db()
        return Response(TrainerSerializer(row).data)


class AdminStudentListCreateView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        rows = Student.objects.select_related("user").all()
        return Response(StudentSerializer(rows, many=True).data)

    def post(self, request):
        raw = dict(request.data)
        user_name = raw.pop("user_name", None)
        password = raw.pop("password", None)
        if not user_name or not password:
            return Response(
                {"detail": "user_name and password are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if User.objects.filter(user_name=user_name).exists():
            return Response({"detail": "user_name already exists"}, status=status.HTTP_400_BAD_REQUEST)
        ser = StudentWriteSerializer(data=raw)
        ser.is_valid(raise_exception=True)
        user = User.objects.create_user(user_name=user_name, password=password, role=Role.STUDENT)
        Student.objects.create(user=user, **ser.validated_data)
        row = Student.objects.select_related("user").get(pk=user.pk)
        return Response(StudentSerializer(row).data, status=status.HTTP_201_CREATED)


class AdminStudentDetailView(APIView):
    permission_classes = [IsAdmin]

    def get_object(self, user_id):
        return Student.objects.select_related("user").get(pk=user_id)

    def get(self, request, user_id):
        row = self.get_object(user_id)
        return Response(StudentSerializer(row).data)

    def patch(self, request, user_id):
        row = self.get_object(user_id)
        ser = StudentWriteSerializer(row, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        row.refresh_from_db()
        return Response(StudentSerializer(row).data)


class AdminCourseListCreateView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        rows = Course.objects.all()
        return Response(CourseSerializer(rows, many=True).data)

    def post(self, request):
        ser = CourseSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data, status=status.HTTP_201_CREATED)


class AdminAnalyticsView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        by_domain = (
            Course.objects.values("domain")
            .annotate(course_count=Count("id"))
            .order_by("domain")
        )
        return Response(
            {
                "courses_by_domain": list(by_domain),
                "users_by_role": {
                    "admin": User.objects.filter(role=Role.ADMIN).count(),
                    "trainer": User.objects.filter(role=Role.TRAINER).count(),
                    "student": User.objects.filter(role=Role.STUDENT).count(),
                },
            }
        )


class AdminStaticPageView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request, page):
        pages = {
            "about": {
                "title": "About LMS",
                "content": "Learning management system — admin view.",
            },
            "contact": {
                "title": "Contact",
                "email": "support@example.com",
                "phone": "+1-555-0100",
            },
            "material": {"title": "Materials", "description": "Browse materials from Course management."},
            "video": {"title": "Videos", "description": "Browse videos from Course content."},
        }
        if page not in pages:
            return Response({"detail": "Unknown page"}, status=status.HTTP_404_NOT_FOUND)
        return Response(pages[page])


class AdminNotificationListView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        rows = Notification.objects.filter(user=request.user)[:50]
        return Response(NotificationSerializer(rows, many=True).data)


class AdminSettingsView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        return Response(
            {
                "theme": "system",
                "email_notifications": True,
                "language": "en",
            }
        )

    def patch(self, request):
        return Response(
            {
                "theme": request.data.get("theme", "system"),
                "email_notifications": request.data.get("email_notifications", True),
                "language": request.data.get("language", "en"),
            }
        )


class AdminContentBrowseView(APIView):
    """Aggregate materials/videos for admin material/video pages."""

    permission_classes = [IsAdmin]

    def get(self, request, kind):
        if kind == "materials":
            rows = Material.objects.select_related("course").all()
            return Response(MaterialSerializer(rows, many=True, context={"request": request}).data)
        if kind == "videos":
            rows = Video.objects.select_related("course").all()
            return Response(VideoSerializer(rows, many=True, context={"request": request}).data)
        return Response({"detail": "invalid kind"}, status=status.HTTP_400_BAD_REQUEST)
