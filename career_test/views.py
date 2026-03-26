from django.shortcuts import render, redirect, get_object_or_404
from django.http import Http404, JsonResponse
import logging, random, time
from .cefr_utils import (
    CEFR_DISPLAY_RU,
    CEFR_TO_SLUG,
    LEVEL_SLUG_TO_CEFR,
    breakdown_for_template,
    cefr_to_suite_code,
    infer_recommended_cefr,
    level_deep_test_question_count,
    recommend_for_session,
    suite_to_cefr,
)
from .data.fr_core_30 import TARGET as FR_CORE_30_TARGET
from .data.topic_passe_compose_a1 import (
    BLOCK_SIZE as PASSE_COMPOSE_BLOCK_SIZE,
    NUM_BLOCKS as PASSE_COMPOSE_NUM_BLOCKS,
    TARGET as PASSE_COMPOSE_A1_TARGET,
    passe_compose_block_bounds,
)
from .models import Question, Choice, Tag, ResultProfile, UserTestResult, Course
from django.views.generic import TemplateView
from django.contrib import messages  # Добавьте этот импорт!

logger = logging.getLogger(__name__)

LEVEL_DEEP_QUESTION_TARGET = 60

TOPIC_SUITE_TITLE_RU = {
    Question.SUITE_TOPIC_A1_PASSE: "A1 — passé composé",
}

RESULT_CATEGORY_RU = {
    "fr": "Французский язык",
    "en": "Английский язык",
    "ru": "Русский язык",
}


def _session_topic_passe_block(request) -> int | None:
    b = request.session.get('topic_passe_block')
    return b if b in (1, 2) else None


def _infer_topic_passe_block_from_answers(answers: dict, language: str, suite: str) -> int | None:
    if suite != Question.SUITE_TOPIC_A1_PASSE or not answers:
        return None
    q_ids = []
    for k in answers:
        try:
            q_ids.append(int(k))
        except (TypeError, ValueError):
            continue
    if not q_ids:
        return None
    orders = list(
        Question.objects.filter(
            pk__in=q_ids,
            language=language,
            suite=suite,
        ).values_list('order', flat=True),
    )
    if not orders:
        return None
    if max(orders) <= PASSE_COMPOSE_BLOCK_SIZE:
        return 1
    return 2


class MainPageView(TemplateView):
    template_name = 'career_test/main.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        try:
            mix = Question.SUITE_MIXED
            context['total_questions_fr'] = Question.objects.filter(
                language='fr', suite=mix,
            ).count()
            context['total_questions_en'] = Question.objects.filter(
                language='en', suite=mix,
            ).count()
            context['total_questions_ru'] = Question.objects.filter(
                language='ru', suite=mix,
            ).count()
        except Exception:
            context['total_questions_fr'] = Question.objects.filter(text_fr__isnull=False).exclude(text_fr="").count()
            context['total_questions_en'] = Question.objects.filter(text_en__isnull=False).exclude(text_en="").count()
            context['total_questions_ru'] = Question.objects.filter(text_ru__isnull=False).exclude(text_ru="").count()

        try:
            # Количество пользователей, прошедших тест
            context['total_users'] = UserTestResult.objects.values('session_key').distinct().count()
        except:
            context['total_users'] = 0

        return context


def set_language(request, language):
    """Установка языка теста"""
    if language in ['fr', 'en', 'ru']:
        request.session['test_language'] = language
    else:
        messages.error(request, 'Неподдерживаемый язык')

    return redirect('career_test:main')


def start_test(request):
    """Начало теста: очистка сессии и редирект на первый вопрос"""
    # Язык из query (?lang=fr) — как на главной и в шапке; иначе из сессии
    lang_param = request.GET.get('lang')
    if lang_param in ('fr', 'en', 'ru'):
        request.session['test_language'] = lang_param

    language = request.session.get('test_language')

    if not language:
        messages.warning(request, 'Пожалуйста, сначала выберите язык теста на главной странице.')
        return redirect('career_test:main')

    # Очищаем сессию теста
    request.session['answers'] = {}
    request.session['start_time'] = int(time.time())
    request.session['test_in_progress'] = True
    request.session['test_suite'] = Question.SUITE_MIXED
    request.session.pop('topic_passe_block', None)

    # Первый вопрос скрининга (смешанный набор)
    try:
        first_question = Question.objects.filter(
            language=language,
            suite=Question.SUITE_MIXED,
        ).order_by('order').first()
    except Exception:
        first_question = Question.objects.order_by('order').first()

    if not first_question:
        messages.error(request, 'Вопросы для теста не найдены')
        return redirect('career_test:main')

    return redirect('career_test:test_question', question_order=first_question.order)


