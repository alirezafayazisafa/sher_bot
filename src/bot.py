"""Bale runner for the Shereno bot."""

from bale import Bot, CallbackQuery, Message

from .config import Config
from .core_bot import SheranoCore


class SheranoBot(SheranoCore):
    """Bale-specific bot adapter."""

    def __init__(self, config: type[Config]):
        self.bot = Bot(token=config.BALE_TOKEN)
        super().__init__(config=config, platform=self.bot)
        self._register_message_handler()
        self._register_callback_handler()

    def _register_message_handler(self) -> None:
        """Register message handler with compatibility across Bale bot versions."""
        if hasattr(self.bot, "on_message"):
            self.bot.on_message(filters=None)(self._route_message)
            return

        if hasattr(self.bot, "event"):

            async def on_message(message: Message) -> None:
                await self._route_message(message)

            self.bot.event(on_message)
            return

        raise AttributeError("Bale Bot message handler API not found")

    def _register_callback_handler(self) -> None:
        """Register callback handler when the installed Bale bot version supports it."""
        if hasattr(self.bot, "on_callback"):
            self.bot.on_callback(filters=None)(self._route_callback)
            return

        if hasattr(self.bot, "event"):

            async def on_callback(callback_query: CallbackQuery) -> None:
                await self._route_callback(callback_query)

            self.bot.event(on_callback)

    async def _route_message(self, message: Message) -> None:
        await self.route_message(message)

    async def _route_callback(self, callback_query: CallbackQuery) -> None:
        await self.route_callback(callback_query)

    def run(self) -> None:
        self.logger.info("🚀 ربات بله در حال اجرا...")
        self.bot.run()
