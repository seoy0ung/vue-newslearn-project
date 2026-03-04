from django.contrib import admin
from .models import Quiz, QuizQuestion, QuizAttempt, QuizAnswer


class QuizQuestionInline(admin.TabularInline):
    model = QuizQuestion
    extra = 0
    fields = ['order_num', 'question', 'question_type', 'correct_answer']


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'article', 'total_questions', 'created_at']
    list_filter = ['created_at', 'article__category']
    search_fields = ['title', 'article__title']
    date_hierarchy = 'created_at'
    inlines = [QuizQuestionInline]


@admin.register(QuizQuestion)
class QuizQuestionAdmin(admin.ModelAdmin):
    list_display = ['quiz', 'order_num', 'question', 'question_type', 'correct_answer']
    list_filter = ['question_type', 'quiz__article__category']
    search_fields = ['question', 'quiz__title']


class QuizAnswerInline(admin.TabularInline):
    model = QuizAnswer
    extra = 0
    fields = ['question', 'user_answer', 'is_correct']
    readonly_fields = ['question', 'user_answer', 'is_correct']


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ['user', 'quiz', 'score', 'correct_count', 'total_count', 'retry_count', 'completed_at']
    list_filter = ['completed_at', 'retry_count', 'quiz__article__category']
    search_fields = ['user__email', 'user__nickname', 'quiz__title']
    date_hierarchy = 'completed_at'
    inlines = [QuizAnswerInline]
    
    readonly_fields = ['started_at', 'completed_at']


@admin.register(QuizAnswer)
class QuizAnswerAdmin(admin.ModelAdmin):
    list_display = ['attempt', 'question', 'user_answer', 'is_correct', 'is_retry']
    list_filter = ['is_correct', 'is_retry']
    search_fields = ['attempt__user__email', 'question__question']