def start_level_test(request, level_slug):
    """Углублённый тест на 60 вопросов для одного уровня CEFR (FR или EN)."""
    slug = (level_slug or "").lower()
    if slug not in LEVEL_SLUG_TO_CEFR:
        messages.error(request, "Неизвестный уровень.")
        return redirect('career_test:main')

    lang = request.GET.get('lang') or request.session.get('test_language') or 'fr'
    if lang not in ('fr', 'en'):
        messages.warning(request, "Углублённые тесты доступны для французского и английского.")
        return redirect('career_test:main')

    cefr = LEVEL_SLUG_TO_CEFR[slug]
    suite = cefr_to_suite_code(cefr)
    n = Question.objects.filter(language=lang, suite=suite).count()
    if n < LEVEL_DEEP_QUESTION_TARGET:
        messages.error(
            request,
            f"Для уровня {cefr} ({lang}) в базе только {n} вопросов "
            f"(нужно {LEVEL_DEEP_QUESTION_TARGET}).",
        )
        return redirect('career_test:main')

    request.session['test_language'] = lang
    request.session['test_suite'] = suite
    request.session['answers'] = {}
    request.session['start_time'] = int(time.time())
    request.session['test_in_progress'] = True
    request.session.pop('topic_passe_block', None)

    first_question = Question.objects.filter(
        language=lang, suite=suite,
    ).order_by('order').first()
    if not first_question:
        messages.error(request, "Вопросы для этого уровня не найдены.")
        return redirect('career_test:main')

    return redirect('career_test:test_question', question_order=first_question.order)


def start_passe_compose_a1(request):
    """Тематический тест A1: passé composé — два блока по PASSE_COMPOSE_BLOCK_SIZE вопросов (?block=1|2)."""
    lang = request.GET.get('lang') or request.session.get('test_language')
    if lang and lang != 'fr':
        messages.info(
            request,
            "Тест passé composé A1 доступен только на французском; язык переключён на français.",
        )
    try:
        block = int(request.GET.get('block') or '1')
    except (TypeError, ValueError):
        block = 1
    if block not in tuple(range(1, PASSE_COMPOSE_NUM_BLOCKS + 1)):
        messages.error(request, "Укажите блок теста: ?block=1 или ?block=2.")
        return redirect('career_test:main')

    request.session['test_language'] = 'fr'
    suite = Question.SUITE_TOPIC_A1_PASSE
    total_fr = Question.objects.filter(language='fr', suite=suite).count()
    if total_fr < PASSE_COMPOSE_A1_TARGET:
        messages.error(
            request,
            f"Для тематического теста passé composé в базе только {total_fr} вопросов "
            f"(нужно {PASSE_COMPOSE_A1_TARGET}).",
        )
        return redirect('career_test:main')

    lo, hi = passe_compose_block_bounds(block)
    n = Question.objects.filter(
        language='fr', suite=suite, order__gte=lo, order__lte=hi,
    ).count()
    if n < PASSE_COMPOSE_BLOCK_SIZE:
        messages.error(
            request,
            f"Для блока {block} собрано только {n} вопросов (нужно {PASSE_COMPOSE_BLOCK_SIZE}).",
        )
        return redirect('career_test:main')

    request.session['test_suite'] = suite
    request.session['topic_passe_block'] = block
    request.session['answers'] = {}
    request.session['start_time'] = int(time.time())
    request.session['test_in_progress'] = True

    first_question = Question.objects.filter(
        language='fr', suite=suite, order__gte=lo, order__lte=hi,
    ).order_by('order').first()
    if not first_question:
        messages.error(request, "Вопросы для этого теста не найдены.")
        return redirect('career_test:main')
    return redirect('career_test:test_question', question_order=first_question.order)


