from django.contrib import admin

from lms.models import (
    Assignment,
    Course,
    Material,
    Notification,
    Student,
    StudentCourseProgress,
    Trainer,
    TrainingSession,
    User,
    Video,
)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("id", "user_name", "role", "is_staff", "is_active")
    search_fields = ("user_name",)
    ordering = ("id",)


admin.site.register(Trainer)
admin.site.register(Student)
admin.site.register(Course)
admin.site.register(StudentCourseProgress)
admin.site.register(Material)
admin.site.register(Video)
admin.site.register(Assignment)
admin.site.register(TrainingSession)
admin.site.register(Notification)
