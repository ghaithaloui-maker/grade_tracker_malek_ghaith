from django.contrib import admin
from .models import Subject, Grade


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'user', 'semester', 'coefficient', 'professor']
    list_filter = ['semester', 'user']
    search_fields = ['name', 'code', 'professor']


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ['label', 'subject', 'exam_type', 'value', 'weight', 'date']
    list_filter = ['exam_type', 'subject__semester']
    search_fields = ['label', 'subject__name']
