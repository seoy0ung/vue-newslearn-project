from django.urls import path
from . import views

app_name = 'quiz'

urlpatterns = [
    # 퀴즈 API
    path('', views.QuizListCreateView.as_view(), name='quiz_list'),
    path('<int:pk>/', views.QuizDetailView.as_view(), name='quiz_detail'),
    path('<int:pk>/submit/', views.QuizSubmitView.as_view(), name='quiz_submit'),
    path('<int:pk>/result/', views.QuizResultView.as_view(), name='quiz_result'),
    path('<int:pk>/retry/', views.QuizRetryView.as_view(), name='quiz_retry'),
]
