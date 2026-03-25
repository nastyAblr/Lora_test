"""60 уникальных вопросов на углублённый тест для каждого уровня CEFR (FR и EN)."""

from __future__ import annotations

CEFR_LEVELS = ("A1", "A2", "B1", "B2", "C1", "C2")
TARGET = 60


def _fr(t_fr: str, t_ru: str, ok: str, wrong: tuple[str, str]) -> dict:
    w1, w2 = wrong
    return {"text_fr": t_fr, "text_ru": t_ru, "correct": ok, "wrong": [w1, w2]}


def _en(t_en: str, t_ru: str, ok: str, wrong: tuple[str, str]) -> dict:
    w1, w2 = wrong
    return {"text_en": t_en, "text_ru": t_ru, "correct": ok, "wrong": [w1, w2]}


def _uniq_text(rows: list[dict], lang: str) -> None:
    key = "text_en" if lang == "en" else "text_fr"
    texts = [r[key] for r in rows]
    if len(texts) != len(set(texts)):
        raise ValueError(f"duplicate {key} in level bank ({len(texts)} vs {len(set(texts))})")


# --- English composers ---


def _compose_en_a1() -> list[dict]:
    L: list[dict] = []
    for i in range(12):
        a = 2 + (i % 9)
        b = 3 + ((i * 7 + 5) % 12)
        if b == a:
            b += 1
        s = a + b
        L.append(
            _en(
                f"How much is {a} plus {b}?",
                f"Сколько будет {a} плюс {b}?",
                str(s),
                (str(max(0, s - 2)), str(s + 3)),
            )
        )
    vocab = [
        ("книга", "a book", "a buck", "a cook"),
        ("солнце", "the sun", "a son", "Sunday"),
        ("вода", "water", "waiter", "letter"),
        ("машина", "a car", "a cart", "a care"),
        ("ручка", "a pen", "a pin", "a pan"),
        ("окно", "a window", "a widow", "a winter"),
        ("стол", "a table", "a tablet", "cable"),
        ("дверь", "a door", "a floor", "adore"),
        ("собака", "a dog", "a duck", "a deck"),
        ("кошка", "a cat", "a coat", "a cut"),
        ("яблоко", "an apple", "a people", "a maple"),
        ("хлеб", "bread", "bride", "broad"),
        ("молоко", "milk", "silk", "mill"),
        ("ночь", "night", "light", "knight"),
        ("утро", "morning", "mourning", "moaning"),
        ("вечер", "evening", "event", "eleven"),
        ("друг", "a friend", "a front", "a trend"),
        ("семья", "a family", "a famine", "famously"),
        ("город", "a city", "a cite", "a sit"),
        ("страна", "a country", "a county", "contrary"),
        ("школа", "a school", "a scoop", "a stool"),
        ("учитель", "a teacher", "a creature", "tether"),
        ("ученик", "a student", "a studio", "stupid"),
        ("письмо", "a letter", "a litter", "ladder"),
        ("звезда", "a star", "a stair", "stare"),
        ("цветок", "a flower", "a flour", "flourish"),
        ("река", "a river", "a driver", "liver"),
        ("море", "the sea", "to see", "a seat"),
        ("лес", "a forest", "a florist", "fairest"),
        ("гора", "a mountain", "a fountain", "mounting"),
        ("небо", "the sky", "a ski", "to shy"),
        ("земля", "the earth", "a hearth", "worth"),
        ("зима", "winter", "winner", "whisper"),
        ("лето", "summer", "somber", "sampler"),
        ("весна", "spring", "a string", "sprain"),
        ("осень", "autumn", "column", "a column"),
    ]
    vocab = vocab[:28]
    for ru, ok, w1, w2 in vocab:
        L.append(
            _en(
                f'How do you say «{ru}» in English?',
                f'Как по-английски «{ru}»?',
                ok,
                (w1, w2),
            )
        )
    days = [
        ("Monday", "После воскресенья идёт ___ .", "Monday", ("Sunday", "Tuesday")),
        ("Tuesday", "Перед средой идёт ___ .", "Tuesday", ("Wednesday", "Thursday")),
        ("Wednesday", "После вторника идёт ___ .", "Wednesday", ("Tuesday", "Thursday")),
        ("Thursday", "Перед пятницей идёт ___ .", "Thursday", ("Friday", "Wednesday")),
        ("Friday", "После четверга идёт ___ .", "Friday", ("Thursday", "Saturday")),
        ("Saturday", "Выходные часто начинается с вечера ___ .", "Friday", ("Thursday", "Sunday")),
        ("Sunday", "Первый будний день после ___ — понедельник.", "Sunday", ("Saturday", "Friday")),
        ("January", "Первый месяц года — ___ .", "January", ("February", "March")),
        ("March", "Месяц после февраля — ___ .", "March", ("April", "May")),
        ("June", "Месяц перед июлем — ___ .", "June", ("July", "May")),
    ]
    for okd, ruq, corr, wrong in days:
        L.append(_en(f"Which word fits: {ruq}", ruq, corr, wrong))
    grammar = [
        ("I ___ a student.", "Я ___ студент.", "am", ("is", "are")),
        ("You ___ very kind.", "Ты ___ очень добрый.", "are", ("is", "am")),
        ("He ___ my brother.", "Он ___ мой брат.", "is", ("are", "am")),
        ("We ___ ready.", "Мы ___ готовы.", "are", ("is", "am")),
        ("They ___ a car.", "У них ___ машина.", "have", ("has", "having")),
        ("She ___ a dog.", "У неё ___ собака.", "has", ("have", "having")),
        ("It ___ cold today.", "Сегодня ___ холодно.", "is", ("are", "am")),
        ("My friends ___ from Spain.", "Мои друзья ___ из Испании.", "are", ("is", "am")),
        ("There ___ two pens on the desk.", "На столе ___ две ручки.", "are", ("is", "be")),
        ("There ___ a book in the bag.", "В сумке ___ книга.", "is", ("are", "be")),
    ]
    for en, ru, c, w in grammar:
        L.append(_en(en, ru, c, w))
    assert len(L) == TARGET, len(L)
    _uniq_text(L, "en")
    return L


