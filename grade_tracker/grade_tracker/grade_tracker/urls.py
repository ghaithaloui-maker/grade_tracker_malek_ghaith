from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from grades import views as grade_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', grade_views.home, name='home'),
    path('dashboard/', grade_views.dashboard, name='dashboard'),
    path('grades/', include('grades.urls')),
    path('login/', auth_views.LoginView.as_view(template_name='grades/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', grade_views.register, name='register'),
]
