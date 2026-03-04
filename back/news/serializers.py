from rest_framework import serializers
from .models import Category, Article, UserArticle, UserInterest
	
from .services.followup import get_previous_article

class CategorySerializer(serializers.ModelSerializer):
    """카테고리 시리얼라이저"""
    
    class Meta:
        model = Category
        fields = ['id', 'name']

class ArticleListSerializer(serializers.ModelSerializer):
    """기사 목록 시리얼라이저"""
    
    category = CategorySerializer(read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    is_read = serializers.SerializerMethodField()
    is_scraped = serializers.SerializerMethodField()
    follow_up_of = serializers.SerializerMethodField()
    
    class Meta:
        model = Article
        fields = [
            'id', 'title', 'content', 'url', 'image_url',
            'summary_easy', 'summary_medium', 'summary_hard',
            'category', 'category_name', 'source', 'keywords',
            'published_at', 'is_read', 'is_scraped', 'follow_up_of'
        ]
    
    def get_is_read(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return UserArticle.objects.filter(
                user=request.user, 
                article=obj, 
                is_read=True
            ).exists()
        return False
    
    def get_is_scraped(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return UserArticle.objects.filter(
                user=request.user, 
                article=obj, 
                is_scraped=True
            ).exists()
        return False
    
    def get_follow_up_of(self, obj):
        """후속기사인지 확인하고 선행 기사 반환"""
        prev_article = get_previous_article(obj)

        if prev_article:
            return {
                'id': prev_article.id,
                'title': prev_article.title,
                'published_at': prev_article.published_at
            }
        
        return None


class ArticleDetailSerializer(serializers.ModelSerializer):
    """기사 상세 시리얼라이저"""
    
    category = CategorySerializer(read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    is_read = serializers.SerializerMethodField()
    is_scraped = serializers.SerializerMethodField()
    quizzes = serializers.SerializerMethodField()
    follow_up_of = serializers.SerializerMethodField()
    
    class Meta:
        model = Article
        fields = [
            'id', 'title', 'content', 'url', 'image_url',
            'summary_easy', 'summary_medium', 'summary_hard',
            'category', 'category_name', 'source', 'keywords',
            'published_at', 'is_read', 'is_scraped', 'quizzes',
            'follow_up_of'
        ]
    
    def get_is_read(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return UserArticle.objects.filter(
                user=request.user, 
                article=obj, 
                is_read=True
            ).exists()
        return False
    
    def get_is_scraped(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return UserArticle.objects.filter(
                user=request.user, 
                article=obj, 
                is_scraped=True
            ).exists()
        return False
    
    def get_quizzes(self, obj):
        quizzes = obj.quizzes.all()
        return [{'id': q.id, 'title': q.title} for q in quizzes]
    
    def get_follow_up_of(self, obj): 
        prev_article = get_previous_article(obj)
        
        if prev_article:
            return {
                'id': prev_article.id,
                'title': prev_article.title,
                'published_at': prev_article.published_at
            }
        
        return None



class UserInterestSerializer(serializers.ModelSerializer):
    """관심 분야 시리얼라이저"""
    
    category_name = serializers.CharField(source='category.name', read_only=True)
    
    class Meta:
        model = UserInterest
        fields = ['id', 'category', 'category_name', 'created_at']
        read_only_fields = ['id', 'created_at']
