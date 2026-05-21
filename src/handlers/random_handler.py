"""
Handler دستور /random
SRP: فقط مسئول ارسال شعر تصادفی
"""
from bale import Message
from .base_handler import BaseHandler
from ..services.poem_service import PoemService


class RandomHandler(BaseHandler):
    """مدیریت دستور /random"""
    
    def __init__(self, poem_service: PoemService):
        super().__init__()
        self._service = poem_service
    
    async def handle(self, message: Message) -> None:
        """ارسال شعر تصادفی کامل"""
        self.log_user_action(message, "RANDOM")
        
        poem = self._service.get_random_poem()
        
        if not poem:
            await self.send_error(message, "خطا در دریافت شعر. لطفاً دوباره تلاش کنید.")
            return
        
        await self.send_poem(message, poem)