def start_fr_core_30(request):
    """Общий тест по французскому: 30 вопросов."""
    request.session['test_language'] = 'fr'
    suite = Question.SUITE_FR_CORE_30
    n = Question.objects.filter(language='fr', suite=suite).count()
    if n < FR_CORE_30_TARGET:
        messages.error(
            request,
            f"Для общего теста FR в базе только {n} вопросов (нужно {FR_CORE_30_TARGET}).",
        )
        return redirect('career_test:main')
    request.session.pop('topic_passe_block', None)
    request.session['test_suite'] = suite
    request.session['answers'] = {}
    request.session['start_time'] = int(time.time())
    request.session['test_in_progress'] = True
    first_question = Question.objects.filter(language='fr', suite=suite).order_by('order').first()
    if not first_question:
        messages.error(request, "Вопросы не найдены.")
        return redirect('career_test:main')
    return redirect('career_test:test_question', question_order=first_question.order)


def test_question(request, question_order):
    # Проверяем активность теста
    if not request.session.get('test_in_progress'):
        messages.warning(request, 'Тест не начат. Пожалуйста, начните тест сначала.')
        return redirect('career_test:start_test')

    # Получаем язык теста из сессии
    language = request.session.get('test_language', 'fr')
    test_suite = request.session.get('test_suite', Question.SUITE_MIXED)
    topic_passe_block = (
        _session_topic_passe_block(request)
        if test_suite == Question.SUITE_TOPIC_A1_PASSE
        else None
    )
    if test_suite == Question.SUITE_TOPIC_A1_PASSE and topic_passe_block is None:
        messages.warning(
            request,
            "Сессия блока passé composé устарела. Начните тест с главной страницы (блок 1 или 2).",
        )
        return redirect('career_test:main')

    # Вопрос — на языке теста. Для французского и английского теста варианты ответа — на русском.
    if language in ('fr', 'en'):
        answers_language = 'ru'
    else:
        answers_language = language

    question = get_object_or_404(
        Question,
        order=question_order,
        language=language,
        suite=test_suite,
    )

    if topic_passe_block is not None:
        lo, hi = passe_compose_block_bounds(topic_passe_block)
        if not (lo <= question.order <= hi):
            first_q = Question.objects.filter(
                language=language,
                suite=test_suite,
                order__gte=lo,
                order__lte=hi,
            ).order_by('order').first()
            if first_q:
                return redirect('career_test:test_question', question_order=first_q.order)
            raise Http404()

    def _question_display_text(q):
        for attr in (f'text_{language}', 'text_ru', 'text_fr', 'text_en'):
            val = getattr(q, attr, None) or ''
            if val.strip():
                return val.strip()
        return ''

    question_text = _question_display_text(question)

    def _choice_display_text(choice):
        for attr in (f'text_{answers_language}', 'text_ru', 'text_fr', 'text_en'):
            val = getattr(choice, attr, None) or ''
            if val.strip():
                return val.strip()
        return ''

    choices = question.choices.order_by("sort_order", "id")
    choices_list = [
        {'id': c.id, 'text': _choice_display_text(c)}
        for c in choices
    ]

    if request.method != 'POST':
        seed = f"{request.session.session_key or 'anon'}:{question.pk}"
        random.Random(seed).shuffle(choices_list)

    qbase = Question.objects.filter(
        language=language,
        suite=test_suite,
    ).order_by('order')
    if topic_passe_block is not None:
        lo, hi = passe_compose_block_bounds(topic_passe_block)
        qbase = qbase.filter(order__gte=lo, order__lte=hi)
    questions_seq = list(qbase)

    total_questions = len(questions_seq)
    question_number = next(
        (i + 1 for i, q in enumerate(questions_seq) if q.pk == question.pk),
        1,
    )
    is_last_question = question_number >= total_questions and total_questions > 0

    if request.method == 'POST':
        selected_choice = request.POST.get('choice')

        if selected_choice:
            answers = request.session.get('answers', {})
            answers[str(question.id)] = int(selected_choice)
            request.session['answers'] = answers

        nxt = Question.objects.filter(
            language=language,
            suite=test_suite,
            order__gt=question.order,
        ).order_by('order')
        if topic_passe_block is not None:
            lo, hi = passe_compose_block_bounds(topic_passe_block)
            nxt = nxt.filter(order__lte=hi)
        next_question = nxt.first()

        if next_question:
            return redirect('career_test:test_question',
                            question_order=next_question.order)
        else:
            # Тест завершен
            request.session['end_time'] = int(time.time())
            return redirect('career_test:test_result')

    return render(request, 'career_test/test_question.html', {
        'question': question,
        'question_text': question_text,
        'choices': choices_list,
        'question_order': question.order,
        'question_number': question_number,
        'total_questions': total_questions,
        'is_last_question': is_last_question,
        'language': language,
        'test_suite': test_suite,
        'topic_test_title_ru': TOPIC_SUITE_TITLE_RU.get(test_suite),
        'topic_passe_block': topic_passe_block,
        'topic_passe_num_blocks': PASSE_COMPOSE_NUM_BLOCKS,
        'passe_compose_block_size': PASSE_COMPOSE_BLOCK_SIZE,
    })


