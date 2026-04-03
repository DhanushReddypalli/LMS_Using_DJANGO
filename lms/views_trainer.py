import secrets

from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from lms.models import (
    Assignment,
    Course,
    Material,
    Student,
    StudentCourseProgress,
    Trainer,
    TrainingSession,
    Video,
)
from lms.serializers import (
    AssignmentSerializer,
    MaterialSerializer,
    StudentProgressSerializer,
    StudentSerializer,
    TrainingSessionSerializer,
    VideoSerializer,
)
from lms.utils.authorization import IsTrainer
from lms.utils.aws_s3 import build_object_key, upload_fileobj


class TrainerHomeView(APIView):
    permission_classes = [IsTrainer]

    def get(self, request):
        profile = get_object_or_404(Trainer, user=request.user)
        materials = Material.objects.filter(uploaded_by=request.user).count()
        videos = Video.objects.filter(uploaded_by=request.user).count()
        assignments = Assignment.objects.filter(uploaded_by=request.user).count()
        sessions = TrainingSession.objects.filter(trainer=profile).count()
        return Response(
            {
                "trainer": {
                    "user_id": profile.user_id,
                    "name": profile.name,
                    "domain": profile.domain,
                },
                "counts": {
                    "materials": materials,
                    "videos": videos,
                    "assignments": assignments,
                    "sessions": sessions,
                },
            }
        )


class TrainerStudentsProgressView(APIView):
    """Students with course progress (filtered by trainer domain)."""

    permission_classes = [IsTrainer]

    def get(self, request):
        profile = get_object_or_404(Trainer, user=request.user)
        course_ids = Course.objects.filter(domain=profile.domain).values_list("id", flat=True)
        progress = (
            StudentCourseProgress.objects.filter(course_id__in=course_ids)
            .select_related("student__user", "course")
        )
        out = []
        for row in progress:
            out.append(
                {
                    "student": StudentSerializer(row.student).data,
                    "progress": StudentProgressSerializer(row).data,
                }
            )
        return Response(out)


