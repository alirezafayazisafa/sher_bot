"""Utilities for safer Persian/RTL display and input normalization."""

from __future__ import annotations

import re
from typing import Iterable

RTL_MARK = "\u200f"
MAX_BALE_MESSAGE_LENGTH = 3900
POEM_LINE_TARGET_WORDS = 7
POEM_LINE_MAX_WORDS = 11
POEM_LINE_MIN_WORDS = 4
_STRONG_BREAK_CHARS = ".؟?!؛:»”\""
_WEAK_BREAK_CHARS = "،,"
_NO_LINE_START_WORDS = {"ام", "ای", "اند", "ها", "های", "تر", "ترین", "و"}
_NO_LINE_END_WORDS = {"از", "با", "به", "بی", "در", "که", "و", "می"}

_TRANSLATION_TABLE = str.maketrans(
    {
        "ي": "ی",
        "ك": "ک",
        "ۀ": "ه",
        "ة": "ه",
        "ؤ": "و",
        "إ": "ا",
        "أ": "ا",
        "ٱ": "ا",
        "ـ": "",
    }
)


def normalize_persian(text: str) -> str:
    """Normalize common Arabic variants so Persian search and labels behave consistently."""
    return re.sub(r"\s+", " ", (text or "").translate(_TRANSLATION_TABLE)).strip()


def format_poem_body(text: str) -> str:
    """Make one-line scraped poems readable by rendering them in short verse-like lines."""
    clean = _normalize_poem_spacing(text)
    if not clean:
        return ""

    stanzas = [stanza.strip() for stanza in re.split(r"\s*\*\s*", clean)]
    return "\n\n".join(_format_stanza(stanza) for stanza in stanzas if stanza)


def rtl(text: str) -> str:
    """Add right-to-left marks around non-empty lines to reduce Persian word reordering."""
    lines = []
    for line in (text or "").splitlines():
        if line.strip():
            lines.append(f"{RTL_MARK}{line}{RTL_MARK}")
        else:
            lines.append(line)
    return "\n".join(lines)


def truncate_label(text: str, max_length: int = 32) -> str:
    """Keep button labels short enough for mobile screens."""
    clean = normalize_persian(text) or "بدون عنوان"
    if len(clean) <= max_length:
        return clean
    return clean[: max_length - 1].rstrip() + "…"


def chunk_text(text: str, max_length: int = MAX_BALE_MESSAGE_LENGTH) -> list[str]:
    """Split long messages on line boundaries without adding 'continued' placeholders."""
    if len(text) <= max_length:
        return [text]

    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    for line in text.splitlines(keepends=True):
        if len(line) > max_length:
            if current:
                chunks.append("".join(current).rstrip())
                current = []
                current_len = 0
            chunks.extend(_hard_split(line, max_length))
            continue

        if current_len + len(line) > max_length and current:
            chunks.append("".join(current).rstrip())
            current = [line]
            current_len = len(line)
        else:
            current.append(line)
            current_len += len(line)

    if current:
        chunks.append("".join(current).rstrip())

    return [chunk for chunk in chunks if chunk]


def _normalize_poem_spacing(text: str) -> str:
    text = (text or "").translate(_TRANSLATION_TABLE)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t\u200c\u200f]+", " ", text)
    text = re.sub(r" *\n+ *", " * ", text)
    text = re.sub(r"\s+([،؛:؟?!.,»])", r"\1", text)
    text = re.sub(r"([«])\s+", r"\1", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _format_stanza(stanza: str) -> str:
    lines = _split_words_into_poem_lines(stanza.split())
    return "\n".join(lines)


def _split_words_into_poem_lines(words: list[str]) -> list[str]:
    lines: list[list[str]] = []
    current: list[str] = []

    for index, word in enumerate(words):
        current.append(word)
        current_len = len(current)
        last_char = word[-1] if word else ""
        next_word = words[index + 1] if index + 1 < len(words) else ""

        should_break = False
        can_break = _can_break_after(word, next_word)
        if current_len >= POEM_LINE_MAX_WORDS and can_break:
            should_break = True
        elif current_len >= POEM_LINE_TARGET_WORDS and last_char in _WEAK_BREAK_CHARS and can_break:
            should_break = True
        elif current_len >= POEM_LINE_MIN_WORDS and last_char in _STRONG_BREAK_CHARS and can_break:
            should_break = True
        elif current_len >= POEM_LINE_TARGET_WORDS and _looks_like_line_end(word) and can_break:
            should_break = True
        elif current_len > POEM_LINE_MAX_WORDS + 2:
            should_break = True

        if should_break:
            lines.append(current)
            current = []

    if current:
        if lines and len(current) < POEM_LINE_MIN_WORDS:
            lines[-1].extend(current)
        else:
            lines.append(current)

    return [" ".join(line).strip() for line in lines if line]


def _looks_like_line_end(word: str) -> bool:
    return word in {"است", "هست", "بود", "شد", "رفت", "آمد", "کن", "کنم", "کند", "کنند"}


def _can_break_after(word: str, next_word: str) -> bool:
    if not next_word:
        return True
    return word not in _NO_LINE_END_WORDS and next_word not in _NO_LINE_START_WORDS


def _hard_split(text: str, max_length: int) -> Iterable[str]:
    for index in range(0, len(text), max_length):
        yield text[index : index + max_length].rstrip()