# -------------------------------
# Класс калькулятора результатов теста
# -------------------------------
class TestResultCalculator:

    @staticmethod
    def calculate_tag_scores(answers):
        """Суммирование баллов по тегам"""
        if not answers:
            return {}
        choice_ids = list(answers.values())
        choices = Choice.objects.filter(id__in=choice_ids).prefetch_related('tags')
        tag_scores = {}
        for choice in choices:
            for tag in choice.tags.all():
                tag_id = str(tag.id)
                tag_scores[tag_id] = tag_scores.get(tag_id, 0) + 1
        return tag_scores

    @staticmethod
    def find_matching_profile(tag_scores):
        """Выбор профиля по совпадению тегов"""
        if not tag_scores:
            return ResultProfile.objects.filter(default=True).first()

        profiles = ResultProfile.objects.prefetch_related('courses__tags').all()
        best_profile = None
        best_match_count = -1

        for profile in profiles:
            profile_tag_ids = {
                tag.id
                for course in profile.courses.all()
                for tag in course.tags.all()
            }

            match_count = sum(
                tag_scores[tag_id]
                for tag_id in tag_scores
                if int(tag_id) in profile_tag_ids
            )

            if (
                    match_count > best_match_count or
                    (
                            match_count == best_match_count and
                            profile.priority > (best_profile.priority if best_profile else -1)
                    )
            ):
                best_match_count = match_count
                best_profile = profile

        return best_profile or ResultProfile.objects.filter(default=True).first()

    @staticmethod
    def get_profile_courses(profile):
        """Получение курсов для профиля"""
        if not profile:
            return Course.objects.none()
        return profile.courses.all().order_by('order', 'title')

    @staticmethod
    def get_top_tags_with_names(tag_scores, limit=5):
        """Топ тегов по баллам"""
        if not tag_scores:
            return []
        tags = Tag.objects.filter(id__in=[int(k) for k in tag_scores.keys()])
        tag_names = {str(t.id): t.name for t in tags}
        sorted_tags = sorted([(tag_names.get(k, f"Тег #{k}"), v) for k, v in tag_scores.items()],
                             key=lambda x: x[1], reverse=True)[:limit]
        return sorted_tags

    @staticmethod
    def count_correct_answers(answers_dict):
        """Число верных ответов по выбранным вариантам."""
        if not answers_dict:
            return 0
        choice_ids = list(answers_dict.values())
        return Choice.objects.filter(id__in=choice_ids, is_correct=True).count()

    @staticmethod
    def save_test_result(
        request,
        tag_scores,
        answers,
        profile,
        *,
        suite=Question.SUITE_MIXED,
        recommended_cefr=None,
        cefr_breakdown=None,
    ):
        """Сохранение результата в БД с указанием языка"""
        result = UserTestResult.objects.create(
            session_key=request.session.session_key or 'unknown',
            profile=profile,
            scores=tag_scores,
            answers=answers,
            test_language=request.session.get('test_language', 'fr'),
            ip_address=request.META.get('REMOTE_ADDR'),
            suite=suite,
            recommended_cefr=recommended_cefr,
            cefr_breakdown=cefr_breakdown if cefr_breakdown is not None else {},
        )
        request.session['last_result_id'] = result.id
        return result

    @classmethod
    def calculate_results(
        cls,
        request,
        *,
        suite=Question.SUITE_MIXED,
        recommended_cefr=None,
        cefr_breakdown=None,
    ):
        answers = request.session.get('answers', {})
        if not answers:
            return None
        tag_scores = cls.calculate_tag_scores(answers)
        profile = cls.find_matching_profile(tag_scores)
        courses = cls.get_profile_courses(profile)
        cls.save_test_result(
            request,
            tag_scores,
            answers,
            profile,
            suite=suite,
            recommended_cefr=recommended_cefr,
            cefr_breakdown=cefr_breakdown,
        )
        top_tags = cls.get_top_tags_with_names(tag_scores)
        return {'profile': profile, 'courses': courses, 'top_tags': top_tags, 'tag_scores': tag_scores}