class TrainerMaterialListCreateView(APIView):
    permission_classes = [IsTrainer]

    def get(self, request):
        rows = Material.objects.filter(uploaded_by=request.user).select_related("course")
        return Response(MaterialSerializer(rows, many=True, context={"request": request}).data)

    def post(self, request):
        course_id = request.data.get("course_id")
        title = request.data.get("title")
        file = request.FILES.get("file")
        if not all([course_id, title, file]):
            return Response(
                {"detail": "course_id, title, and file are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        course = get_object_or_404(Course, pk=course_id)
        profile = get_object_or_404(Trainer, user=request.user)
        if course.domain != profile.domain:
            return Response({"detail": "course domain mismatch"}, status=status.HTTP_403_FORBIDDEN)
        key = build_object_key(f"materials/{course.id}", file.name)
        upload_fileobj(file, key, content_type=file.content_type)
        row = Material.objects.create(
            course=course,
            title=title,
            s3_key=key,
            file_name=file.name,
            uploaded_by=request.user,
        )
        return Response(
            MaterialSerializer(row, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class TrainerVideoListCreateView(APIView):
    permission_classes = [IsTrainer]

    def get(self, request):
        rows = Video.objects.filter(uploaded_by=request.user).select_related("course")
        return Response(VideoSerializer(rows, many=True, context={"request": request}).data)

    def post(self, request):
        course_id = request.data.get("course_id")
        title = request.data.get("title")
        file = request.FILES.get("file")
        if not all([course_id, title, file]):
            return Response(
                {"detail": "course_id, title, and file are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not str(file.name).lower().endswith(".mp4"):
            return Response({"detail": "Only MP4 files are allowed"}, status=status.HTTP_400_BAD_REQUEST)
        course = get_object_or_404(Course, pk=course_id)
        profile = get_object_or_404(Trainer, user=request.user)
        if course.domain != profile.domain:
            return Response({"detail": "course domain mismatch"}, status=status.HTTP_403_FORBIDDEN)
        key = build_object_key(f"videos/{course.id}", file.name)
        upload_fileobj(file, key, content_type=file.content_type or "video/mp4")
        row = Video.objects.create(
            course=course,
            title=title,
            s3_key=key,
            file_name=file.name,
            uploaded_by=request.user,
        )
        return Response(
            VideoSerializer(row, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class TrainerAssignmentListCreateView(APIView):
    permission_classes = [IsTrainer]

    def get(self, request):
        rows = Assignment.objects.filter(uploaded_by=request.user).select_related("course")
        return Response(AssignmentSerializer(rows, many=True, context={"request": request}).data)

    def post(self, request):
        course_id = request.data.get("course_id")
        title = request.data.get("title")
        if not course_id or not title:
            return Response(
                {"detail": "course_id and title are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        course = get_object_or_404(Course, pk=course_id)
        profile = get_object_or_404(Trainer, user=request.user)
        if course.domain != profile.domain:
            return Response({"detail": "course domain mismatch"}, status=status.HTTP_403_FORBIDDEN)
        file = request.FILES.get("file")
        s3_key = ""
        file_name = ""
        if file:
            key = build_object_key(f"assignments/{course.id}", file.name)
            upload_fileobj(file, key, content_type=file.content_type)
            s3_key = key
            file_name = file.name
        row = Assignment.objects.create(
            course=course,
            title=title,
            description=request.data.get("description", ""),
            s3_key=s3_key,
            file_name=file_name,
            uploaded_by=request.user,
        )
        return Response(
            AssignmentSerializer(row, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class TrainerAssignmentDetailView(APIView):
    permission_classes = [IsTrainer]

    def get_object(self, request, pk):
        row = get_object_or_404(Assignment, pk=pk, uploaded_by=request.user)
        return row

    def get(self, request, pk):
        row = self.get_object(request, pk)
        return Response(AssignmentSerializer(row, context={"request": request}).data)

    def patch(self, request, pk):
        row = self.get_object(request, pk)
        for field in ("title", "description"):
            if field in request.data:
                setattr(row, field, request.data[field])
        if "due_at" in request.data:
            row.due_at = request.data.get("due_at") or None
        row.save()
        return Response(AssignmentSerializer(row, context={"request": request}).data)

    def delete(self, request, pk):
        row = self.get_object(request, pk)
        row.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class TrainerSessionListCreateView(APIView):
    permission_classes = [IsTrainer]

    def get(self, request):
        profile = get_object_or_404(Trainer, user=request.user)
        rows = TrainingSession.objects.filter(trainer=profile).select_related("course")
        return Response(TrainingSessionSerializer(rows, many=True).data)

    def post(self, request):
        profile = get_object_or_404(Trainer, user=request.user)
        course_id = request.data.get("course_id")
        title = request.data.get("title")
        starts_at = request.data.get("starts_at")
        ends_at = request.data.get("ends_at")
        if not all([course_id, title, starts_at, ends_at]):
            return Response(
                {"detail": "course_id, title, starts_at, ends_at are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        course = get_object_or_404(Course, pk=course_id)
        if course.domain != profile.domain:
            return Response({"detail": "course domain mismatch"}, status=status.HTTP_403_FORBIDDEN)
        token = secrets.token_urlsafe(32)
        row = TrainingSession.objects.create(
            trainer=profile,
            course=course,
            title=title,
            starts_at=starts_at,
            ends_at=ends_at,
            secret_token=token,
        )
        return Response(TrainingSessionSerializer(row).data, status=status.HTTP_201_CREATED)


class TrainerSessionVerifyView(APIView):
    """Session security: validate secret token."""

    permission_classes = [IsTrainer]

    def post(self, request):
        secret_token = request.data.get("secret_token")
        if not secret_token:
            return Response({"detail": "secret_token required"}, status=status.HTTP_400_BAD_REQUEST)
        session = TrainingSession.objects.filter(secret_token=secret_token).select_related("course").first()
        if not session:
            return Response({"valid": False}, status=status.HTTP_200_OK)
        profile = get_object_or_404(Trainer, user=request.user)
        ok = session.trainer_id == profile.user_id
        return Response({"valid": ok, "session_id": session.pk if ok else None})
