# Замена содержимого первых пяти FR-вопросов (новые темы + варианты по правилу (order-1)%3).

from django.db import migrations

from career_test.data.fr_questions import FR_MIXED_30


def update_fr_first_five(apps, schema_editor):
    Question = apps.get_model("career_test", "Question")
    Choice = apps.get_model("career_test", "Choice")

    for idx, row in enumerate(FR_MIXED_30[:5], start=1):
        q = Question.objects.get(language="fr", order=idx)
        q.cefr_level = row["cefr"]
        q.text_fr = row["text_fr"]
        q.text_ru = row["text_ru"]
        q.save()
        Choice.objects.filter(question=q).delete()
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
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("career_test", "0007_fr_30_questions_mixed_cefr"),
    ]

    operations = [
        migrations.RunPython(update_fr_first_five, noop_reverse),
    ]
