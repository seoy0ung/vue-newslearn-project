from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.conf import settings


class UserManager(BaseUserManager):
    """사용자 매니저"""
    
    def create_user(self, email, password=None, **extra_fields):
        """일반 사용자 생성"""
        if not email:
            raise ValueError('이메일은 필수입니다')
        
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        """관리자 생성"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """사용자 모델"""
    
    DIFFICULTY_CHOICES = [
        (1, '쉬움'),
        (2, '보통'),
        (3, '어려움'),
    ]
    
    email = models.EmailField('이메일', unique=True, max_length=255)
    nickname = models.CharField('닉네임', max_length=50)
    difficulty = models.IntegerField('난이도', choices=DIFFICULTY_CHOICES, default=2)
    
    # 레벨 시스템
    level = models.IntegerField('레벨', default=1)
    experience = models.IntegerField('경험치', default=0)
    next_level_exp = models.IntegerField('다음 레벨 경험치', default=100)
    title = models.CharField('칭호', max_length=50, default='새싹 기자')
    profile_image = models.ImageField('프로필 이미지', upload_to='profile_images/', null=True, blank=True)
    
    # 약관 동의
    terms_agreed = models.BooleanField('서비스 약관 동의', default=False)
    privacy_agreed = models.BooleanField('개인정보 처리방침 동의', default=False)
    
    # Django 기본 필드
    is_active = models.BooleanField('활성 상태', default=True)
    is_staff = models.BooleanField('스태프 권한', default=False)
    
    created_at = models.DateTimeField('가입일', auto_now_add=True)
    updated_at = models.DateTimeField('수정일', auto_now=True)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nickname']
    
    class Meta:
        db_table = 'users'
        verbose_name = '사용자'
        verbose_name_plural = '사용자 목록'
    
    def __str__(self):
        return self.email
    
    def add_experience(self, amount):
        """경험치 추가 및 레벨업 처리"""
        self.experience += amount
        
        # 레벨업 체크
        while self.experience >= self.next_level_exp:
            self.experience -= self.next_level_exp
            self.level += 1
            self.next_level_exp = settings.LEVEL_CONFIG['EXP_PER_LEVEL']
            
            # 칭호 업데이트
            titles = settings.LEVEL_CONFIG['TITLES']
            for level_threshold in sorted(titles.keys(), reverse=True):
                if self.level >= level_threshold:
                    self.title = titles[level_threshold]
                    break
        
        self.save()
        return self.level


class Attendance(models.Model):
    """출석 체크"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attendances')
    attendance_date = models.DateField('출석 날짜')
    streak_count = models.IntegerField('연속 출석', default=1)
    exp_earned = models.IntegerField('획득 경험치', default=10)
    created_at = models.DateTimeField('생성일', auto_now_add=True)
    
    class Meta:
        db_table = 'attendance'
        unique_together = ('user', 'attendance_date')
        ordering = ['-attendance_date']
        verbose_name = '출석'
        verbose_name_plural = '출석 기록'
    
    def __str__(self):
        return f"{self.user.nickname} - {self.attendance_date}"


class ExperienceLog(models.Model):
    """경험치 획득 로그"""
    
    TYPE_CHOICES = [
        ('attendance', '출석'),
        ('article_read', '기사 읽기'),
        ('quiz_correct', '퀴즈 정답'),
        ('quiz_retry', '퀴즈 재시험'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='experience_logs')
    type = models.CharField('타입', max_length=50, choices=TYPE_CHOICES)
    amount = models.IntegerField('경험치 양')
    description = models.TextField('설명', blank=True)
    metadata = models.JSONField('추가 정보', null=True, blank=True)
    created_at = models.DateTimeField('생성일', auto_now_add=True)
    
    class Meta:
        db_table = 'experience_logs'
        ordering = ['-created_at']
        verbose_name = '경험치 로그'
        verbose_name_plural = '경험치 로그 목록'
        indexes = [
            models.Index(fields=['user', 'type']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.nickname} - {self.get_type_display()} +{self.amount}"