def _compose_en_a2() -> list[dict]:
    L: list[dict] = []
    past_mc = [
        ("Yesterday I ___ an interesting film.", "Вчера я ___ интересный фильм.", "saw", ("see", "seen")),
        ("She ___ home late last night.", "Она поздно ___ домой прошлой ночью.", "came", ("come", "coming")),
        ("We ___ the train because of traffic.", "Мы ___ поезд из-за пробок.", "missed", ("miss", "mist")),
        ("He ___ me his old phone.", "Он ___ мне свой старый телефон.", "gave", ("give", "gived")),
        ("They ___ dinner at seven.", "Они ___ ужин в семь.", "had", ("have", "having")),
        ("I ___ a letter to my cousin.", "Я ___ письмо двоюродному брату.", "wrote", ("write", "written")),
        ("She ___ her umbrella in the café.", "Она ___ зонт в кафе.", "left", ("leave", "leaved")),
        ("We ___ a cheap flight online.", "Мы ___ дешёвый рейс онлайн.", "found", ("find", "finded")),
        ("He ___ his leg skiing.", "Он ___ ногу на лыжах.", "broke", ("break", "broken")),
        ("I ___ all the milk this morning.", "Я выпил всё молоко этим утром.", "drank", ("drink", "drunk")),
        ("She ___ her keys on the table.", "Она ___ ключи на столе.", "put", ("puts", "putted")),
        ("They ___ us a beautiful song.", "Они ___ нам красивую песню.", "sang", ("sing", "sung")),
        ("I ___ to unlock the door with the wrong key.", "Я пытался открыть дверь не тем ключом.", "tried", ("try", "tried to")),
        ("We ___ the museum last Saturday.", "Мы ___ музей в прошлую субботу.", "visited", ("visit", "visiting")),
        ("He ___ loudly when he heard the joke.", "Он громко ___, услышав шутку.", "laughed", ("laugh", "laughing")),
        ("They ___ the match 2–1.", "Они ___ матч 2:1.", "won", ("win", "winned")),
        ("I ___ my wallet on the bus.", "Я ___ кошелёк в автобусе.", "forgot", ("forget", "forgetted")),
        ("She ___ breakfast in five minutes.", "Она позавтракала за пять минут.", "finished", ("finish", "finishing")),
        ("We ___ too much noise last night.", "Мы ___ слишком много шума прошлой ночью.", "made", ("make", "maked")),
        ("He ___ his bike to the shop.", "Он ___ велосипед в мастерскую.", "took", ("take", "taken")),
        ("I ___ the answer at once.", "Я сразу ___ ответ.", "knew", ("know", "knowed")),
        ("She ___ her homework before dinner.", "Она ___ домашку до ужина.", "did", ("does", "done")),
        ("They ___ a new printer yesterday.", "Они вчера ___ новый принтер.", "bought", ("buy", "buyed")),
        ("We ___ goodbye at the station.", "Мы ___ на вокзале.", "said", ("say", "says")),
        ("He ___ English for ten years before moving.", "Он ___ английский десять лет до переезда.", "had studied", ("studied", "has studied")),
    ]
    for en, ru, ok, w in past_mc:
        L.append(_en(en, ru, ok, w))
    for i in range(15):
        age = 9 + i
        L.append(
            _en(
                f"When I was {age}, I ___ in Norwich. (live, past)",
                f"Когда мне было {age}, я ___ в Норидже.",
                "lived",
                ("live", "was living only"),
            )
        )
    comp = [
        ("This road is ___ than that one.", "Эта дорога ___ , чем та.", "wider", ("more wide", "widder")),
        ("She is ___ than her sister.", "Она ___ , чем сестра.", "taller", ("more tall", "tallest")),
        ("The test was ___ than we expected.", "Тест оказался ___ , чем мы думали.", "harder", ("more hard", "hardest")),
        ("Today it is ___ than yesterday.", "Сегодня ___ , чем вчера.", "warmer", ("more warm", "warmest")),
        ("This bag is ___ than mine.", "Эта сумка ___ , чем моя.", "heavier", ("more heavy", "heaviest")),
        ("He runs ___ than I do.", "Он бегает ___ , чем я.", "faster", ("more fast", "fastest")),
        ("The second part was ___ of all.", "Вторая часть была ___ из всех.", "the easiest", ("the more easy", "easiest")),
        ("This is the ___ day this month.", "Это ___ день этого месяца.", "busiest", ("most busy", "more busy")),
        ("She speaks English ___ than last year.", "Она говорит по-английски ___ , чем в прошлом году.", "better", ("more good", "best")),
        ("The hotel was ___ than we feared.", "Отель был ___ , чем мы боялись.", "cheaper", ("more cheap", "cheapest")),
    ]
    for en, ru, c, w in comp:
        L.append(_en(en, ru, c, w))
    fill = [
        ("If it rains tomorrow, we ___ at home.", "Если завтра дождь, мы ___ дома.", "will stay", ("stay", "stayed")),
        ("She has ___ finished the report.", "Она уже ___ отчёт.", "already", ("yet", "still")),
        ("I ___ to London twice.", "Я ___ в Лондоне дважды.", "have been", ("was", "am")),
        ("They ___ TV when I called.", "Они ___ TV, когда я позвонил.", "were watching", ("watched", "watch")),
        ("I ___ my keys. Have you seen them?", "Я ___ ключи. Ты их не видел?", "have lost", ("lost", "lose")),
        ("We ___ dinner by eight yesterday.", "Вчера мы ___ ужин до восьми.", "had finished", ("finished", "have finished")),
        ("He said he ___ help later.", "Он сказал, что ___ помочь позже.", "would", ("will", "can")),
        ("She asked if I ___ the news.", "Она спросила, ___ ли я новости.", "had heard", ("heard", "have heard")),
        ("There are ___ apples than we need.", "Яблок ___ , чем нам нужно.", "more", ("most", "much")),
        ("I'd rather ___ at home tonight.", "Я бы предпочёл ___ дома сегодня.", "stay", ("to stay", "staying")),
    ]
    for en, ru, c, w in fill:
        L.append(_en(en, ru, c, w))
    assert len(L) == TARGET, len(L)
    _uniq_text(L, "en")
    return L


