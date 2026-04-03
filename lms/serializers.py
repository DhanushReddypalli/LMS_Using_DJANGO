from rest_framework import serializers

from lms.models import Assignment, Course, Material, Notification, Student, Trainer, TrainingSession, User, Video
from lms.models import StudentCourseProgress


class UserSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source="id", read_only=True)

    class Meta:
        model = User
        fields = ("user_id", "user_name", "role")


class TrainerSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source="user.pk", read_only=True)

    class Meta:
        model = Trainer
        fields = ("user_id", "name", "email", "mobile", "domain")


class TrainerWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Trainer
        fields = ("name", "email", "mobile", "domain")


class StudentSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source="user.pk", read_only=True)

    class Meta:
        model = Student
        fields = ("user_id", "name", "email", "mobile", "domain")


class StudentWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = ("name", "email", "mobile", "domain")


class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ("id", "title", "description", "domain", "created_at")
        read_only_fields = ("id", "created_at")


class StudentProgressSerializer(serializers.ModelSerializer):
    course_title = serializers.CharField(source="course.title", read_only=True)

    class Meta:
        model = StudentCourseProgress
        fields = ("course", "course_title", "percent_complete", "updated_at")


class MaterialSerializer(serializers.ModelSerializer):
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = Material
        fields = ("id", "course", "title", "s3_key", "file_name", "created_at", "download_url")

    def get_download_url(self, obj):
        request = self.context.get("request")
        if request and request.query_params.get("presign") == "1":
            from lms.utils.aws_s3 import presigned_get_url

            try:
                return presigned_get_url(obj.s3_key)
            except Exception:
                return None
        return None


class VideoSerializer(serializers.ModelSerializer):
    stream_url = serializers.SerializerMethodField()

    class Meta:
        model = Video
        fields = ("id", "course", "title", "s3_key", "file_name", "created_at", "stream_url")

    def get_stream_url(self, obj):
        request = self.context.get("request")
        if request and request.query_params.get("presign") == "1":
            from lms.utils.aws_s3 import presigned_get_url

            try:
                return presigned_get_url(obj.s3_key)
            except Exception:
                return None
        return None


class AssignmentSerializer(serializers.ModelSerializer):
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = Assignment
        fields = (
            "id",
            "course",
            "title",
            "description",
            "s3_key",
            "file_name",
            "due_at",
            "created_at",
            "download_url",
        )

    def get_download_url(self, obj):
        if not obj.s3_key:
            return None
        request = self.context.get("request")
        if request and request.query_params.get("presign") == "1":
            from lms.utils.aws_s3 import presigned_get_url

            try:
                return presigned_get_url(obj.s3_key)
            except Exception:
                return None
        return None


class TrainingSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainingSession
        fields = (
            "id",
            "trainer",
            "course",
            "title",
            "starts_at",
            "ends_at",
            "secret_token",
            "created_at",
        )
        read_only_fields = ("secret_token",)


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ("id", "title", "body", "read", "created_at")
