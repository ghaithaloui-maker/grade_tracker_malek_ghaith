from django.urls import path
from . import views

urlpatterns = [
    # Subjects
    path('', views.subject_list, name='subject_list'),
    path('subject/new/', views.subject_create, name='subject_create'),
    path('subject/<int:pk>/', views.subject_detail, name='subject_detail'),
    path('subject/<int:pk>/edit/', views.subject_update, name='subject_update'),
    path('subject/<int:pk>/delete/', views.subject_delete, name='subject_delete'),

    # Grades
    path('notes/', views.grade_list, name='grade_list'),
    path('notes/new/', views.grade_create, name='grade_create'),
    path('notes/new/<int:subject_pk>/', views.grade_create, name='grade_create_for_subject'),
    path('notes/<int:pk>/edit/', views.grade_update, name='grade_update'),
    path('notes/<int:pk>/delete/', views.grade_delete, name='grade_delete'),
]
