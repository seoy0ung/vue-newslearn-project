from rest_framework import serializers
from .models import User, Attendance, ExperienceLog
from news.models import Category, UserInterest


class RegisterSerializer(serializers.ModelSerializer):
    """회원가입 시리얼라이저"""
    
    password = serializers.CharField(write_only=True, min_length=8)
    interests = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        allow_empty=True
    )
    
    class Meta:
        model = User
        fields = [
            'email', 'password', 'nickname', 'difficulty',
            'terms_agreed', 'privacy_agreed', 'interests'
        ]
    
    def validate(self, data):
        if not data.get('terms_agreed') or not data.get('privacy_agreed'):
            raise serializers.ValidationError('약관 동의가 필요합니다')
        return data
    
    def create(self, validated_data):
        interests_data = validated_data.pop('interests', [])
        
        print(f"🔵 회원가입 시도:")
        print(f"  이메일: {validated_data['email']}")
        print(f"  닉네임: {validated_data['nickname']}")
        print(f"  관심사: {interests_data}")
        
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            nickname=validated_data['nickname'],
            difficulty=validated_data.get('difficulty', 2),
            terms_agreed=validated_data['terms_agreed'],
            privacy_agreed=validated_data['privacy_agreed']
        )
        
        print(f"✅ 유저 생성 완료: {user.email}")
        
        # 관심분야 추가
        for category_id in interests_data:
            try:
                category = Category.objects.get(id=int(category_id))
                UserInterest.objects.create(user=user, category=category)
                print(f"  ✅ 관심사 추가: {category.name}")
            except Category.DoesNotExist:
                print(f"  ❌ 카테고리 없음: {category_id}")
                pass
        
        return user


class LoginSerializer(serializers.Serializer):
    """로그인 시리얼라이저"""
    
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    auto_login = serializers.BooleanField(default=False)


class UserSerializer(serializers.ModelSerializer):
    """사용자 시리얼라이저"""
    
    interests = serializers.SerializerMethodField()
    interest_categories = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'nickname', 'difficulty', 'level',
            'experience', 'next_level_exp', 'title', 
            'interests', 'interest_categories', 'profile_image'
        ]
        read_only_fields = ['id', 'level', 'experience', 'next_level_exp', 'title']
    
    def get_interests(self, obj):
        return [interest.category.name for interest in obj.interests.all()]
    
    def get_interest_categories(self, obj):
        # 카테고리 ID 리스트 반환
        return [interest.category.id for interest in obj.interests.all()]


class AttendanceSerializer(serializers.ModelSerializer):
    """출석 시리얼라이저"""
    
    class Meta:
        model = Attendance
        fields = ['id', 'attendance_date', 'streak_count', 'exp_earned', 'created_at']
        read_only_fields = fields


class ExperienceLogSerializer(serializers.ModelSerializer):
    """경험치 로그 시리얼라이저"""
    
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    
    class Meta:
        model = ExperienceLog
        fields = ['id', 'type', 'type_display', 'amount', 'description', 'metadata', 'created_at']
        read_only_fields = fields