# -------------------------------
# Views
# -------------------------------
def test_result(request):
    start_time = request.session.get('start_time')
    end_time = request.session.get('end_time')
    answers = request.session.get('answers', {})

    if not answers or not start_time or not end_time:
        messages.error(request, 'Результаты теста не найдены. Пожалуйста, пройдите тест сначала.')
        return redirect('career_test:main')

    language = request.session.get('test_language', 'fr')
    test_suite = request.session.get('test_suite', Question.SUITE_MIXED)
    topic_passe_block = _session_topic_passe_block(request)
    if test_suite == Question.SUITE_TOPIC_A1_PASSE and topic_passe_block is None:
        topic_passe_block = _infer_topic_passe_block_from_answers(answers, language, test_suite)

    try:
        if test_suite == Question.SUITE_TOPIC_A1_PASSE and topic_passe_block in (1, 2):
            total_questions_on_language = PASSE_COMPOSE_BLOCK_SIZE
        else:
            total_questions_on_language = Question.objects.filter(
                language=language,
                suite=test_suite,
            ).count()
    except Exception:
        total_questions_on_language = Question.objects.filter(language=language).count()

    elapsed = int(end_time - start_time)
    minutes, seconds = divmod(elapsed, 60)
    time_text = f'{minutes} мин {seconds} сек'

    recommended_cefr, cefr_breakdown_raw = recommend_for_session(
        answers, language, test_suite,
    )
    cefr_breakdown_rows = breakdown_for_template(cefr_breakdown_raw)

    results = TestResultCalculator.calculate_results(
        request,
        suite=test_suite,
        recommended_cefr=recommended_cefr,
        cefr_breakdown=cefr_breakdown_raw,
    )
    if not results:
        messages.error(request, 'Ошибка при расчете результатов')
        return redirect('career_test:main')

    for key in ('start_time', 'end_time', 'answers', 'test_in_progress', 'test_suite', 'topic_passe_block'):
        request.session.pop(key, None)

    correct_count = TestResultCalculator.count_correct_answers(answers)
    finished_deep = test_suite.startswith('level_')
    finished_topic_test = test_suite.startswith('topic_')
    finished_fr_core_30 = test_suite == Question.SUITE_FR_CORE_30
    topic_test_label = TOPIC_SUITE_TITLE_RU.get(test_suite)
    deep_cefr = suite_to_cefr(test_suite) if finished_deep else None
    deep_slug = CEFR_TO_SLUG.get(deep_cefr or '', '')
    next_deep_slug = None
    if finished_deep and deep_cefr:
        order = list(CEFR_DISPLAY_RU.keys())
        try:
            idx = order.index(deep_cefr)
            if idx + 1 < len(order):
                next_deep_slug = CEFR_TO_SLUG.get(order[idx + 1])
        except ValueError:
            pass

    recommended_slug = CEFR_TO_SLUG.get(recommended_cefr, 'a1')
    deep_suite_for_rec = cefr_to_suite_code(recommended_cefr)
    deep_ready = (
        language in ('fr', 'en')
        and level_deep_test_question_count(language, deep_suite_for_rec)
        >= LEVEL_DEEP_QUESTION_TARGET
    )

    context = {
        'profile': results['profile'],
        'courses': results['courses'],
        'top_tags': results['top_tags'],
        'has_results': bool(results['top_tags']),
        'time_text': time_text,
        'total_questions': total_questions_on_language,
        'total_answers': len(answers),
        'correct_count': correct_count,
        'tag_scores': results['tag_scores'],
        'test_language': language,
        'finished_suite': test_suite,
        'result_category_label': RESULT_CATEGORY_RU.get(language, language),
        'recommended_cefr': recommended_cefr,
        'recommended_cefr_label': CEFR_DISPLAY_RU.get(recommended_cefr, recommended_cefr),
        'cefr_breakdown_rows': cefr_breakdown_rows,
        'finished_deep_test': finished_deep,
        'finished_topic_test': finished_topic_test,
        'finished_fr_core_30': finished_fr_core_30,
        'topic_test_label': topic_test_label,
        'topic_passe_block': topic_passe_block,
        'topic_passe_num_blocks': PASSE_COMPOSE_NUM_BLOCKS,
        'passe_compose_block_size': PASSE_COMPOSE_BLOCK_SIZE,
        'fr_core_30_target': FR_CORE_30_TARGET,
        'deep_cefr': deep_cefr,
        'deep_cefr_label': CEFR_DISPLAY_RU.get(deep_cefr, deep_cefr) if deep_cefr else '',
        'deep_test_slug': deep_slug,
        'next_deep_slug': next_deep_slug,
        'recommended_level_slug': recommended_slug,
        'show_deep_level_cta': (
            (not finished_deep) and (not finished_topic_test) and (not finished_fr_core_30) and deep_ready
        ),
        'show_next_level_cta': finished_deep and bool(next_deep_slug),
        'deep_level_note_ru_only': (not finished_deep) and language == 'ru',
        'level_deep_target': LEVEL_DEEP_QUESTION_TARGET,
    }
    return render(request, 'career_test/result.html', context)


