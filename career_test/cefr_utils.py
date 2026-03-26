"""Рекомендация уровня CEFR по ответам скринингового теста."""

from __future__ import annotations

from typing import Any

from .models import Choice, Question

CEFR_ORDER = ("A1", "A2", "B1", "B2", "C1", "C2")

LEVEL_SLUG_TO_CEFR = {
    "a1": "A1",
    "a2": "A2",
    "b1": "B1",
    "b2": "B2",
    "c1": "C1",
    "c2": "C2",
}

CEFR_TO_SLUG = {code: slug for slug, code in LEVEL_SLUG_TO_CEFR.items()}

CEFR_DISPLAY_RU = {
    "A1": "A1 — начальный",
    "A2": "A2 — элементарный",
    "B1": "B1 — средний",
    "B2": "B2 — выше среднего",
    "C1": "C1 — продвинутый",
    "C2": "C2 — владение в совершенстве",
}


def cefr_to_suite_code(cefr: str) -> str:
    return f"level_{cefr.lower()}"


def suite_to_cefr(suite: str) -> str | None:
    if not suite.startswith("level_"):
        return None
    tail = suite[6:].upper()
    if tail in CEFR_ORDER:
        return tail
    return None


def build_cefr_breakdown(answers_dict: dict, language: str) -> dict[str, dict[str, int]]:
    stats = {lev: {"correct": 0, "total": 0} for lev in CEFR_ORDER}
    if not answers_dict:
        return stats

    q_ids = []
    for k in answers_dict:
        try:
            q_ids.append(int(k))
        except (TypeError, ValueError):
            continue

    questions = Question.objects.filter(pk__in=q_ids, language=language)
    q_map = {q.pk: q for q in questions}

    for qid_str, choice_id in answers_dict.items():
        try:
            qid = int(qid_str)
            cid = int(choice_id)
        except (TypeError, ValueError):
            continue
        q = q_map.get(qid)
        if not q or q.cefr_level not in stats:
            continue
        lev = q.cefr_level
        stats[lev]["total"] += 1
        try:
            ch = Choice.objects.get(pk=cid, question_id=qid)
            if ch.is_correct:
                stats[lev]["correct"] += 1
        except Choice.DoesNotExist:
            pass

    return stats


def infer_recommended_cefr(breakdown: dict[str, dict[str, int]]) -> str:
    """Уровень: с A1 к C2, пока в полосе хотя бы 2 вопроса и доля верных ≥ 50%.

    Одна удача на одном вопросе C1/C2 больше не поднимает итог (старая логика с
    обратным проходом и правилом «1 из 1 верно → этот уровень» давала C2 при 10/30).
    Вопросы с t == 1 не расширяют рекомендацию вверх.
    """
    tot_t = sum(breakdown[l]["total"] for l in CEFR_ORDER)
    tot_c = sum(breakdown[l]["correct"] for l in CEFR_ORDER)
    if tot_t == 0:
        return "A1"

    qualified: str | None = None
    for lev in CEFR_ORDER:
        t = breakdown[lev]["total"]
        c = breakdown[lev]["correct"]
        if t == 0:
            continue
        ratio = c / t
        if t >= 2:
            if ratio >= 0.5:
                qualified = lev
            else:
                break
        # t == 1: не повышаем qualified (избегаем «1/1 на C2 → весь тест C2»)

    if qualified is not None:
        return qualified

    pct = tot_c / tot_t * 100
    bands = (
        ("A1", 28),
        ("A2", 45),
        ("B1", 58),
        ("B2", 70),
        ("C1", 85),
        ("C2", 101),
    )
    for lev, hi in bands:
        if pct < hi:
            return lev
    return "C2"


def recommend_for_session(
    answers_dict: dict,
    language: str,
    test_suite: str,
) -> tuple[str, dict[str, dict[str, int]]]:
    breakdown = build_cefr_breakdown(answers_dict, language)
    if test_suite == "mixed":
        return infer_recommended_cefr(breakdown), breakdown
    cefr = suite_to_cefr(test_suite)
    if cefr:
        return cefr, breakdown
    if test_suite.startswith("topic_a1_"):
        return "A1", breakdown
    return infer_recommended_cefr(breakdown), breakdown


def breakdown_for_template(breakdown: dict[str, dict[str, int]]) -> list[dict[str, Any]]:
    rows = []
    for lev in CEFR_ORDER:
        t = breakdown[lev]["total"]
        c = breakdown[lev]["correct"]
        rows.append(
            {
                "level": lev,
                "correct": c,
                "total": t,
                "pct": round(100 * c / t) if t else None,
            }
        )
    return rows


def level_deep_test_question_count(language: str, suite: str) -> int:
    return Question.objects.filter(language=language, suite=suite).count()
