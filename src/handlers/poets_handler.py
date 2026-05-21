"""
Handler دستور /poets
SRP: فقط مسئول نمایش فهرست شاعران
"""
from math import ceil

from bale import Message
from .base_handler import BaseHandler
from ..services.poem_service import PoemService
from ..ui.keyboards import POETS_PAGE_SIZE, poets_markup
from ..ui.messages import poets_message


class PoetsHandler(BaseHandler):
    """مدیریت دستور /poets"""
    
    def __init__(self, poem_service: PoemService):
        super().__init__()
        self._service = poem_service
    
    async def handle(self, message: Message, page: int = 1) -> None:
        """نمایش فهرست شاعران با صفحه‌بندی و دکمه جستجوی مستقیم"""
        page = max(1, page)
        self.log_user_action(message, f"POETS - Page {page}")
        
        total_count = self._service.get_poets_count()
        total_pages = max(1, ceil(total_count / POETS_PAGE_SIZE))
        page = min(page, total_pages)
        poets = self._service.get_poets_list(page=page, page_size=POETS_PAGE_SIZE)
        
        if not poets:
            await self.send_error(message, "لیست شاعران خالی است.")
            return
        
        await self.send_message(
            message,
            poets_message(poets, page, total_count, POETS_PAGE_SIZE),
            components=poets_markup(poets, page, total_pages),
        )
