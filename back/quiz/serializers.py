from rest_framework import serializers
from .models import Quiz, QuizQuestion, QuizAttempt, QuizAnswer
from news.models import Article


class QuizQuestionSerializer(serializers.ModelSerializer):
    """퀴즈 문제 시리얼라이저"""
    
    class Meta:
        model = QuizQuestion
        fields = ['id', 'question', 'question_type', 'options', 'order_num']


class QuizQuestionDetailSerializer(serializers.ModelSerializer):
    """퀴즈 문제 상세 (정답 포함)"""
    
    class Meta:
        model = QuizQuestion
        fields = ['id', 'question', 'question_type', 'options', 'correct_answer', 'explanation', 'order_num']


class QuizListSerializer(serializers.ModelSerializer):
    """퀴즈 목록 시리얼라이저"""
    
    article_title = serializers.CharField(source='article.title', read_only=True)
    category_name = serializers.CharField(source='article.category.name', read_only=True)
    is_completed = serializers.SerializerMethodField()
    best_score = serializers.SerializerMethodField()
    
    class Meta:
        model = Quiz
        fields = [
            'id', 'title', 'article_title', 'category_name',
            'total_questions', 'is_completed', 'best_score', 'created_at'
        ]
    
    def get_is_completed(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return QuizAttempt.objects.filter(
                user=request.user,
                quiz=obj,
                completed_at__isnull=False
            ).exists()
        return False
    
    def get_best_score(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            attempt = QuizAttempt.objects.filter(
                user=request.user,
                quiz=obj,
                completed_at__isnull=False
            ).order_by('-score').first()
            
            return attempt.score if attempt else None
        return None


class QuizDetailSerializer(serializers.ModelSerializer):
    """퀴즈 상세 (문제 포함)"""
    
    questions = QuizQuestionSerializer(many=True, read_only=True)
    article_title = serializers.CharField(source='article.title', read_only=True)
    
    class Meta:
        model = Quiz
        fields = ['id', 'title', 'article_title', 'total_questions', 'questions', 'created_at']


class QuizAnswerSerializer(serializers.Serializer):
    """퀴즈 답안 제출"""
    
    question_id = serializers.IntegerField()
    answer = serializers.CharField(max_length=10)


class QuizSubmitSerializer(serializers.Serializer):
    """퀴즈 제출"""
    
    answers = serializers.ListField(
        child=QuizAnswerSerializer()
    )


class QuizAttemptSerializer(serializers.ModelSerializer):
    """퀴즈 시도 기록"""
    
    quiz_title = serializers.CharField(source='quiz.title', read_only=True)
    
    class Meta:
        model = QuizAttempt
        fields = [
            'id', 'quiz_title', 'score', 'correct_count', 
            'total_count', 'exp_earned', 'retry_count',
            'started_at', 'completed_at'
        ]
        read_only_fields = fields


class QuizResultSerializer(serializers.Serializer):
    """퀴즈 결과"""
    
    attempt_id = serializers.IntegerField()
    score = serializers.IntegerField()
    correct_count = serializers.IntegerField()
    total_count = serializers.IntegerField()
    exp_earned = serializers.IntegerField()
    retry_count = serializers.IntegerField()
    questions = serializers.ListField()
