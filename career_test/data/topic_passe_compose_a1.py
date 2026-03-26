"""Тематический тест A1: passé composé (только français)."""

from __future__ import annotations

BLOCK_SIZE = 20
NUM_BLOCKS = 2
TARGET = BLOCK_SIZE * NUM_BLOCKS


def passe_compose_block_bounds(block: int) -> tuple[int, int]:
    """Диапазон `order` в БД для блока 1 … NUM_BLOCKS (включительно)."""
    if block not in tuple(range(1, NUM_BLOCKS + 1)):
        raise ValueError(f"block must be 1..{NUM_BLOCKS}, got {block}")
    lo = (block - 1) * BLOCK_SIZE + 1
    hi = block * BLOCK_SIZE
    return lo, hi


def _fr(t_fr: str, t_ru: str, ok: str, wrong: tuple[str, str]) -> dict:
    w1, w2 = wrong
    return {"text_fr": t_fr, "text_ru": t_ru, "correct": ok, "wrong": [w1, w2]}


def _uniq_text_fr(rows: list[dict]) -> None:
    texts = [r["text_fr"] for r in rows]
    if len(texts) != len(set(texts)):
        raise ValueError(
            f"duplicate text_fr in passé composé A1 bank ({len(texts)} vs {len(set(texts))})"
        )


