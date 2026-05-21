"""
Handler دستور /start و راهنما
"""
from bale import Message
from .base_handler import BaseHandler
from ..ui.messages import poet_search_prompt, search_prompt, welcome_message


class StartHandler(BaseHandler):
    """مدیریت دستور /start و منوی اصلی"""
    
    async def handle(self, message: Message) -> None:
        """نمایش منوی اصلی"""
        self.log_user_action(message, "START")
        await self.send_message(
            message,
            welcome_message(),
            components=self.main_menu_markup()
        )

    async def search_help(self, message: Message) -> None:
        """راهنمای کوتاه جستجو برای دکمه منو."""
        self.log_user_action(message, "SEARCH_HELP")
        await self.send_message(message, search_prompt(), components=self.main_menu_markup())

    async def poet_search_help(self, message: Message) -> None:
        """راهنمای کوتاه جستجوی شاعر."""
        self.log_user_action(message, "POET_SEARCH_HELP")
        await self.send_message(message, poet_search_prompt(), components=self.main_menu_markup())
