from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class Role(models.TextChoices):
    ADMIN = "admin", "Admin"
    TRAINER = "trainer", "Trainer"
    STUDENT = "student", "Student"


class UserManager(BaseUserManager):
    def create_user(self, user_name, password=None, role=Role.STUDENT, **extra):
        if not user_name:
            raise ValueError("user_name is required")
        user = self.model(user_name=user_name, role=role, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, user_name, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("role", Role.ADMIN)
        return self.create_user(user_name, password, **extra)


class User(AbstractBaseUser, PermissionsMixin):
    """Maps to Users table: user_id (pk), user_name, password, role."""

    user_name = models.CharField(max_length=50, unique=True)
    role = models.CharField(max_length=15, choices=Role.choices)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = "user_name"
    REQUIRED_FIELDS: list = []

    class Meta:
        db_table = "users"

    def __str__(self):
        return self.user_name


class Trainer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True, related_name="trainer_profile")
    name = models.CharField(max_length=255)
    email = models.EmailField(max_length=255)
    mobile = models.BigIntegerField()
    domain = models.CharField(max_length=15)

    class Meta:
        db_table = "trainer"


class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True, related_name="student_profile")
    name = models.CharField(max_length=255)
    email = models.EmailField(max_length=255)
    mobile = models.BigIntegerField()
    domain = models.CharField(max_length=15)

    class Meta:
        db_table = "student"


class Course(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    domain = models.CharField(max_length=15)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "course"


class StudentCourseProgress(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="progress_rows")
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    percent_complete = models.PositiveSmallIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "student_course_progress"
        unique_together = [["student", "course"]]


class Material(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="materials")
    title = models.CharField(max_length=255)
    s3_key = models.CharField(max_length=512)
    file_name = models.CharField(max_length=255)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="uploaded_materials")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "material"


class Video(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="videos")
    title = models.CharField(max_length=255)
    s3_key = models.CharField(max_length=512)
    file_name = models.CharField(max_length=255)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="uploaded_videos")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "video"


class Assignment(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="assignments")
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    s3_key = models.CharField(max_length=512, blank=True)
    file_name = models.CharField(max_length=255, blank=True)
    due_at = models.DateTimeField(null=True, blank=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="uploaded_assignments")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "assignment"


class TrainingSession(models.Model):
    """Trainer-led session (session security via secret token)."""

    trainer = models.ForeignKey(Trainer, on_delete=models.CASCADE, related_name="sessions")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="sessions")
    title = models.CharField(max_length=255)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    secret_token = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "training_session"


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=255)
    body = models.TextField(blank=True)
    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notification"
        ordering = ["-created_at"]
