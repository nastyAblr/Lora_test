from django.db import models


class Tag(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name="Название тега"
    )

    class Meta:
        verbose_name = "Тег"
        verbose_name_plural = "Теги"

    def __str__(self):
        return self.name


class Question(models.Model):
    LANGUAGE_CHOICES = [
        ('fr', 'Français'),
        ('en', 'English'),
        ('ru', 'Русский'),
    ]

    CEFR_LEVEL_CHOICES = [
        ('A1', 'A1'),
        ('A2', 'A2'),
        ('B1', 'B1'),
        ('B2', 'B2'),
        ('C1', 'C1'),
        ('C2', 'C2'),
    ]

    SUITE_MIXED = 'mixed'
    SUITE_TOPIC_A1_PASSE = 'topic_a1_passe'
    SUITE_FR_CORE_30 = 'fr_core_30'
    SUITE_CHOICES = [
        (SUITE_MIXED, 'Скрининг (смешанный)'),
        (SUITE_FR_CORE_30, 'FR: общий тест (30 вопросов)'),
        (SUITE_TOPIC_A1_PASSE, 'FR: A1 — passé composé (тематический)'),
        ('level_a1', 'Углублённый тест A1 (60 вопросов)'),
        ('level_a2', 'Углублённый тест A2 (60 вопросов)'),
        ('level_b1', 'Углублённый тест B1 (60 вопросов)'),
        ('level_b2', 'Углублённый тест B2 (60 вопросов)'),
        ('level_c1', 'Углублённый тест C1 (60 вопросов)'),
        ('level_c2', 'Углублённый тест C2 (60 вопросов)'),
    ]

    text_ru = models.CharField("Текст вопроса (RU)", max_length=500)
    text_fr = models.CharField("Текст вопроса (FR)", max_length=500, blank=True, default="")
    text_en = models.CharField("Текст вопроса (EN)", max_length=500, blank=True, default="")
    text_other = models.JSONField("Доп. языки", default=dict, blank=True)

    language = models.CharField(
        max_length=10,
        choices=LANGUAGE_CHOICES,
        default='fr',
        verbose_name="Язык теста"
    )

    order = models.PositiveIntegerField(default=1, verbose_name="Порядок")
    suite = models.CharField(
        max_length=20,
        choices=SUITE_CHOICES,
        default=SUITE_MIXED,
        verbose_name="Набор теста",
        db_index=True,
    )
    cefr_level = models.CharField(
        max_length=2,
        choices=CEFR_LEVEL_CHOICES,
        default='B1',
        verbose_name="Уровень (CEFR)",
    )
    tags = models.ManyToManyField('Tag', blank=True, verbose_name="Теги")

    class Meta:
        verbose_name = "Вопрос"
        verbose_name_plural = "Вопросы"
        ordering = ['language', 'suite', 'order']
        constraints = [
            models.UniqueConstraint(
                fields=['language', 'suite', 'order'],
                name='uniq_career_question_lang_suite_order',
            ),
        ]

    def __str__(self):
        return f"{self.get_language_display()}: {self.text_ru[:50]}"


class Choice(models.Model):
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='choices',
        verbose_name="Вопрос"
    )
    sort_order = models.PositiveSmallIntegerField(
        default=1,
        verbose_name="Порядок отображения",
    )
    text_ru = models.CharField("Текст ответа (RU)", max_length=500)
    text_fr = models.CharField("Текст ответа (FR)", max_length=500, blank=True, default="")
    text_en = models.CharField("Текст ответа (EN)", max_length=500, blank=True, default="")
    text_other = models.JSONField("Доп. языки", default=dict, blank=True)
    is_correct = models.BooleanField(default=False, verbose_name="Правильный")
    tags = models.ManyToManyField('Tag', blank=True, verbose_name="Теги")

    class Meta:
        verbose_name = "Вариант ответа"
        verbose_name_plural = "Варианты ответов"
        ordering = ["sort_order", "id"]

    def __str__(self):
        # `text_fr` может быть пустым, поэтому показываем первый доступный текст.
        return self.text_ru or self.text_fr or self.text_en or (f"Вариант #{self.pk}" if self.pk else "Вариант ответа")


class Course(models.Model):
    title = models.CharField(max_length=200, verbose_name="Название курса")
    description = models.TextField(verbose_name="Описание курса")
    link = models.URLField(verbose_name="Ссылка на курс", blank=True)
    tags = models.ManyToManyField('Tag', blank=True, verbose_name="Теги")
    order = models.PositiveIntegerField(default=1, verbose_name="Порядок")  # для сортировки

    class Meta:
        verbose_name = "Курс"
        verbose_name_plural = "Курсы"
        ordering = ['order', 'title']

    def __str__(self):
        return self.title

    @property
    def url(self):
        return self.link


class ResultProfile(models.Model):
    title = models.CharField(max_length=200, verbose_name="Название профиля")
    description = models.TextField(blank=True, null=True, verbose_name="Описание")
    default = models.BooleanField(default=False, verbose_name="Профиль по умолчанию")
    priority = models.IntegerField(default=0, verbose_name="Приоритет")  # для выбора лучшего профиля
    courses = models.ManyToManyField(Course, blank=True, verbose_name="Курсы")  # связь с курсами

    class Meta:
        verbose_name = "Профиль результата"
        verbose_name_plural = "Профили результатов"
        ordering = ['-priority', 'title']

    def __str__(self):
        return self.title


class UserTestResult(models.Model):
    session_key = models.CharField(max_length=40, blank=True, verbose_name="Ключ сессии")
    profile = models.ForeignKey('ResultProfile', on_delete=models.SET_NULL, null=True, blank=True,
                                verbose_name="Профиль")
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name="IP-адрес")
    scores = models.JSONField(default=dict, verbose_name="Баллы по тегам")
    answers = models.JSONField(default=dict, verbose_name="Ответы пользователя")

    suite = models.CharField(
        max_length=20,
        choices=Question.SUITE_CHOICES,
        default=Question.SUITE_MIXED,
        verbose_name="Набор теста",
    )
    recommended_cefr = models.CharField(
        max_length=2,
        choices=Question.CEFR_LEVEL_CHOICES,
        null=True,
        blank=True,
        verbose_name="Уровень (рекомендация)",
    )
    cefr_breakdown = models.JSONField(
        default=dict,
        blank=True,
        verbose_name="Статистика по уровням CEFR",
    )

    # Добавляем поле языка
    test_language = models.CharField(
        max_length=10,
        choices=Question.LANGUAGE_CHOICES,
        default='fr',
        verbose_name="Язык теста"
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    class Meta:
        verbose_name = "Результат теста"
        verbose_name_plural = "Результаты тестов"
        ordering = ['-created_at']

    def __str__(self):
        return f"Результат {self.id} ({self.test_language})"

