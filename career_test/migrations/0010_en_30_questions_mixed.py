# 30 английских вопросов скрининга (mixed); та же схема позиций верного ответа, что у FR.

from django.db import migrations

from career_test.data.en_questions import EN_MIXED_30


def seed_en_30(apps, schema_editor):
    Question = apps.get_model("career_test", "Question")
    Choice = apps.get_model("career_test", "Choice")

    Question.objects.filter(language="en", suite="mixed").delete()

    for idx, row in enumerate(EN_MIXED_30, start=1):
        q = Question.objects.create(
            language="en",
            suite="mixed",
            order=idx,
            cefr_level=row["cefr"],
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


def noop_reverse(apps, schema_editor):
    Question = apps.get_model("career_test", "Question")
    Question.objects.filter(language="en", suite="mixed").delete()


class Migration(migrations.Migration):

    dependencies = [
        ("career_test", "0009_question_suite_level_tests"),
    ]

    operations = [
        migrations.RunPython(seed_en_30, noop_reverse),
    ]