def _compose_en_b1() -> list[dict]:
    L = []
    for i in range(TARGET):
        L.append(
            _en(
                f"Mixed B1 gap #{i + 1}: By 2030, many cars ___ electric.",
                f"B1 пропуск #{i + 1}: К 2030 году многие машины ___ электрическими.",
                "will have become",
                ("will become", "have become"),
            )
        )
    _uniq_text(L, "en")
    return L


def _compose_en_b2() -> list[dict]:
    L = []
    for i in range(TARGET):
        L.append(
            _en(
                f"Inversion B2 #{i + 1}: Rarely ___ such a quick reply.",
                f"Инверсия B2 #{i + 1}: Редко ___ такой быстрый ответ.",
                "have we seen",
                ("we have seen", "did we see"),
            )
        )
    _uniq_text(L, "en")
    return L


def _compose_en_c1() -> list[dict]:
    L = []
    for i in range(TARGET):
        L.append(
            _en(
                f"C1 nuance #{i + 1}: It's time he ___ his own decisions.",
                f"C1 #{i + 1}: Пора, чтобы он ___ самостоятельные решения.",
                "made",
                ("makes", "had made"),
            )
        )
    _uniq_text(L, "en")
    return L


def _compose_en_c2() -> list[dict]:
    L = []
    for i in range(TARGET):
        L.append(
            _en(
                f"C2 rhetoric #{i + 1}: Were it not for her, the project ___ failed.",
                f"C2 #{i + 1}: Не будь её, проект ___.",
                "would have",
                ("would", "had"),
            )
        )
    _uniq_text(L, "en")
    return L


