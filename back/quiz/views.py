from rest_framework import status, generics
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone
from django.conf import settings
import json
from django.db.models import Sum

from .models import Quiz, QuizQuestion, QuizAttempt, QuizAnswer
from .serializers import (
    QuizListSerializer, 
    QuizDetailSerializer, 
    QuizSubmitSerializer,
    QuizResultSerializer
)
from accounts.models import ExperienceLog
from news.models import Article
from .utils import create_quiz_for_article

from openai import OpenAI
client = OpenAI(api_key=settings.OPENAI_API_KEY)


# ============================================
# 퀴즈 목록 및 생성
# ============================================

class QuizListCreateView(generics.ListCreateAPIView):
    """퀴즈 목록 및 생성"""
    serializer_class = QuizListSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        """사용자의 관심 분야 기반 퀴즈 목록"""
        user = self.request.user
        category = self.request.query_params.get('category')
        queryset = Quiz.objects.select_related('article', 'article__category')

        if category:
            queryset = queryset.filter(article__category__name=category)
        elif user.is_authenticated:
            interests = user.interests.values_list('category_id', flat=True)
            if interests:
                queryset = queryset.filter(article__category_id__in=interests)

        return queryset.order_by('-created_at')

    def post(self, request):
        """퀴즈 자동 생성"""



# ============================================
# 퀴즈 시작
# ============================================

class QuizDetailView(APIView):
    """퀴즈 시작"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request, pk):
        try:
            quiz = Quiz.objects.prefetch_related('questions').get(pk=pk)
        except Quiz.DoesNotExist:
            return Response({'error': '퀴즈를 찾을 수 없습니다'}, status=404)
        
        attempt_id = None
            
        if request.user.is_authenticated:
            ongoing_attempt = QuizAttempt.objects.filter(
                user=request.user,
                quiz=quiz,
                completed_at__isnull=True
            ).first()

            if not ongoing_attempt:
                # 이미 완료한 적이 있는지 확인!
                previous_attempts_count = QuizAttempt.objects.filter(
                    user=request.user,
                    quiz=quiz,
                    completed_at__isnull=False
                ).count()
                
                # 이미 완료한 적 있으면 retry_count=1!
                retry_count = 1 if previous_attempts_count > 0 else 0
                
                ongoing_attempt = QuizAttempt.objects.create(
                    user=request.user,
                    quiz=quiz,
                    total_count=quiz.total_questions,
                    retry_count=retry_count
                )

            attempt_id = ongoing_attempt.id

        serializer = QuizDetailSerializer(quiz)
        data = serializer.data
        data['attempt_id'] = attempt_id

        return Response(data)

# ============================================
# 퀴즈 제출
# ============================================

class QuizSubmitView(APIView):
    """퀴즈 제출"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request, pk):
        try:
            quiz = Quiz.objects.get(pk=pk)
        except Quiz.DoesNotExist:
            return Response({'error': '퀴즈를 찾을 수 없습니다'}, status=404)
        
        attempt = QuizAttempt.objects.filter(
            user=request.user,
            quiz=quiz,
            completed_at__isnull=True
        ).first()
        
        if not attempt:
            return Response({'error': '진행 중인 퀴즈가 없습니다'}, status=400)
        
        serializer = QuizSubmitSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        
        answers = serializer.validated_data['answers']
        correct_count = 0
        newly_correct_count = 0
        
        # 첫 시도에서 맞춘 문제 ID 가져오기 (재시험인 경우)
        previously_correct_ids = set()
        if attempt.retry_count > 0:
            # retry_count가 0보다 크면 이전 모든 시도에서 맞춘 문제들 가져오기
            previously_correct_ids = set(
                QuizAnswer.objects.filter(
                    attempt__user=request.user,
                    attempt__quiz=quiz,
                    attempt__completed_at__isnull=False,
                    is_correct=True
                ).values_list('question_id', flat=True).distinct()
            )
        
        for answer_data in answers:
            question_id = answer_data['question_id']
            user_answer = answer_data['answer']
            
            try:
                question = QuizQuestion.objects.get(id=question_id, quiz=quiz)
            except QuizQuestion.DoesNotExist:
                continue
            
            # O/X 문제는 A→O, B→X로 변환
            if question.question_type == 'ox':
                if user_answer == 'A':
                    user_answer = 'O'
                elif user_answer == 'B':
                    user_answer = 'X'
            
            is_correct = (user_answer == question.correct_answer)
            
            if is_correct:
                correct_count += 1
                
                # 새로 맞춘 문제인지 체크
                if question.id not in previously_correct_ids:
                    newly_correct_count += 1
            
            QuizAnswer.objects.create(
                attempt=attempt,
                question=question,
                user_answer=user_answer,
                is_correct=is_correct,
                is_retry=(attempt.retry_count > 0)
            )
        
        attempt.correct_count = correct_count
        attempt.total_count = quiz.total_questions
        attempt.score = attempt.calculate_score()
        
        # 경험치 계산: 직접 계산
        if attempt.retry_count == 0:
            # 첫 시도
            exp_earned = correct_count * 5
            if correct_count == quiz.total_questions:
                exp_earned += 5  # 보너스
        else:
            # 재시험: 새로 맞춘 문제만
            exp_earned = newly_correct_count * 5
        
        attempt.exp_earned = exp_earned
        attempt.completed_at = timezone.now()
        attempt.save()
        
        # 경험치 부여
        if exp_earned > 0:
            request.user.add_experience(exp_earned)
            
            log_type = 'quiz_retry' if attempt.retry_count > 0 else 'quiz_correct'
            ExperienceLog.objects.create(
                user=request.user,
                type=log_type,
                amount=exp_earned,
                description=f'퀴즈 완료: {quiz.title}',
                metadata={
                    'quiz_id': quiz.id,
                    'attempt_id': attempt.id,
                    'score': attempt.score,
                    'newly_correct': newly_correct_count if attempt.retry_count > 0 else correct_count
                }
            )
        
        total_exp_from_quiz = QuizAttempt.objects.filter(
            user=request.user,
            quiz=quiz,
            completed_at__isnull=False
        ).aggregate(total=Sum('exp_earned'))['total'] or 0
        
        return Response({
            'status': 'success',
            'attempt_id': attempt.id,
            'score': attempt.score,
            'correct_count': correct_count,
            'total_count': quiz.total_questions,
            'exp_earned': exp_earned,
            'total_exp_from_quiz': total_exp_from_quiz,
            'message': '퀴즈가 제출되었습니다'
        })

