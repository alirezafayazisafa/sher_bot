"""Centralized keyboard builders for the bot."""

from __future__ import annotations

from collections.abc import Iterable
from math import ceil

from bale import InlineKeyboardButton, InlineKeyboardMarkup, MenuKeyboardButton, MenuKeyboardMarkup

from ..database.models import Poem
from ..utils.persian_text import truncate_label
from .callbacks import remember_query, remember_value

SEARCH_PAGE_SIZE = 10
POETS_PAGE_SIZE = 30
BOOKS_PAGE_SIZE = 10


def main_menu_markup() -> MenuKeyboardMarkup:
    """Main menu with more visible, task-oriented actions."""
    return (
        MenuKeyboardMarkup()
        .add(MenuKeyboardButton("🎲 شعر تصادفی"), row=1)
        .add(MenuKeyboardButton("🔮 فال حافظ"), row=1)
        .add(MenuKeyboardButton("🔍 جستجوی شعر"), row=2)
        .add(MenuKeyboardButton("👤 جستجوی شاعر"), row=2)
        .add(MenuKeyboardButton("✍️ فهرست شاعران"), row=2)
        .add(MenuKeyboardButton("❤️ علاقه‌مندی‌ها"), row=3)
        .add(MenuKeyboardButton("📊 آمار ربات"), row=3)
        .add(MenuKeyboardButton("ℹ️ راهنما"), row=4)
    )


def poem_actions_markup(poem_id: int | None, back_callback: str | None = None) -> InlineKeyboardMarkup | None:
    if poem_id is None:
        return None

    markup = InlineKeyboardMarkup().add(
        InlineKeyboardButton("❤️ افزودن به علاقه‌مندی‌ها", callback_data=f"fav:{poem_id}"),
        row=1,
    )
    if back_callback:
        markup.add(InlineKeyboardButton("↩️ برگشت به لیست", callback_data=back_callback), row=2)
    return markup


def faal_actions_markup() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup().add(
        InlineKeyboardButton("🔮 فال دیگر", callback_data="faal:random"),
        row=1,
    )


def join_channel_markup(channel_url: str, channel_label: str = "عضویت در کانال") -> InlineKeyboardMarkup:
    return (
        InlineKeyboardMarkup()
        .add(InlineKeyboardButton(channel_label, url=channel_url), row=1)
        .add(InlineKeyboardButton("✅ بررسی عضویت", callback_data="check_membership"), row=2)
    )


def search_results_markup(poems: list[Poem], query: str, page: int, page_size: int = SEARCH_PAGE_SIZE) -> InlineKeyboardMarkup:
    markup = InlineKeyboardMarkup()
    total_pages = max(1, ceil(len(poems) / page_size))
    page = max(1, min(page, total_pages))
    start = (page - 1) * page_size

    for offset, poem in enumerate(poems[start : start + page_size], 1):
        row = offset
        number = start + offset
        markup.add(
            InlineKeyboardButton(
                f"📖 {number}. {truncate_label(poem.title)}",
                callback_data=f"poem:{poem.id}:s:{remember_query(query)}:{page}",
            ),
            row=row,
        )

    nav_row = page_size + 1
    if page > 1:
        markup.add(InlineKeyboardButton("⬅️ قبلی", callback_data=f"search:{remember_query(query)}:{page - 1}"), row=nav_row)
    if page < total_pages:
        markup.add(InlineKeyboardButton("بعدی ➡️", callback_data=f"search:{remember_query(query)}:{page + 1}"), row=nav_row)
    return markup


def poem_list_markup(
    poems: list[Poem],
    page: int,
    base_callback: str,
    page_size: int = SEARCH_PAGE_SIZE,
) -> InlineKeyboardMarkup:
    markup = InlineKeyboardMarkup()
    total_pages = max(1, ceil(len(poems) / page_size))
    page = max(1, min(page, total_pages))
    start = (page - 1) * page_size

    for offset, poem in enumerate(poems[start : start + page_size], 1):
        row = offset
        number = start + offset
        markup.add(
            InlineKeyboardButton(
                f"📖 {number}. {truncate_label(poem.title)}",
                callback_data=f"poem:{poem.id}:s:{base_callback}:{page}",
            ),
            row=row,
        )

    nav_row = page_size + 1
    if page > 1:
        markup.add(InlineKeyboardButton("⬅️ قبلی", callback_data=f"{base_callback}:{page - 1}"), row=nav_row)
    if page < total_pages:
        markup.add(InlineKeyboardButton("بعدی ➡️", callback_data=f"{base_callback}:{page + 1}"), row=nav_row)
    return markup


def poet_books_markup(poet: str, books: list[str], page: int, total_pages: int) -> InlineKeyboardMarkup:
    markup = InlineKeyboardMarkup()
    poet_token = remember_value(poet)
    start = (page - 1) * BOOKS_PAGE_SIZE

    for offset, book in enumerate(books[start : start + BOOKS_PAGE_SIZE], 1):
        markup.add(
            InlineKeyboardButton(
                f"📚 {truncate_label(book, 28)}",
                callback_data=f"book:{poet_token}:{remember_value(book)}:1",
            ),
            row=offset,
        )

    nav_row = BOOKS_PAGE_SIZE + 1
    if page > 1:
        markup.add(InlineKeyboardButton("⬅️ کتاب‌های قبلی", callback_data=f"poet:{poet_token}:{page - 1}"), row=nav_row)
    if page < total_pages:
        markup.add(InlineKeyboardButton("کتاب‌های بعدی ➡️", callback_data=f"poet:{poet_token}:{page + 1}"), row=nav_row)
    return markup


def poets_markup(poets: Iterable[str], page: int, total_pages: int) -> InlineKeyboardMarkup:
    markup = InlineKeyboardMarkup()
    for index, poet in enumerate(poets, 1):
        markup.add(
            InlineKeyboardButton(f"✍️ {truncate_label(poet, 28)}", callback_data=f"poet:{remember_value(poet)}:1"),
            row=index,
        )

    nav_row = POETS_PAGE_SIZE + 1
    if page > 1:
        markup.add(InlineKeyboardButton("⬅️ شاعران قبلی", callback_data=f"poets:{page - 1}"), row=nav_row)
    if page < total_pages:
        markup.add(InlineKeyboardButton("شاعران بعدی ➡️", callback_data=f"poets:{page + 1}"), row=nav_row)
    return markup


def poet_search_markup(poets: Iterable[str], query: str, page: int, total_pages: int) -> InlineKeyboardMarkup:
    markup = InlineKeyboardMarkup()
    for index, poet in enumerate(poets, 1):
        markup.add(
            InlineKeyboardButton(f"✍️ {truncate_label(poet, 28)}", callback_data=f"poet:{remember_value(poet)}:1"),
            row=index,
        )

    nav_row = POETS_PAGE_SIZE + 1
    query_token = remember_query(query)
    if page > 1:
        markup.add(InlineKeyboardButton("⬅️ قبلی", callback_data=f"poetsearch:{query_token}:{page - 1}"), row=nav_row)
    if page < total_pages:
        markup.add(InlineKeyboardButton("بعدی ➡️", callback_data=f"poetsearch:{query_token}:{page + 1}"), row=nav_row)
    return markup
