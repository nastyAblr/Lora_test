"""Общий тест по французскому: 30 вопросов (лексика и грамматика A1–A2)."""

from __future__ import annotations

TARGET = 30


def _fr(t_fr: str, t_ru: str, ok: str, wrong: tuple[str, str], cefr: str = "A1") -> dict:
    w1, w2 = wrong
    return {
        "text_fr": t_fr,
        "text_ru": t_ru,
        "correct": ok,
        "wrong": [w1, w2],
        "cefr": cefr,
    }


def _uniq_text_fr(rows: list[dict]) -> None:
    texts = [r["text_fr"] for r in rows]
    if len(texts) != len(set(texts)):
        raise ValueError(f"duplicate text_fr in fr_core_30 ({len(texts)} vs {len(set(texts))})")


def build_fr_core_30_bank() -> list[dict]:
    L: list[dict] = []
    n = 0

    def add(t_fr: str, t_ru: str, ok: str, wrong: tuple[str, str], cefr: str = "A1"):
        nonlocal n
        n += 1
        L.append(_fr(f"{t_fr} — n°{n}", f"{t_ru} (вопрос {n})", ok, wrong, cefr))

    add('Comment dit-on «книга» en français ?', "Как по-французски «книга»?", "un livre", ("une livre", "un lime"))
    add('Comment dit-on «вода» en français ?', "Как по-французски «вода»?", "de l'eau", ("un eau", "le eau"))
    add('Comment dit-on «собака» en français ?', "Как по-французски «собака»?", "un chien", ("une chien", "un chat"))
    add('Comment dit-on «машина» en français ?', "Как по-французски «машина»?", "une voiture", ("un voiture", "une victoire"))
    add('Comment dit-on «дом» en français ?', "Как по-французски «дом»?", "une maison", ("un maison", "une musique"))
    add('Comment dit-on «стол» en français ?', "Как по-французски «стол»?", "une table", ("un table", "un tabac"))
    add('Quel article convient : «___ soleil brille» ?', "Какой артикль: солнце светит?", "Le", ("La", "Les"))
    add('Quel article : «J\'aime ___ musique» ?', "Какой артикль: мне нравится музыка?", "la", ("le", "les"))
    add('Complétez : «Il y ___ trois chats»', "Вставьте il y a", "a", ("est", "ont"))
    add('Complétez : «Nous ___ français»', "Мы говорим по-французски", "parlons", ("parle", "parler"))
    add('Complétez : «Tu ___ étudiant ?»', "Ты студент?", "es", ("est", "sommes"))
    add('Complétez : «Elle ___ en France»', "Она живёт во Франции", "habite", ("habites", "habitons"))
    add('Complétez : «Je ne ___ pas faim»', "Я не голоден", "n'ai", ("n'es", "n'a"))
    add('Complétez : «___-vous parler lentement ?»', "Вы можете говорить медленно?", "Pouvez", ("Peux", "Pouvons"))
    add('Complétez : «Où ___ la gare ?»', "Где вокзал?", "est", ("sont", "es"))
    add('Complétez : «C\'est ___ ami»', "Это мой друг (м.)", "mon", ("ma", "mes"))
    add('Complétez : «Voici ___ parents»', "Вот мои родители", "mes", ("mon", "ma"))
    add('Après 18 h on dit plutôt : «Bonjour» ou ___ ?', "После 18 ч что говорят?", "Bonsoir", ("Bonne nuit", "Bon matin"))
    add('Écrivez en lettres le nombre «4»', "Число 4 словом по-французски", "quatre", ("catre", "quatorze"))
    add('Le jour qui suit mercredi, c\'est ___', "День после среды", "jeudi", ("mardi", "vendredi"))
    add('«Je m\'appelle…» veut dire en russe :', "Что значит Je m'appelle?", "Меня зовут…", ("Я из…", "Я живу в…"))
    add('Complétez : «Nous aimons ___ à la plage» (aller)', "Мы любим ходить на пляж", "aller", ("allons", "allé"), "A2")
    add('Complétez : «Il fait ___ aujourd\'hui» (chaud)', "Сегодня жарко", "chaud", ("froid", "la chaleur"))
    add('Choisir : «Elle ___ très gentille»', "Она очень добрая", "est", ("a", "ont"))
    add('Choisir : «Vous voulez ___ café ?»', "Вы хотите кофе?", "du", ("de la", "le"))
    add('Traduisez : «Сколько тебе лет ?» (tu)', "Сколько тебе лет?", "Quel âge as-tu ?", ("Combien tu as ans ?", "Tu as combien ans ?"))
    add('Complétez : «Après le déjeuner, je ___ un café»', "После обеда я пью кофе", "prends", ("prend", "prenons"))
    add('Complétez : «Hier, il ___ beau»', "Вчера была хорошая погода", "faisait", ("est", "a fait"), "A2")
    add('Complétez : «Si tu as le temps, tu ___ téléphoner»', "Если есть время, ты можешь позвонить", "peux", ("peut", "pouvoir"), "A2")
    add('Complétez : «Ce sont ___ bonnes nouvelles»', "Это хорошие новости (de + adj.)", "de", ("des", "du"), "A2")

    if len(L) != TARGET:
        raise ValueError(f"fr_core_30: expected {TARGET}, got {len(L)}")
    _uniq_text_fr(L)
    return L
