"""
Handler پایه
OCP: قابل گسترش بدون تغییر
"""
from abc import ABC, abstractmethod
from typing import Optional
from bale import Message
from ..database.models import Poem
from ..ui.keyboards import main_menu_markup, poem_actions_markup
from ..utils.logger import Logger
from ..utils.persian_text import chunk_text


class BaseHandler(ABC):
    """کلاس پایه برای تمام handlers"""
    
    def __init__(self):
        self.logger = Logger()
    
    @abstractmethod
    async def handle(self, message: Message) -> None:
        """متد اصلی handler"""
        pass
    
    async def send_message(self, message: Message, text: str, components=None) -> None:
        """ارسال پیام با error handling"""
        try:
            await message.reply(text, components=components)
        except Exception as e:
            self.logger.error(f"خطا در ارسال پیام: {e}", exc_info=True)

    async def send_long_message(self, message: Message, text: str, components=None) -> None:
        """ارسال متن بلند در چند پیام، بدون حذف ادامه شعر."""
        parts = chunk_text(text)
        for index, part in enumerate(parts):
            await self.send_message(
                message,
                part,
                components=components if index == len(parts) - 1 else None,
            )

    async def send_poem(
        self,
        message: Message,
        poem: Poem,
        back_callback: Optional[str] = None,
    ) -> None:
        """ارسال شعر کامل همراه با دکمه‌های عملیاتی."""
        await self.send_long_message(
            message,
            poem.format_display(),
            components=poem_actions_markup(poem.id, back_callback=back_callback),
        )
    
    async def send_error(self, message: Message, error_text: str) -> None:
        """ارسال پیام خطا"""
        await self.send_message(message, f"⚠️ {error_text}")
    
    def log_user_action(self, message: Message, action: str) -> None:
        """لاگ عملیات کاربر"""
        user = message.author
        self.logger.info(f"👤 {user.first_name} ({user.user_id}) - {action}")

    def poem_actions_markup(self, poem_id: Optional[int], back_callback: Optional[str] = None):
        return poem_actions_markup(poem_id, back_callback=back_callback)

    def main_menu_markup(self):
        return main_menu_markup()
