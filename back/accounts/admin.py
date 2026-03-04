from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Attendance, ExperienceLog


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'nickname', 'level', 'experience', 'title', 'is_active', 'created_at']
    list_filter = ['level', 'difficulty', 'is_active', 'created_at']
    search_fields = ['email', 'nickname']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('개인정보', {'fields': ('nickname', 'difficulty')}),
        ('레벨 정보', {'fields': ('level', 'experience', 'next_level_exp', 'title')}),
        ('약관 동의', {'fields': ('terms_agreed', 'privacy_agreed')}),
        ('권한', {'fields': ('is_active', 'is_staff', 'is_superuser')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'nickname', 'password1', 'password2'),
        }),
    )


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['user', 'attendance_date', 'streak_count', 'exp_earned', 'created_at']
    list_filter = ['attendance_date']
    search_fields = ['user__email', 'user__nickname']
    date_hierarchy = 'attendance_date'


@admin.register(ExperienceLog)
class ExperienceLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'type', 'amount', 'description', 'created_at']
    list_filter = ['type', 'created_at']
    search_fields = ['user__email', 'user__nickname', 'description']
    date_hierarchy = 'created_at'