def test_result_detail(request, result_id):
    last_result_id = request.session.get('last_result_id')
    if str(result_id) != str(last_result_id) and not request.user.is_staff:
        messages.error(request, 'Доступ запрещен. Вы можете просматривать только свои результаты.')
        return redirect('career_test:main')

    result = get_object_or_404(UserTestResult, id=result_id)
    tag_scores = result.scores or {}
    profile = result.profile
    courses = TestResultCalculator.get_profile_courses(profile)
    top_tags = TestResultCalculator.get_top_tags_with_names(tag_scores)
    answers = result.answers or {}
    correct_count = TestResultCalculator.count_correct_answers(answers)
    test_suite = getattr(result, 'suite', None) or Question.SUITE_MIXED
    topic_passe_block_detail = _infer_topic_passe_block_from_answers(
        answers, result.test_language, test_suite,
    )
    if test_suite == Question.SUITE_TOPIC_A1_PASSE and topic_passe_block_detail in (1, 2):
        total_questions = PASSE_COMPOSE_BLOCK_SIZE
    elif test_suite == Question.SUITE_FR_CORE_30:
        total_questions = FR_CORE_30_TARGET
    else:
        total_questions = Question.objects.filter(
            language=result.test_language,
            suite=test_suite,
        ).count()

    cefr_breakdown_raw = result.cefr_breakdown or {}
    if not cefr_breakdown_raw:
        recommended_cefr, cefr_breakdown_raw = recommend_for_session(
            answers, result.test_language, test_suite,
        )
    else:
        recommended_cefr = (
            result.recommended_cefr or infer_recommended_cefr(cefr_breakdown_raw)
        )

    cefr_breakdown_rows = breakdown_for_template(cefr_breakdown_raw)
    finished_deep = test_suite.startswith('level_')
    finished_topic_test = test_suite.startswith('topic_')
    finished_fr_core_30 = test_suite == Question.SUITE_FR_CORE_30
    topic_test_label = TOPIC_SUITE_TITLE_RU.get(test_suite)
    deep_cefr = suite_to_cefr(test_suite) if finished_deep else None
    deep_slug = CEFR_TO_SLUG.get(deep_cefr or '', '')
    next_deep_slug = None
    if finished_deep and deep_cefr:
        order = list(CEFR_DISPLAY_RU.keys())
        try:
            idx = order.index(deep_cefr)
            if idx + 1 < len(order):
                next_deep_slug = CEFR_TO_SLUG.get(order[idx + 1])
        except ValueError:
            pass

    recommended_slug = CEFR_TO_SLUG.get(recommended_cefr, 'a1')
    deep_suite_for_rec = cefr_to_suite_code(recommended_cefr)
    deep_ready = (
        result.test_language in ('fr', 'en')
        and level_deep_test_question_count(result.test_language, deep_suite_for_rec)
        >= LEVEL_DEEP_QUESTION_TARGET
    )

    context = {
        'result': result,
        'profile': profile,
        'courses': courses,
        'top_tags': top_tags,
        'has_results': bool(top_tags),
        'created_at': result.created_at,
        'test_language': result.test_language,
        'correct_count': correct_count,
        'total_questions': total_questions,
        'total_answers': len(answers),
        'finished_suite': test_suite,
        'result_category_label': RESULT_CATEGORY_RU.get(result.test_language, result.test_language),
        'recommended_cefr': recommended_cefr,
        'recommended_cefr_label': CEFR_DISPLAY_RU.get(recommended_cefr, recommended_cefr),
        'cefr_breakdown_rows': cefr_breakdown_rows,
        'finished_deep_test': finished_deep,
        'finished_topic_test': finished_topic_test,
        'finished_fr_core_30': finished_fr_core_30,
        'topic_test_label': topic_test_label,
        'topic_passe_block': topic_passe_block_detail,
        'topic_passe_num_blocks': PASSE_COMPOSE_NUM_BLOCKS,
        'passe_compose_block_size': PASSE_COMPOSE_BLOCK_SIZE,
        'fr_core_30_target': FR_CORE_30_TARGET,
        'deep_cefr': deep_cefr,
        'deep_cefr_label': CEFR_DISPLAY_RU.get(deep_cefr, deep_cefr) if deep_cefr else '',
        'deep_test_slug': deep_slug,
        'next_deep_slug': next_deep_slug,
        'recommended_level_slug': recommended_slug,
        'show_deep_level_cta': (
            (not finished_deep) and (not finished_topic_test) and (not finished_fr_core_30) and deep_ready
        ),
        'show_next_level_cta': finished_deep and bool(next_deep_slug),
        'deep_level_note_ru_only': (not finished_deep) and result.test_language == 'ru',
        'level_deep_target': LEVEL_DEEP_QUESTION_TARGET,
    }
    return render(request, 'career_test/result_detail.html', context)


def test_result_json(request):
    result_id = request.GET.get('result_id') or request.session.get('last_result_id')
    if not result_id:
        return JsonResponse({'error': 'No result found'}, status=404)

    try:
        result = UserTestResult.objects.get(id=result_id)
        courses = TestResultCalculator.get_profile_courses(result.profile)
        data = {
            'id': result.id,
            'suite': getattr(result, 'suite', Question.SUITE_MIXED),
            'recommended_cefr': result.recommended_cefr,
            'cefr_breakdown': getattr(result, 'cefr_breakdown', None) or {},
            'profile': {
                'id': result.profile.id if result.profile else None,
                'title': result.profile.title if result.profile else None,
                'description': result.profile.description if result.profile else None,
            },
            'scores': result.scores,
            'courses': [{'id': c.id, 'title': c.title, 'description': c.description, 'url': c.url} for c in courses],
            'test_language': result.test_language,
            'created_at': result.created_at.isoformat(),
        }
        return JsonResponse(data)
    except UserTestResult.DoesNotExist:
        return JsonResponse({'error': 'Result not found'}, status=404)
    except Exception as e:
        logger.error(f"Error in test_result_json: {e}")
        return JsonResponse({'error': 'Internal server error'}, status=500)