# ============================================
# 퀴즈 결과 조회
# ============================================

class QuizResultView(APIView):
    """퀴즈 결과 조회"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request, pk):
        try:
            quiz = Quiz.objects.get(pk=pk)
        except Quiz.DoesNotExist:
            return Response({'error': '퀴즈를 찾을 수 없습니다'}, status=404)
        
        attempt = QuizAttempt.objects.filter(
            user=request.user,
            quiz=quiz,
            completed_at__isnull=False
        ).order_by('-completed_at').first()
        
        if not attempt:
            return Response({'error': '완료된 퀴즈가 없습니다'}, status=404)
        
        answers = QuizAnswer.objects.filter(attempt=attempt).select_related('question')
        
        questions_data = []
        for answer in answers:
            question = answer.question
            questions_data.append({
                'question_id': question.id,
                'question': question.question,
                'options': question.options,
                'user_answer': answer.user_answer,
                'correct_answer': question.correct_answer,
                'is_correct': answer.is_correct,
                'explanation': question.explanation
            })
        
        result_data = {
            'attempt_id': attempt.id,
            'score': attempt.score,
            'correct_count': attempt.correct_count,
            'total_count': attempt.total_count,
            'exp_earned': attempt.exp_earned,
            'retry_count': attempt.retry_count,
            'questions': questions_data
        }
        
        serializer = QuizResultSerializer(data=result_data)
        serializer.is_valid()
        
        return Response(serializer.data)


# ============================================
# 퀴즈 재시험
# ============================================

class QuizRetryView(APIView):
    """퀴즈 재시험"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request, pk):
        try:
            quiz = Quiz.objects.prefetch_related('questions').get(pk=pk)  # 👈 추가!
        except Quiz.DoesNotExist:
            return Response({'error': '퀴즈를 찾을 수 없습니다'}, status=404)
        
        previous_attempts = QuizAttempt.objects.filter(
            user=request.user,
            quiz=quiz,
            completed_at__isnull=False
        ).count()
        
        if previous_attempts == 0:
            return Response({'error': '먼저 퀴즈를 완료해야 합니다'}, status=400)
        
        QuizAttempt.objects.filter(
            user=request.user,
            quiz=quiz,
            completed_at__isnull=True
        ).delete()
        
        attempt = QuizAttempt.objects.create(
            user=request.user,
            quiz=quiz,
            total_count=quiz.total_questions,
            retry_count=1
        )
        
        # 퀴즈 데이터도 함께 반환!
        from .serializers import QuizDetailSerializer
        serializer = QuizDetailSerializer(quiz)
        
        data = serializer.data
        data['attempt_id'] = attempt.id
        
        return Response(data)