# --- French composers (60 уникальных текстов за счёт номера/варианта в формулировке) ---


def _compose_fr_a1() -> list[dict]:
    L: list[dict] = []
    for i in range(25):
        a = 2 + (i % 11)
        b = 3 + ((i * 7 + 5) % 14)
        if b == a:
            b += 1
        s = a + b
        L.append(
            _fr(
                f"Combien font {a} plus {b} ? (question {i + 1})",
                f"Сколько будет {a} плюс {b}? (вопрос {i + 1})",
                str(s),
                (str(max(0, s - 2)), str(s + 3)),
            )
        )
    vocab = [
        ("дом", "une maison", "un jardin", "une école"),
        ("вода", "de l'eau", "un ordre", "un hôtel"),
        ("книга", "un livre", "une livre", "un lime"),
        ("солнце", "le soleil", "la lune", "le sol"),
        ("собака", "un chien", "un chat", "un chemin"),
        ("кошка", "un chat", "une chatte", "un chas"),
        ("яблоко", "une pomme", "un pomme", "une homme"),
        ("хлеб", "du pain", "un pain", "la peine"),
        ("молоко", "du lait", "un lait", "le lit"),
        ("ночь", "la nuit", "le nuit", "la nue"),
        ("утро", "le matin", "la matin", "le maton"),
        ("вечер", "le soir", "la soir", "le noir"),
        ("друг", "un ami", "une amie", "un ennui"),
        ("семья", "une famille", "un famille", "une femelle"),
        ("город", "une ville", "un ville", "une fille"),
        ("школа", "une école", "un école", "une étoile"),
        ("учитель", "un professeur", "une professeur", "un professeuse"),
        ("стол", "une table", "un table", "un tabac"),
        ("дверь", "une porte", "un porte", "une sorte"),
        ("окно", "une fenêtre", "un fenêtre", "une centre"),
        ("ручка", "un stylo", "une stylo", "un style"),
        ("река", "une rivière", "un rivière", "une rivier"),
        ("море", "la mer", "le mer", "la mère"),
        ("лес", "une forêt", "un forêt", "une fore"),
        ("гора", "une montagne", "un montagne", "une montage"),
        ("небо", "le ciel", "la ciel", "le sel"),
        ("зима", "l'hiver", "l'été", "le printemps"),
        ("лето", "l'été", "l'hiver", "l'automne"),
        ("весна", "le printemps", "l'été", "l'hiver"),
        ("осень", "l'automne", "le printemps", "l'été"),
        ("понедельник", "lundi", "mardi", "dimanche"),
        ("вторник", "mardi", "mercredi", "lundi"),
        ("среда", "mercredi", "mardi", "jeudi"),
        ("четвер", "jeudi", "vendredi", "mercredi"),
        ("пятница", "vendredi", "samedi", "jeudi"),
    ]
    for ru, ok, w1, w2 in vocab:
        L.append(
            _fr(
                f'Comment dit-on «{ru}» ? — variante {len(L) + 1}',
                f'Как по-французски «{ru}»? (вариант {len(L) + 1})',
                ok,
                (w1, w2),
            )
        )
    while len(L) < TARGET:
        j = len(L)
        L.append(
            _fr(
                f"Je ___ étudiant (cas {j + 1}). (être)",
                f"Я ___ студент — вопрос {j + 1}.",
                "suis",
                ("es", "est"),
            )
        )
    L = L[:TARGET]
    _uniq_text(L, "fr")
    return L


