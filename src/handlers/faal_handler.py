"""Handler for Hafez fortune requests."""
from bale import Message

from .base_handler import BaseHandler
from ..services.poem_service import PoemService
from ..ui.keyboards import faal_actions_markup


class FaalHandler(BaseHandler):
    """ارسال فال حافظ همراه با تعبیر."""

    def __init__(self, poem_service: PoemService):
        super().__init__()
        self._service = poem_service

    async def handle(self, message: Message) -> None:
        self.log_user_action(message, "FAAL_HAFEZ")

        faal = self._service.get_random_faal()
        if not faal:
            await self.send_error(message, "خطا در دریافت فال حافظ. لطفاً دوباره تلاش کنید.")
            return

        await self.send_long_message(
            message,
            faal.format_display(),
            components=faal_actions_markup(),
        )
