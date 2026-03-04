from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

app_name = 'accounts'

urlpatterns = [
    # 인증
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('check-email/', views.check_email, name='check_email'),
    path('reset-password/', views.ResetPasswordView.as_view(), name='reset_password'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # 사용자 프로필
    path('user/profile/', views.ProfileView.as_view(), name='profile'),
    path('user/password/', views.ChangePasswordView.as_view(), name='change_password'),
    path('user/delete/', views.DeleteAccountView.as_view(), name='delete_account'),
    
    # 출석 및 경험치
    path('user/attendance/', views.AttendanceView.as_view(), name='attendance'),
    path('user/experience/', views.ExperienceLogView.as_view(), name='experience'),
]