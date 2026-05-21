"""Handler مدیریت مسیر شاعر -> کتاب -> شعر"""
from bale import Message

from .base_handler import BaseHandler
from ..services.poem_service import PoemService
from ..ui.callbacks import get_value, remember_query, remember_value
from ..ui.keyboards import BOOKS_PAGE_SIZE, SEARCH_PAGE_SIZE, poem_list_markup, poet_books_markup
from ..ui.messages import poet_books_message, poet_poems_message


class PoetHandler(BaseHandler):
    """نمایش کتاب‌ها و شعرهای هر شاعر"""

    def __init__(self, poem_service: PoemService):
        super().__init__()
        self._service = poem_service

    async def handle(self, message: Message, poet_token: str, page: int = 1) -> None:
        poet_name = get_value(poet_token) or poet_token
        self.log_user_action(message, f"POET: {poet_name} - Page {page}")

        books = self._service.get_books_by_poet(poet_name)
        if books:
            total_pages = max(1, (len(books) + BOOKS_PAGE_SIZE - 1) // BOOKS_PAGE_SIZE)
            page = max(1, min(page, total_pages))
            await self.send_message(
                message,
                poet_books_message(poet_name, books, page),
                components=poet_books_markup(poet_name, books, page, total_pages),
            )
            return

        poems = self._service.get_poems_by_poet(poet_name)
        if not poems:
            await self.send_error(message, f"شاعری با نام '{poet_name}' پیدا نشد.")
            return

        total_pages = max(1, (len(poems) + SEARCH_PAGE_SIZE - 1) // SEARCH_PAGE_SIZE)
        page = max(1, min(page, total_pages))
        base_callback = f"poetlist:{remember_value(poet_name)}"
        await self.send_message(
            message,
            poet_poems_message(poems, poet_name, page),
            components=poem_list_markup(poems, page, base_callback, SEARCH_PAGE_SIZE),
        )

    async def handle_book(self, message: Message, poet_token: str, book_token: str, page: int = 1) -> None:
        poet_name = get_value(poet_token) or poet_token
        book_name = get_value(book_token) or book_token
        self.log_user_action(message, f"BOOK: {poet_name} / {book_name} - Page {page}")

        poems = self._service.get_poems_by_poet_book(poet_name, book_name)
        if not poems:
            await self.send_error(message, "شعری برای این کتاب پیدا نشد.")
            return

        total_pages = max(1, (len(poems) + SEARCH_PAGE_SIZE - 1) // SEARCH_PAGE_SIZE)
        page = max(1, min(page, total_pages))
        base_callback = f"book:{poet_token}:{book_token}"
        await self.send_message(
            message,
            poet_poems_message(poems, poet_name, page, SEARCH_PAGE_SIZE, book_name),
            components=poem_list_markup(poems, page, base_callback, SEARCH_PAGE_SIZE),
        )
