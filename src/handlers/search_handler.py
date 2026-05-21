"""
Handler دستور /search
SRP: فقط مسئول جستجو و صفحه‌بندی نتایج
"""
from bale import Message
from .base_handler import BaseHandler
from ..services.poem_service import PoemService
from ..ui.keyboards import POETS_PAGE_SIZE, SEARCH_PAGE_SIZE, poet_search_markup, search_results_markup
from ..ui.messages import poet_search_prompt, poet_search_results_message, search_prompt, search_results_message
from ..utils.persian_text import normalize_persian
from ..ui.callbacks import get_query


class SearchHandler(BaseHandler):
    """مدیریت دستور /search"""
    
    def __init__(self, poem_service: PoemService):
        super().__init__()
        self._service = poem_service
    
    async def handle(self, message: Message, query: str, page: int = 1) -> None:
        """جستجوی اشعار فقط در متن و عنوان."""
        query = normalize_persian(query)
        self.log_user_action(message, f"SEARCH: {query} - Page {page}")
        
        if not query:
            await self.send_message(message, search_prompt(), components=self.main_menu_markup())
            return
        
        poems, error = self._service.search_poem_text(query)
        
        if error:
            await self.send_error(message, error)
            return
        
        if len(poems) == 1:
            await self.send_poem(message, poems[0])
        else:
            await self.send_results_page(message, poems, query, page)

    async def handle_callback(self, message: Message, query_token: str, page: int) -> None:
        """بازسازی صفحه نتایج از callback."""
        query = get_query(query_token)
        if not query:
            await self.send_error(message, "نتیجه قبلی منقضی شده است؛ لطفاً دوباره جستجو کنید.")
            return
        await self.handle(message, query, page=page)

    async def handle_poet_search(self, message: Message, query: str, page: int = 1) -> None:
        """جستجوی جداگانه در نام شاعران."""
        query = normalize_persian(query)
        self.log_user_action(message, f"POET_SEARCH: {query} - Page {page}")

        if not query:
            await self.send_message(message, poet_search_prompt(), components=self.main_menu_markup())
            return

        poets, error = self._service.search_poets(query)
        if error:
            await self.send_error(message, error)
            return

        total_pages = max(1, (len(poets) + POETS_PAGE_SIZE - 1) // POETS_PAGE_SIZE)
        page = max(1, min(page, total_pages))
        await self.send_message(
            message,
            poet_search_results_message(poets, query, page, POETS_PAGE_SIZE),
            components=poet_search_markup(poets, query, page, total_pages),
        )

    async def handle_poet_search_callback(self, message: Message, query_token: str, page: int) -> None:
        """بازسازی صفحه جستجوی شاعر از callback."""
        query = get_query(query_token)
        if not query:
            await self.send_error(message, "نتیجه قبلی منقضی شده است؛ لطفاً دوباره جستجو کنید.")
            return
        await self.handle_poet_search(message, query, page=page)
    
    async def send_results_page(self, message: Message, poems: list, query: str, page: int = 1) -> None:
        """نمایش صفحه‌ای نتایج با دکمه‌های قبلی/بعدی."""
        page = max(1, page)
        await self.send_message(
            message,
            search_results_message(poems, query, page, SEARCH_PAGE_SIZE),
            components=search_results_markup(poems, query, page, SEARCH_PAGE_SIZE),
        )
