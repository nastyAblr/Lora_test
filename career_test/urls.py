from django.urls import path
from . import views
from . import editor_views

app_name = 'career_test'

urlpatterns = [
    path('', views.MainPageView.as_view(), name='main'),
    path('set-language/<str:language>/', views.set_language, name='set_language'),
    path('start/', views.start_test, name='start_test'),
    path(
        'start-level/<slug:level_slug>/',
        views.start_level_test,
        name='start_level_test',
    ),
    path(
        'start-topic/passe-compose-a1/',
        views.start_passe_compose_a1,
        name='start_passe_compose_a1',
    ),
    path(
        'start-fr-core-30/',
        views.start_fr_core_30,
        name='start_fr_core_30',
    ),
    path('question/<int:question_order>/', views.test_question, name='test_question'),
    path('result/', views.test_result, name='test_result'),
    path('result/<int:result_id>/', views.test_result_detail, name='test_result_detail'),
    path('result/json/', views.test_result_json, name='test_result_json'),

    # --- Редактор вопросов/ответов (кастомная "админка") ---
    path('editor/questions/', editor_views.questions_list, name='questions_list'),
    path('editor/questions/new/', editor_views.question_create, name='question_create'),
    path('editor/questions/<int:pk>/edit/', editor_views.question_edit, name='question_edit'),
    path('editor/questions/<int:pk>/delete/', editor_views.question_delete, name='question_delete'),
]