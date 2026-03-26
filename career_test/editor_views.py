from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db import transaction
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .data.topic_passe_compose_a1 import passe_compose_block_bounds
from .forms import QuestionForm, ChoiceInlineFormSet
from .models import Question


def _next_question_same_language(question: Question):
    return (
        Question.objects.filter(
            language=question.language,
            suite=question.suite,
            order__gt=question.order,
        )
        .order_by("order")
        .first()
    )


@staff_member_required
def questions_list(request):
    lang = request.GET.get("lang") or ""
    suite = request.GET.get("suite") or ""
    passe_block = None
    if suite == Question.SUITE_TOPIC_A1_PASSE:
        br = request.GET.get("block") or ""
        if br in ("1", "2"):
            passe_block = int(br)

    # Эти наборы в проекте только для language=fr; иначе с lang=en|ru список пустой и кажется «сломанным».
    if suite in (Question.SUITE_FR_CORE_30, Question.SUITE_TOPIC_A1_PASSE) and lang != "fr":
        q = request.GET.copy()
        q["lang"] = "fr"
        return HttpResponseRedirect(f"{reverse('career_test:questions_list')}?{q.urlencode()}")

    qs = Question.objects.all().order_by("language", "suite", "order")
    if lang in {"fr", "en", "ru"}:
        qs = qs.filter(language=lang)
    suite_choices = dict(Question.SUITE_CHOICES)
    if suite in suite_choices:
        qs = qs.filter(suite=suite)
        if suite == Question.SUITE_TOPIC_A1_PASSE and passe_block in (1, 2):
            lo, hi = passe_compose_block_bounds(passe_block)
            qs = qs.filter(order__gte=lo, order__lte=hi)

    editor_filtered_count = qs.count()
    editor_suite_title = suite_choices.get(suite) if suite else None

    # Скрининг (mixed) на сайте используется, но в списке редактора не показываем — только целевые наборы.
    suite_rows = [
        (v, lab)
        for v, lab in Question.SUITE_CHOICES
        if v != Question.SUITE_MIXED
    ]
    if lang == "fr":
        suite_rows = [
            (v, lab) for v, lab in suite_rows if v != Question.SUITE_TOPIC_A1_PASSE
        ]

    context = {
        "questions": qs,
        "selected_lang": lang,
        "selected_suite": suite,
        "suite_choices": Question.SUITE_CHOICES,
        "suite_choices_editor": suite_rows,
        "passe_block": passe_block,
        "topic_passe_suite": Question.SUITE_TOPIC_A1_PASSE,
        "editor_filtered_count": editor_filtered_count,
        "editor_suite_title": editor_suite_title,
    }
    return render(request, "career_test/editor/questions_list.html", context)


@staff_member_required
def question_create(request):
    if request.method == "POST":
        form = QuestionForm(request.POST)
        selected_question_lang = request.POST.get("language", "fr")
        answers_count_key = f"answers_count_{selected_question_lang}"
        try:
            answers_count = int(request.POST.get("answers_count", request.session.get(answers_count_key, 3)))
        except (TypeError, ValueError):
            answers_count = request.session.get(answers_count_key, 3)
        if answers_count not in {2, 3, 4, 5}:
            answers_count = request.session.get(answers_count_key, 3)
        request.session[answers_count_key] = answers_count

        if form.is_valid():
            # Валидируем inline до сохранения вопроса (pk пока нет).
            question = form.save(commit=False)

            post_data = request.POST.copy()
            total_forms = int(post_data.get("choices-TOTAL_FORMS", 0))
            # Автоматически удаляем формы сверх выбранного количества.
            for i in range(answers_count, total_forms):
                post_data[f"choices-{i}-DELETE"] = "on"

            formset = ChoiceInlineFormSet(post_data, instance=question, prefix="choices")
            formset.required_count = answers_count

            if formset.is_valid():
                with transaction.atomic():
                    question.save()
                    form.save_m2m()
                    formset.save()
                    messages.success(request, "Вопрос создан.")
                    return redirect("career_test:question_edit", pk=question.pk)
        else:
            question = None
            formset = ChoiceInlineFormSet(instance=Question())
    else:
        form = QuestionForm()
        selected_question_lang = "fr"
        answers_count_key = f"answers_count_{selected_question_lang}"
        answers_count = request.session.get(answers_count_key, 3)
        if answers_count not in {2, 3, 4, 5}:
            answers_count = 3
        request.session[answers_count_key] = answers_count

        formset = ChoiceInlineFormSet(instance=Question(), prefix="choices")

    # Если не получилось сохранить, рендерим с ошибками.
    return render(
        request,
        "career_test/editor/question_edit.html",
        {
            "form": form,
            "formset": formset,
            "question": None,
            "next_question": None,
            "mode": "create",
            "selected_question_lang": selected_question_lang,
            "answers_count": answers_count,
        },
    )