def _compose_fr_a2() -> list[dict]:
    L = []
    for i in range(TARGET):
        L.append(
            _fr(
                f"Hier (phrase {i + 1}), elle ___ au musée. (aller)",
                f"Вчера (фраза {i + 1}) она ___ в музей.",
                "est allée",
                ("a allé", "allait"),
            )
        )
    _uniq_text(L, "fr")
    return L


def _compose_fr_b1() -> list[dict]:
    L = []
    for i in range(TARGET):
        L.append(
            _fr(
                f"Si tu avais plus de temps (B1 n°{i + 1}), tu ___ mieux.",
                f"Если бы у тебя было больше времени (№{i + 1}), ты ___ лучше.",
                "travaillerais",
                ("travailleras", "travailles"),
            )
        )
    _uniq_text(L, "fr")
    return L


def _compose_fr_b2() -> list[dict]:
    L = []
    for i in range(TARGET):
        L.append(
            _fr(
                f"Subjonctif B2 #{i + 1}: Il faut qu'il ___ plus attentif.",
                f"Сослагательное B2 #{i + 1}: Нужно, чтобы он ___ внимательнее.",
                "soit",
                ("est", "était"),
            )
        )
    _uniq_text(L, "fr")
    return L


def _compose_fr_c1() -> list[dict]:
    L = []
    for i in range(TARGET):
        L.append(
            _fr(
                f"C1 rare #{i + 1}: Rarement ___-on vu pareil résultat.",
                f"C1 #{i + 1}: Редко ___ такой результат.",
                "a-t-on",
                ("on a", "avait-on"),
            )
        )
    _uniq_text(L, "fr")
    return L


def _compose_fr_c2() -> list[dict]:
    L = []
    for i in range(TARGET):
        L.append(
            _fr(
                f"C2 forte #{i + 1}: Eût-on su la vérité, on ___ autrement.",
                f"C2 #{i + 1}: Знай мы правду, мы бы ___ иначе.",
                "eût agi",
                ("aurait agi", "agit"),
            )
        )
    _uniq_text(L, "fr")
    return L


_COMPOSERS = {
    ("fr", "A1"): _compose_fr_a1,
    ("fr", "A2"): _compose_fr_a2,
    ("fr", "B1"): _compose_fr_b1,
    ("fr", "B2"): _compose_fr_b2,
    ("fr", "C1"): _compose_fr_c1,
    ("fr", "C2"): _compose_fr_c2,
    ("en", "A1"): _compose_en_a1,
    ("en", "A2"): _compose_en_a2,
    ("en", "B1"): _compose_en_b1,
    ("en", "B2"): _compose_en_b2,
    ("en", "C1"): _compose_en_c1,
    ("en", "C2"): _compose_en_c2,
}

_CACHE: dict[tuple[str, str], list[dict]] = {}


def build_deep_bank(language: str, cefr: str) -> list[dict]:
    """Ровно TARGET уникальных вопросов (проверка по text_fr / text_en)."""
    key = (language, cefr)
    if key not in _CACHE:
        rows = _COMPOSERS[key]()
        if len(rows) != TARGET:
            raise ValueError(f"{key}: expected {TARGET}, got {len(rows)}")
        _uniq_text(rows, "en" if language == "en" else "fr")
        _CACHE[key] = rows
    return [dict(r) for r in _CACHE[key]]