def build_passe_compose_a1_bank() -> list[dict]:
    """Ровно TARGET вопросов; варианты ответов — формы на французском (в поле text_ru при загрузке)."""
    L: list[dict] = []
    items: list[tuple[str, str, str, tuple[str, str]]] = [
        (
            "Hier, je ___ avec Paul. (parler) — n°{n}",
            "Вчера я ___ с Полом.",
            "ai parlé",
            ("parle", "parlais"),
        ),
        (
            "Tu ___ ton travail hier soir. (finir) — n°{n}",
            "Ты ___ свою работу вчера вечером.",
            "as fini",
            ("finis", "finissais"),
        ),
        (
            "Elle ___ un cadeau pour sa mère. (choisir) — n°{n}",
            "Она ___ подарок для мамы.",
            "a choisi",
            ("choisit", "choisissait"),
        ),
        (
            "Nous ___ brièvement. (répondre) — n°{n}",
            "Мы ответили кратко.",
            "avons répondu",
            ("répondons", "répondions"),
        ),
        (
            "Vous ___ le bus très longtemps. (attendre) — n°{n}",
            "Вы долго ждали автобус.",
            "avez attendu",
            ("attendez", "attendiez"),
        ),
        (
            "Ils ___ leur ancienne maison. (vendre) — n°{n}",
            "Они продали старый дом.",
            "ont vendu",
            ("vendent", "vendaient"),
        ),
        (
            "Je ___ le train à huit heures. (prendre) — n°{n}",
            "Я поехал на поезде в восемь.",
            "ai pris",
            ("prends", "prenais"),
        ),
        (
            "Il ___ ses devoirs avant le dîner. (faire) — n°{n}",
            "Он сделал уроки до ужина.",
            "a fait",
            ("fait", "faisait"),
        ),
        (
            "Nous ___ un film intéressant. (voir) — n°{n}",
            "Мы посмотрели интересный фильм.",
            "avons vu",
            ("voyons", "voyions"),
        ),
        (
            "Tu ___ ouvrir cette fenêtre. (pouvoir) — n°{n}",
            "Ты смог(ла) открыть это окно.",
            "as pu",
            ("peux", "pouvais"),
        ),
        (
            "Elle ___ rester à la maison. (vouloir) — n°{n}",
            "Она захотела остаться дома.",
            "a voulu",
            ("veut", "voulait"),
        ),
        (
            "Je ___ partir tôt ce jour-là. (devoir) — n°{n}",
            "Мне пришлось уехать рано.",
            "ai dû",
            ("dois", "devais"),
        ),
        (
            "Il ___ tout de suite la réponse. (savoir) — n°{n}",
            "Он сразу узнал ответ.",
            "a su",
            ("sait", "savait"),
        ),
        (
            "Elle ___ une carte postale. (écrire) — n°{n}",
            "Она написала открытку.",
            "a écrit",
            ("écrit", "écrivait"),
        ),
        (
            "Nous ___ ce magazine hier. (lire) — n°{n}",
            "Мы прочитали этот журнал вчера.",
            "avons lu",
            ("lisons", "lisions"),
        ),
        (
            "Ils ___ le musée samedi. (visiter) — n°{n}",
            "Они посетили музей в субботу.",
            "ont visité",
            ("visitent", "visitaient"),
        ),
        (
            "Tu ___ dans le jardin. (jouer) — n°{n}",
            "Ты играл(а) в саду.",
            "as joué",
            ("joues", "jouais"),
        ),
        (
            "Elle ___ la porte avec une clé. (ouvrir) — n°{n}",
            "Она открыла дверь ключом.",
            "a ouvert",
            ("ouvre", "ouvrait"),
        ),
        (
            "Je ___ le livre sur la chaise. (mettre) — n°{n}",
            "Я положил(а) книгу на стул.",
            "ai mis",
            ("mets", "mettais"),
        ),
        (
            "Il ___ enfin la vérité. (dire) — n°{n}",
            "Он наконец сказал правду.",
            "a dit",
            ("dit", "disait"),
        ),
        (
            "Nous ___ de l'eau très froide. (boire) — n°{n}",
            "Мы выпили очень холодную воду.",
            "avons bu",
            ("buvons", "buvions"),
        ),
        (
            "Vous ___ vite jusqu'au marché. (courir) — n°{n}",
            "Вы быстро добежали до рынка.",
            "avez couru",
            ("courez", "couriez"),
        ),
        (
            "Je ___ à l'école à pied hier. (aller) — n°{n}",
            "Вчера я пошёл в школу пешком.",
            "suis allé",
            ("ai allé", "allais"),
        ),
        (
            "Elle ___ au cinéma avec nous. (aller) — n°{n}",
            "Она пошла с нами в кино.",
            "est allée",
            ("a allé", "allait"),
        ),
        (
            "Nous ___ en retard au rendez-vous. (arriver) — n°{n}",
            "Мы опоздали на встречу.",
            "sommes arrivés",
            ("avons arrivé", "arrivions"),
        ),
        (
            "Il ___ ce matin très tôt. (venir) — n°{n}",
            "Он пришёл сегодня очень рано.",
            "est venu",
            ("a venu", "venait"),
        ),
        (
            "Elles ___ ensemble à la fête. (venir) — n°{n}",
            "Они пришли на праздник вместе.",
            "sont venues",
            ("ont venues", "venaient"),
        ),
        (
            "Je ___ tôt du bureau. (partir) — n°{n}",
            "Я рано ушёл из офиса.",
            "suis parti",
            ("ai parti", "partais"),
        ),
        (
            "Nous ___ du supermarché. (sortir) — n°{n}",
            "Мы вышли из супермаркета.",
            "sommes sortis",
            ("avons sorti", "sortions"),
        ),
        (
            "Il ___ dans la salle en silence. (entrer) — n°{n}",
            "Он тихо вошёл в зал.",
            "est entré",
            ("a entré", "entrait"),
        ),
        (
            "Tu ___ (fille) dans la chambre bleue. (entrer) — n°{n}",
            "Ты (девушка) вошла в синюю комнату.",
            "es entrée",
            ("as entrée", "entrais"),
        ),
        (
            "Les enfants ___ l'escalier. (descendre) — n°{n}",
            "Дети спустились по лестнице.",
            "sont descendus",
            ("ont descendu", "descendaient"),
        ),
        (
            "Je ___ à six heures précises. (se réveiller) — n°{n}",
            "Я проснулся ровно в шесть.",
            "me suis réveillé",
            ("me réveille", "me réveillais"),
        ),
        (
            "Elle ___ tôt aujourd'hui. (se lever) — n°{n}",
            "Она рано встала сегодня.",
            "s'est levée",
            ("se lève", "se levait"),
        ),
        (
            "Nous ___ à onze heures. (se coucher) — n°{n}",
            "Мы легли спать в одиннадцать.",
            "nous sommes couchés",
            ("nous couchons", "nous couchions"),
        ),
        (
            "Elle n'a pas ___ ton message. (comprendre) — n°{n}",
            "Она не поняла твоё сообщение.",
            "compris",
            ("comprend", "comprenait"),
        ),
        (
            "On ___ à Lyon l'année dernière. (habiter) — n°{n}",
            "Мы жили в Лионе в прошлом году.",
            "a habité",
            ("habite", "habitait"),
        ),
        (
            "Elle ___ dans la rivière. (se baigner) — n°{n}",
            "Она искупалась в реке.",
            "s'est baignée",
            ("se baigne", "se baignait"),
        ),
        (
            "Il ___ à la montagne en train. (monter) — n°{n}",
            "Он поехал в горы на поезде.",
            "est monté",
            ("a monté", "montait"),
        ),
        (
            "Hier soir, nous ___ de la pizza. (manger) — n°{n}",
            "Вчера вечером мы поели пиццу.",
            "avons mangé",
            ("mangeons", "mangions"),
        ),
    ]
    if len(items) != TARGET:
        raise ValueError(f"expected {TARGET} passé composé items, got {len(items)}")
    for i, (t_fr, t_ru, ok, wrong) in enumerate(items, start=1):
        L.append(_fr(t_fr.format(n=i), t_ru, ok, wrong))
    _uniq_text_fr(L)
    return L
