# 30 французских вопросов смешанных уровней; правильный ответ по кругу на позициях 1, 2, 3.

from django.db import migrations

from career_test.data.fr_questions import FR_MIXED_30


def seed_fr_30(apps, schema_editor):
    Question = apps.get_model("career_test", "Question")
    Choice = apps.get_model("career_test", "Choice")

    Question.objects.filter(language="fr").delete()

    for idx, row in enumerate(FR_MIXED_30, start=1):
        q = Question.objects.create(
            language="fr",
            order=idx,
            cefr_level=row["cefr"],
            text_fr=row["text_fr"],
            text_ru=row["text_ru"],
            text_en="",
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

    # У старых вопросов (en/ru) после AddField sort_order мог остаться 1 у всех вариантов
    for q in Question.objects.all():
        for i, c in enumerate(
            Choice.objects.filter(question=q).order_by("id"), start=1
        ):
            Choice.objects.filter(pk=c.pk).update(sort_order=i)


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("career_test", "0006_question_cefr_level"),
    ]

    operations = [
        migrations.RunPython(seed_fr_30, noop_reverse),
    ]
