from django.db import models
from django.conf import settings
from news.models import Article


class Quiz(models.Model):
    """퀴즈"""
    
    article = models.ForeignKey(
        Article, 
        on_delete=models.CASCADE, 
        related_name='quizzes'
    )
    title = models.CharField('제목', max_length=200)
    total_questions = models.IntegerField('총 문제 수', default=5)
    created_at = models.DateTimeField('생성일', auto_now_add=True)
    
    class Meta:
        db_table = 'quizzes'
        ordering = ['-created_at']
        verbose_name = '퀴즈'
        verbose_name_plural = '퀴즈 목록'
        indexes = [
            models.Index(fields=['article']),
        ]
    
    def __str__(self):
        return self.title


class QuizQuestion(models.Model):
    """퀴즈 문제"""
    
    QUESTION_TYPE_CHOICES = [
        ('multiple_choice', '객관식'),
        ('ox', 'O/X'),
    ]
    
    quiz = models.ForeignKey(
        Quiz, 
        on_delete=models.CASCADE, 
        related_name='questions'
    )
    
    question = models.TextField('문제')
    question_type = models.CharField(
        '문제 유형', 
        max_length=20, 
        choices=QUESTION_TYPE_CHOICES,
        default='multiple_choice'
    )
    options = models.JSONField('선택지', help_text='["선택지1", "선택지2", ...]')
    correct_answer = models.CharField('정답', max_length=10, help_text='A, B, C, D 또는 O, X')
    explanation = models.TextField('해설', blank=True)
    order_num = models.IntegerField('순서')
    
    class Meta:
        db_table = 'quiz_questions'
        ordering = ['quiz', 'order_num']
        verbose_name = '퀴즈 문제'
        verbose_name_plural = '퀴즈 문제 목록'
        indexes = [
            models.Index(fields=['quiz', 'order_num']),
        ]
    
    def __str__(self):
        return f"{self.quiz.title} - Q{self.order_num}"


class QuizAttempt(models.Model):
    """퀴즈 시도 기록"""
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='quiz_attempts'
    )
    quiz = models.ForeignKey(
        Quiz, 
        on_delete=models.CASCADE, 
        related_name='attempts'
    )
    
    score = models.IntegerField('점수', help_text='0-100', null=True, blank=True)
    correct_count = models.IntegerField('맞은 개수', default=0)
    total_count = models.IntegerField('전체 개수')
    exp_earned = models.IntegerField('획득 경험치', default=0)
    retry_count = models.IntegerField('재시험 횟수', default=0, help_text='0: 첫 시도, 1: 재시험')
    
    started_at = models.DateTimeField('시작 시각', auto_now_add=True)
    completed_at = models.DateTimeField('완료 시각', null=True, blank=True)
    
    class Meta:
        db_table = 'quiz_attempts'
        ordering = ['-completed_at']
        verbose_name = '퀴즈 시도'
        verbose_name_plural = '퀴즈 시도 목록'
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['quiz']),
            models.Index(fields=['-completed_at']),
        ]
    
    def __str__(self):
        return f"{self.user.nickname} - {self.quiz.title} ({self.score}점)"
    
    def calculate_score(self):
        """점수 계산"""
        if self.total_count == 0:
            return 0
        return int((self.correct_count / self.total_count) * 100)
    
    def calculate_exp(self):
        """경험치 계산"""
        if self.retry_count == 0:
            # 첫 시도: 문제당 5점
            base_exp = self.correct_count * 5
            
            # 전부 맞으면 보너스 5점
            if self.correct_count == self.total_count:
                base_exp += 5
            
            return base_exp  # 전부 맞으면 20점, 아니면 15점
        else:
            # 재시험: 문제당 5점만
            return self.correct_count * 5


class QuizAnswer(models.Model):
    """퀴즈 답안"""
    
    attempt = models.ForeignKey(
        QuizAttempt, 
        on_delete=models.CASCADE, 
        related_name='answers'
    )
    question = models.ForeignKey(
        QuizQuestion, 
        on_delete=models.CASCADE, 
        related_name='user_answers'
    )
    
    user_answer = models.CharField('사용자 답안', max_length=10)
    is_correct = models.BooleanField('정답 여부')
    is_retry = models.BooleanField('재시험 여부', default=False)
    
    class Meta:
        db_table = 'quiz_answers'
        verbose_name = '퀴즈 답안'
        verbose_name_plural = '퀴즈 답안 목록'
        indexes = [
            models.Index(fields=['attempt']),
            models.Index(fields=['question']),
        ]
    
    def __str__(self):
        result = "O" if self.is_correct else "X"
        return f"{self.attempt.user.nickname} - Q{self.question.order_num} ({result})"
