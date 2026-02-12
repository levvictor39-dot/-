from __future__ import annotations

from dataclasses import dataclass
import hashlib
import math
import random
from typing import List

MIN_DURATION = 20
MAX_DURATION = 120
WORDS_PER_MINUTE = 140


class DurationError(ValueError):
    """Raised when duration is out of supported bounds."""


@dataclass
class StoryRequest:
    description: str
    duration_minutes: int


@dataclass
class StoryResult:
    title: str
    target_words: int
    actual_words: int
    script: str


def _normalize_description(description: str) -> str:
    text = " ".join(description.strip().split())
    if not text:
        raise ValueError("Описание истории не должно быть пустым.")
    return text


def _validate_duration(duration_minutes: int) -> None:
    if duration_minutes < MIN_DURATION or duration_minutes > MAX_DURATION:
        raise DurationError(
            f"Длительность должна быть от {MIN_DURATION} до {MAX_DURATION} минут."
        )


def _seeded_random(description: str, duration_minutes: int) -> random.Random:
    raw = f"{description}|{duration_minutes}".encode("utf-8")
    seed = int(hashlib.sha256(raw).hexdigest(), 16) % (2**32)
    return random.Random(seed)


def _make_title(description: str, rng: random.Random) -> str:
    openings = [
        "Тайна, которая изменила всё",
        "Ночь, после которой нельзя было молчать",
        "История, которую пытались скрыть",
        "Цена одного решения",
        "Когда правда стала опасной",
    ]
    focus = description.split(".")[0]
    focus = focus[:90].rstrip()
    return f"{rng.choice(openings)}: {focus}"


def _build_beats(description: str, rng: random.Random) -> List[str]:
    stakes = [
        "если герой провалится, он потеряет самое ценное",
        "на кону стоит судьба семьи и репутация героя",
        "ошибка может стоить свободы и будущего",
        "прошлое возвращается и требует расплаты",
    ]
    twists = [
        "доверенный союзник оказывается частью проблемы",
        "найденная улика переворачивает понимание событий",
        "враг предлагает сделку, от которой трудно отказаться",
        "герой узнаёт правду, которую скрывали много лет",
    ]
    beats = [
        f"Завязка: на фоне {description.lower()} герой пытается жить как раньше, но первые сигналы опасности уже заметны.",
        f"Призыв к действию: появляется событие, которое невозможно игнорировать; {rng.choice(stakes)}.",
        "Первые шаги: герой начинает расследование/поиск решения, собирает факты и сталкивается с сопротивлением.",
        f"Переломный момент: {rng.choice(twists)}.",
        "Кризис: напряжение достигает пика, герой теряет опору и почти отказывается от цели.",
        "Кульминация: герой делает трудный нравственный выбор и действует, несмотря на страх.",
        "Развязка: последствия выбора меняют жизнь героя, но оставляют эмоциональный след и пространство для размышления.",
    ]
    return beats


def _expand_beat(beat: str, index: int, total_sections: int, rng: random.Random) -> str:
    emotions = ["тревога", "вина", "гнев", "надежда", "сомнение", "решимость"]
    sensory = [
        "гул пустой улицы",
        "дрожь в голосе",
        "резкий свет лампы",
        "тишина, которая давит сильнее крика",
        "запах дождя и металла",
    ]
    lines = [
        f"Сцена {index + 1}/{total_sections}. {beat}",
        f"Эмоциональный фокус: {rng.choice(emotions)} сменяется чувством {rng.choice(emotions)}.",
        f"Деталь кадра: {rng.choice(sensory)} подчеркивает драму происходящего.",
        "Диалоговый импульс: герой задаёт прямой вопрос, но получает уклончивый ответ, что усиливает напряжение.",
        "Переход: финальная реплика сцены оставляет крючок, который ведет зрителя дальше.",
    ]
    return "\n".join(lines)


def generate_story(request: StoryRequest) -> StoryResult:
    description = _normalize_description(request.description)
    _validate_duration(request.duration_minutes)

    target_words = request.duration_minutes * WORDS_PER_MINUTE
    rng = _seeded_random(description, request.duration_minutes)
    title = _make_title(description, rng)

    beats = _build_beats(description, rng)

    sections = max(10, math.ceil(request.duration_minutes / 3))
    script_parts: List[str] = [
        f"Название: {title}",
        f"Целевая длительность: {request.duration_minutes} минут",
        f"Оценка объема: ~{target_words} слов",
        "",
        "ИНТРО (зацепка на первые 20–30 секунд):",
        f"Начни с шокирующего тезиса, связанного с темой: {description}.",
        "Сразу сформулируй вопрос, ответ на который зритель получит только в финале.",
        "",
    ]

    for i in range(sections):
        beat = beats[i % len(beats)]
        script_parts.append(_expand_beat(beat, i, sections, rng))
        script_parts.append("")

    script_parts.extend(
        [
            "ФИНАЛ И ПРИЗЫВ К ОБСУЖДЕНИЮ:",
            "Подведи моральную дилемму истории и задай зрителю вопрос для комментариев.",
            "Добавь короткий teaser следующей истории в 1–2 предложениях.",
        ]
    )

    script = "\n".join(script_parts)

    actual_words = len(script.split())
    if actual_words < target_words:
        filler_block = (
            "\n\nДОПОЛНИТЕЛЬНОЕ РАСКРЫТИЕ: "
            "Углуби внутренний конфликт героя через воспоминания, "
            "контраст между прошлым и настоящим и постепенное повышение ставки."
        )
        while actual_words < target_words:
            script += filler_block
            actual_words = len(script.split())

    return StoryResult(
        title=title,
        target_words=target_words,
        actual_words=actual_words,
        script=script,
    )
