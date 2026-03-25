# French (language=fr) questions: exactly 3 choices each (remove 4th distractor).

from django.db import migrations


def trim_fr_choices_to_three(apps, schema_editor):
    Question = apps.get_model("career_test", "Question")
    Choice = apps.get_model("career_test", "Choice")

    for q in Question.objects.filter(language="fr").order_by("order"):
        choices = list(q.choices.order_by("id"))
        while len(choices) > 3:
            last = choices.pop()
            Choice.objects.filter(pk=last.pk).delete()


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("career_test", "0003_fill_question_choice_i18n"),
    ]

    operations = [
        migrations.RunPython(trim_fr_choices_to_three, noop),
    ]
