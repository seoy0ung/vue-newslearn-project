from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.utils import timezone
from datetime import date, timedelta
from .models import User, Attendance, ExperienceLog
from .serializers import (
    RegisterSerializer, LoginSerializer, UserSerializer,
    AttendanceSerializer, ExperienceLogSerializer
)
from django.conf import settings


@api_view(['GET'])
@permission_classes([AllowAny])
def check_email(request):
    """이메일 중복 체크"""
    email = request.query_params.get('email')
    
    if not email:
        return Response(
            {'error': '이메일을 입력해주세요'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    exists = User.objects.filter(email=email).exists()
    
    return Response({
        'available': not exists,
        'message': '사용 가능한 이메일입니다' if not exists else '이미 사용 중인 이메일입니다'
    })


class RegisterView(APIView):
    """회원가입"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.save()
            
            # JWT 토큰 생성
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'status': 'success',
                'user_id': user.id,
                'access_token': str(refresh.access_token),
                'refresh_token': str(refresh),
                'message': '회원가입이 완료되었습니다'
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        
        print(f"🔵 로그인 시도: {email}")
        
        user = authenticate(request, email=email, password=password)
        
        if user is not None:
            print(f"✅ 인증 성공: {user.email}")
            
            refresh = RefreshToken.for_user(user)
            
            response_data = {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': UserSerializer(user).data  # 👈 이게 있나요?
            }
            
            print(f"📦 응답 데이터: {response_data.keys()}")
            
            return Response(response_data, status=200)
        else:
            print(f"❌ 인증 실패: {email}")
            return Response(
                {'error': '이메일 또는 비밀번호가 일치하지 않습니다.'}, 
                status=401
            )


class LogoutView(APIView):
    """로그아웃"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh_token')
            token = RefreshToken(refresh_token)
            token.blacklist()
            
            return Response({
                'status': 'success',
                'message': '로그아웃되었습니다'
            })
        except Exception:
            return Response(
                {'error': '로그아웃에 실패했습니다'},
                status=status.HTTP_400_BAD_REQUEST
            )


class ResetPasswordView(APIView):
    """비밀번호 재설정 요청"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        email = request.data.get('email')
        
        if not email:
            return Response(
                {'error': '이메일을 입력해주세요'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = User.objects.get(email=email)
            # TODO: 이메일 발송 로직 구현
            return Response({
                'status': 'success',
                'message': '비밀번호 재설정 이메일이 발송되었습니다'
            })
        except User.DoesNotExist:
            return Response(
                {'error': '해당 이메일로 가입된 계정이 없습니다'},
                status=status.HTTP_404_NOT_FOUND
            )


class ProfileView(APIView):
    """프로필 조회 및 수정"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """프로필 조회"""
        user = request.user
        
        # UserArticle 기반 통계
        from news.models import UserArticle
        from quiz.models import QuizAttempt
        
        quiz_count = QuizAttempt.objects.filter(
        user=user,
        completed_at__isnull=False
        ).values('quiz').distinct().count()
        article_count = UserArticle.objects.filter(user=user, is_read=True).count()
        scrap_count = UserArticle.objects.filter(user=user, is_scraped=True).count()
        
        # 최근 출석 연속 기록
        latest_attendance = user.attendances.first()
        attendance_streak = latest_attendance.streak_count if latest_attendance else 0
        
        # 다음 레벨까지 필요한 경험치
        exp_to_next = user.next_level_exp - user.experience
        exp_progress = (user.experience / user.next_level_exp * 100) if user.next_level_exp > 0 else 0
        
        data = {
            'user_id': user.id,
            'email': user.email,
            'nickname': user.nickname,
            'level': user.level,
            'exp': user.experience,
            'next_level_exp': user.next_level_exp,
            'exp_to_next_level': exp_to_next,
            'exp_progress': round(exp_progress, 1),
            'title': user.title,
            'profile_image': request.build_absolute_uri(user.profile_image.url) if user.profile_image else None,
            'difficulty': user.difficulty,
            'interests': [interest.category.name for interest in user.interests.all()],
            'interest_categories': [interest.category.id for interest in user.interests.all()],  # 👈 추가!
            'stats': {
                'quiz_solved': quiz_count,
                'articles_read': article_count,
                'scraps': scrap_count,
                'attendance_streak': attendance_streak,
            }
        }
        
        return Response(data)
    
    
    def patch(self, request):
        """프로필 수정"""
        user = request.user

        if 'nickname' in request.data:
            user.nickname = request.data['nickname']
        
        if 'difficulty' in request.data:
            difficulty = request.data['difficulty']
            if difficulty in [1, 2, 3]:
                user.difficulty = difficulty

        if 'delete_profile_image' in request.data and request.data['delete_profile_image'] == 'true':
            user.profile_image = None
        elif 'profile_image' in request.FILES:
            user.profile_image = request.FILES['profile_image']
        
        if 'interest_categories' in request.data:
            from news.models import Category, UserInterest
            
            interest_ids = request.data['interest_categories']
            
            # 기존 관심분야 삭제
            user.interests.all().delete()
            
            # 새 관심분야 추가 (ID 기반)
            for category_id in interest_ids:
                try:
                    category = Category.objects.get(id=category_id)
                    UserInterest.objects.create(user=user, category=category)
                except Category.DoesNotExist:
                    pass
        
        user.save()

        return self.get(request)

class ChangePasswordView(APIView):
    """비밀번호 변경"""
    permission_classes = [IsAuthenticated]
    
    def patch(self, request):
        user = request.user
        current_password = request.data.get('current_password')
        new_password = request.data.get('new_password')
        
        if not user.check_password(current_password):
            return Response(
                {'error': '현재 비밀번호가 올바르지 않습니다'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.set_password(new_password)
        user.save()
        
        return Response({
            'status': 'success',
            'message': '비밀번호가 변경되었습니다'
        })


class DeleteAccountView(APIView):
    """회원 탈퇴"""
    permission_classes = [IsAuthenticated]
    
    def delete(self, request):
        user = request.user
        password = request.data.get('password')
        
        if not user.check_password(password):
            return Response(
                {'error': '비밀번호가 올바르지 않습니다'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        user.delete()
        
        return Response({
            'status': 'success',
            'message': '회원 탈퇴가 완료되었습니다'
        })


class AttendanceView(APIView):
    """출석 체크"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        user = request.user
        today = date.today()
        
        # 오늘 이미 출석했는지 확인
        if Attendance.objects.filter(user=user, attendance_date=today).exists():
            return Response(
                {'error': '이미 출석 체크를 완료했습니다'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 어제 출석 기록 확인
        yesterday = today - timedelta(days=1)
        yesterday_attendance = Attendance.objects.filter(
            user=user, 
            attendance_date=yesterday
        ).first()
        
        # 연속 출석 계산
        if yesterday_attendance:
            streak_count = yesterday_attendance.streak_count + 1
        else:
            streak_count = 1
        
        # 출석 기록 생성
        attendance = Attendance.objects.create(
            user=user,
            attendance_date=today,
            streak_count=streak_count,
            exp_earned=settings.EXP_CONFIG['ATTENDANCE']
        )
        
        # 경험치 추가
        user.add_experience(settings.EXP_CONFIG['ATTENDANCE'])
        
        # 경험치 로그 생성
        ExperienceLog.objects.create(
            user=user,
            type='attendance',
            amount=settings.EXP_CONFIG['ATTENDANCE'],
            description='출석 체크'
        )
        
        return Response({
            'status': 'success',
            'exp_earned': settings.EXP_CONFIG['ATTENDANCE'],
            'streak': streak_count,
            'message': f'출석 완료! {streak_count}일 연속 출석 중'
        }, status=status.HTTP_201_CREATED)


class ExperienceLogView(generics.ListAPIView):
    """경험치 내역"""
    permission_classes = [IsAuthenticated]
    serializer_class = ExperienceLogSerializer
    
    def get_queryset(self):
        return ExperienceLog.objects.filter(user=self.request.user)