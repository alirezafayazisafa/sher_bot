"""
Handler دستور /stats
SRP: فقط مسئول نمایش آمار
"""
from bale import Message
from .base_handler import BaseHandler
from ..services.poem_service import PoemService
from ..utils.persian_text import rtl


class StatsHandler(BaseHandler):
    """مدیریت دستور /stats"""
    
    def __init__(self, poem_service: PoemService):
        super().__init__()
        self._service = poem_service
    
    async def handle(self, message: Message) -> None:
        """نمایش آمار کلی"""
        self.log_user_action(message, "STATS")
        
        stats = self._service.get_statistics()
        
        response = "📊 آمار دیتابیس شِرِنو:\n\n"
        response += f"📖 تعداد کل اشعار: {stats['total_poems']:,}\n"
        response += f"✍️ تعداد شاعران: {stats['total_poets']}\n"
        response += f"🔮 فال‌های حافظ: {stats['total_faals']:,}\n"
        response += f"💾 کش: {stats['cache_stats']['size']} آیتم\n"
        response += f"⏱ TTL کش: {stats['cache_stats']['ttl_seconds']} ثانیه\n"
        
        await self.send_message(message, rtl(response), components=self.main_menu_markup())
