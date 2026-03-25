# Перезапись углублённых тестов: 60 уникальных текстов вопроса на уровень (исправление повторов).

from django.db import migrations

from career_test.data.level_deep import CEFR_LEVELS, build_deep_bank


def seed_deep_fr_en(apps, schema_editor):
    Question = apps.get_model("career_test", "Question")
    Choice = apps.get_model("career_test", "Choice")

    for lang in ("fr", "en"):
        for cefr in CEFR_LEVELS:
            suite = f"level_{cefr.lower()}"
            Question.objects.filter(language=lang, suite=suite).delete()
            rows = build_deep_bank(lang, cefr)
            for idx, row in enumerate(rows, start=1):
                if lang == "fr":
                    q = Question.objects.create(
                        language=lang,
                        suite=suite,
                        order=idx,
                        cefr_level=cefr,
                        text_fr=row["text_fr"],
                        text_ru=row["text_ru"],
                        text_en="",
                    )
                else:
                    q = Question.objects.create(
                        language=lang,
                        suite=suite,
                        order=idx,
                        cefr_level=cefr,
                        text_en=row["text_en"],
                        text_ru=row["text_ru"],
                        text_fr="",
                    )
                correct = row["correct"]
                w1, w2 = row["wrong"]
                slot = (idx - 1) % 3
                texts = [None, None, None]
                texts[slot] = correct
                others = [w1, w2]
                oi = 0
                for i in range(3):
                    if texts[i] is None:
                        texts[i] = others[oi]
                        oi += 1
                for i, txt in enumerate(texts):
                    Choice.objects.create(
                        question=q,
                        text_ru=txt,
                        text_fr="",
                        text_en="",
                        sort_order=i + 1,
                        is_correct=(i == slot),
                    )


def unseed_deep(apps, schema_editor):
    Question = apps.get_model("career_test", "Question")
    Question.objects.filter(suite__startswith="level_").delete()


class Migration(migrations.Migration):

    dependencies = [
        ("career_test", "0011_deep_tests_fr_en_content"),
    ]

    operations = [
        migrations.RunPython(seed_deep_fr_en, unseed_deep),
    ]