@staff_member_required
def question_edit(request, pk: int):
    question = get_object_or_404(Question, pk=pk)
    next_question = _next_question_same_language(question)
    selected_question_lang = question.language
    answers_count_key = f"answers_count_{selected_question_lang}"

    existing_count = question.choices.count()
    default_answers_count = existing_count if existing_count in {2, 3, 4, 5} else 3
    answers_count = request.session.get(answers_count_key, default_answers_count)
    if answers_count not in {2, 3, 4, 5}:
        answers_count = default_answers_count
    # Не прячем уже сохранённые варианты, если в сессии осталось меньшее число полей.
    answers_count = max(answers_count, default_answers_count)
    if answers_count > 5:
        answers_count = 5
    request.session[answers_count_key] = answers_count

    if request.method == "POST":
        form = QuestionForm(request.POST, instance=question)
        try:
            answers_count = int(request.POST.get("answers_count", answers_count))
        except (TypeError, ValueError):
            answers_count = default_answers_count
        if answers_count not in {2, 3, 4, 5}:
            answers_count = default_answers_count
        request.session[answers_count_key] = answers_count

        post_data = request.POST.copy()
        total_forms = int(post_data.get("choices-TOTAL_FORMS", 0))
        for i in range(answers_count, total_forms):
            post_data[f"choices-{i}-DELETE"] = "on"

        formset = ChoiceInlineFormSet(post_data, instance=question, prefix="choices")
        formset.required_count = answers_count

        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            question.refresh_from_db()
            next_question = _next_question_same_language(question)
            action = request.POST.get("submit_action", "save")
            messages.success(request, "Изменения сохранены.")
            if action == "next":
                if next_question:
                    return redirect("career_test:question_edit", pk=next_question.pk)
                messages.info(request, "Это последний вопрос в этом наборе.")
                return redirect(
                    f"{reverse('career_test:questions_list')}"
                    f"?lang={question.language}&suite={question.suite}"
                )
            return redirect("career_test:question_edit", pk=question.pk)
    else:
        form = QuestionForm(instance=question)
        formset = ChoiceInlineFormSet(instance=question, prefix="choices")

    return render(
        request,
        "career_test/editor/question_edit.html",
        {
            "form": form,
            "formset": formset,
            "question": question,
            "next_question": next_question,
            "mode": "edit",
            "selected_question_lang": selected_question_lang,
            "answers_count": answers_count,
        },
    )


@staff_member_required
def question_delete(request, pk: int):
    question = get_object_or_404(Question, pk=pk)

    if request.method == "POST":
        lang_q = question.language
        suite_q = question.suite
        question.delete()
        messages.success(request, "Вопрос удалён.")
        return redirect(f"{reverse('career_test:questions_list')}?lang={lang_q}&suite={suite_q}")

    return render(
        request,
        "career_test/editor/question_confirm_delete.html",
        {"question": question},
    )

