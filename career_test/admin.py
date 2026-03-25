from django.contrib import admin
from .models import Question, Choice, Tag, ResultProfile, UserTestResult, Course

# --- Теги ---
@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)
    ordering = ('name',)  # сортировка по имени тега по алфавиту


# --- Inline для вариантов ответов ---
class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 3  # Показывать сразу 3 поля для добавления вариантов
    # По ТЗ: на экране ответы показываем на русском, поэтому админка для вариантов
    # в основном редактирует `text_ru` и признак правильности.
    fields = ('sort_order', 'text_ru', 'is_correct', 'tags')
    filter_horizontal = ('tags',)


# --- Кастомный фильтр по языку ---
class LanguageFilter(admin.SimpleListFilter):
    title = 'Язык вопроса'
    parameter_name = 'lang'

    def lookups(self, request, model_admin):
        return (
            ('fr', 'Французский'),
            ('en', 'Английский'),
            ('ru', 'Русский'),
        )

    def queryset(self, request, queryset):
        if self.value() == 'fr':
            return queryset.exclude(text_fr='').exclude(text_fr__isnull=True)
        if self.value() == 'en':
            return queryset.exclude(text_en='').exclude(text_en__isnull=True)
        if self.value() == 'ru':
            return queryset.exclude(text_ru='').exclude(text_ru__isnull=True)
        return queryset


# --- Вопросы ---
@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'short_text', 'language', 'suite', 'cefr_level', 'order')
    search_fields = ('text_ru', 'text_fr', 'text_en')
    inlines = [ChoiceInline]
    filter_horizontal = ('tags',)
    list_filter = (LanguageFilter,)  # фильтр по языку
    ordering = ('order',)

    def short_text(self, obj):
        return (obj.text_ru or obj.text_fr or obj.text_en or '')[:50]


# --- Варианты ответов ---
@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    list_display = ('id', 'short_text', 'question', 'is_correct')
    list_filter = ('question', 'is_correct', 'tags')
    search_fields = ('text_ru', 'text_fr', 'text_en')
    filter_horizontal = ('tags',)

    def short_text(self, obj):
        return (obj.text_ru or obj.text_fr or obj.text_en or '')[:50]


# --- Профили ---
@admin.register(ResultProfile)
class ResultProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'priority', 'default')
    list_filter = ('default',)
    search_fields = ('title', 'description')
    filter_horizontal = ('courses',)
    ordering = ('-priority', 'title')  # сначала высокий приоритет, потом по алфавиту


# --- Результаты пользователей ---
@admin.register(UserTestResult)
class UserTestResultAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'suite', 'recommended_cefr', 'profile', 'session_key', 'created_at', 'ip_address',
    )
    list_filter = ('profile', 'created_at')
    readonly_fields = ('scores', 'answers', 'session_key', 'ip_address', 'created_at')
    search_fields = ('session_key', 'profile__title')
    ordering = ('-created_at',)  # последние результаты сверху


# --- Курсы ---
@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'order')
    search_fields = ('title', 'description')
    filter_horizontal = ('tags',)
    ordering = ('order',)

