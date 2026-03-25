# Generated manually: FR/EN/RU texts for 5 parallel questions (fr order 1–5, en order 6–10).

from django.db import migrations


TOPICS = [
    {
        "order_fr": 1,
        "order_en": 6,
        "text_ru": "Какой город является столицей Франции?",
        "text_fr": "Quelle est la capitale de la France ?",
        "text_en": "What is the capital of France?",
        "choices": [
            {"ru": "Париж", "fr": "Paris", "en": "Paris", "correct": True},
            {"ru": "Лион", "fr": "Lyon", "en": "Lyon", "correct": False},
            {"ru": "Марсель", "fr": "Marseille", "en": "Marseille", "correct": False},
            {"ru": "Тулуза", "fr": "Toulouse", "en": "Toulouse", "correct": False},
        ],
    },
    {
        "order_fr": 2,
        "order_en": 7,
        "text_ru": "Какого цвета небо в ясный день?",
        "text_fr": "Quelle est la couleur du ciel par temps clair ?",
        "text_en": "What color is the sky on a clear day?",
        "choices": [
            {"ru": "Синий", "fr": "Bleu", "en": "Blue", "correct": True},
            {"ru": "Красный", "fr": "Rouge", "en": "Red", "correct": False},
            {"ru": "Зелёный", "fr": "Vert", "en": "Green", "correct": False},
            {"ru": "Чёрный", "fr": "Noir", "en": "Black", "correct": False},
        ],
    },
    {
        "order_fr": 3,
        "order_en": 8,
        "text_ru": "Сколько континентов на Земле?",
        "text_fr": "Combien de continents y a-t-il sur Terre ?",
        "text_en": "How many continents are there on Earth?",
        "choices": [
            {"ru": "7", "fr": "7", "en": "7", "correct": True},
            {"ru": "5", "fr": "5", "en": "5", "correct": False},
            {"ru": "6", "fr": "6", "en": "6", "correct": False},
            {"ru": "8", "fr": "8", "en": "8", "correct": False},
        ],
    },
    {
        "order_fr": 4,
        "order_en": 9,
        "text_ru": "Какой из перечисленных языков является официальным в Канаде?",
        "text_fr": "Quelle est la langue officielle du Canada ?",
        "text_en": "Which of these languages is an official language of Canada?",
        "choices": [
            {"ru": "Английский", "fr": "Anglais", "en": "English", "correct": True},
            {"ru": "Испанский", "fr": "Espagnol", "en": "Spanish", "correct": False},
            {"ru": "Немецкий", "fr": "Allemand", "en": "German", "correct": False},
            {"ru": "Итальянский", "fr": "Italien", "en": "Italian", "correct": False},
        ],
    },
    {
        "order_fr": 5,
        "order_en": 10,
        "text_ru": "Какое животное называют «царём зверей»?",
        "text_fr": "Quel animal est connu comme le roi de la jungle ?",
        "text_en": "Which animal is known as the king of the jungle?",
        "choices": [
            {"ru": "Лев", "fr": "Lion", "en": "Lion", "correct": True},
            {"ru": "Слон", "fr": "Éléphant", "en": "Elephant", "correct": False},
            {"ru": "Тигр", "fr": "Tigre", "en": "Tiger", "correct": False},
            {"ru": "Медведь", "fr": "Ours", "en": "Bear", "correct": False},
        ],
    },
]


def fill_questions_and_choices(apps, schema_editor):
    Question = apps.get_model("career_test", "Question")
    Choice = apps.get_model("career_test", "Choice")

    for topic in TOPICS:
        for lang, order in (
            ("fr", topic["order_fr"]),
            ("en", topic["order_en"]),
        ):
            try:
                q = Question.objects.get(language=lang, order=order)
            except Question.DoesNotExist:
                continue

            q.text_ru = topic["text_ru"]
            q.text_fr = topic["text_fr"]
            q.text_en = topic["text_en"]
            q.save(update_fields=["text_ru", "text_fr", "text_en"])

            choices = list(q.choices.order_by("id"))
            for i, payload in enumerate(topic["choices"]):
                if i >= len(choices):
                    break
                c = choices[i]
                c.text_ru = payload["ru"]
                c.text_fr = payload["fr"]
                c.text_en = payload["en"]
                c.is_correct = payload["correct"]
                c.save(update_fields=["text_ru", "text_fr", "text_en", "is_correct"])


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("career_test", "0002_alter_question_options_question_language_and_more"),
    ]

    operations = [
        migrations.RunPython(fill_questions_and_choices, noop_reverse),
    ]
