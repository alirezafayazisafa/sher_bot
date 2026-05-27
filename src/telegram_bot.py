"""Telegram runner for the Shereno bot."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    Update,
)
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from telegram.ext import MessageHandler as TelegramMessageHandler

from .config import Config
from .core_bot import SheranoCore


class TelegramUserAdapter:
    """Expose Telegram user fields with the names used by shared handlers."""

    def __init__(self, user: Any):
        self._user = user
        self.id = user.id
        self.user_id = user.id
        self.first_name = user.first_name or ""


class TelegramMessageAdapter:
    """Expose Telegram messages through the small message API used by handlers."""

    def __init__(self, message: Any, bot: Any):
        self._message = message
        self._bot = bot
        self.text = message.text or ""
        self.author = TelegramUserAdapter(message.from_user) if message.from_user else None

    async def reply(self, text: str, components: Any = None) -> None:
        await self._message.reply_text(
            text,
            reply_markup=to_telegram_markup(components),
        )


class TelegramCallbackQueryAdapter:
    """Expose Telegram callback queries with Bale-compatible attribute names."""

    def __init__(self, callback_query: Any, bot: Any):
        self._callback_query = callback_query
        self.data = callback_query.data
        self.message = (
            TelegramMessageAdapter(callback_query.message, bot)
            if callback_query.message
            else None
        )
        self.from_user = (
            TelegramUserAdapter(callback_query.from_user)
            if callback_query.from_user
            else None
        )
        self.author = self.from_user


class TelegramPlatform:
    """Telegram client operations used by the shared core."""

    def __init__(self, application: Application):
        self._application = application

    async def send_message(self, user_id: int, text: str) -> None:
        await self._application.bot.send_message(chat_id=user_id, text=text)

    async def get_chat_member(self, channel: str, user_id: int) -> Any:
        return await self._application.bot.get_chat_member(chat_id=channel, user_id=user_id)


class TelegramSheranoBot(SheranoCore):
    """Telegram-specific bot adapter."""

    def __init__(self, config: type[Config]):
        self.application = ApplicationBuilder().token(config.TELEGRAM_TOKEN).build()
        self._apply_telegram_channel_config(config)
        super().__init__(config=config, platform=TelegramPlatform(self.application))
        self._register_handlers()

    @staticmethod
    def _apply_telegram_channel_config(config: type[Config]) -> None:
        config.REQUIRED_CHANNEL_USERNAME = config.TELEGRAM_REQUIRED_CHANNEL_USERNAME
        config.REQUIRED_CHANNEL_URL = config.TELEGRAM_REQUIRED_CHANNEL_URL

    def _register_handlers(self) -> None:
        self.application.add_handler(CallbackQueryHandler(self._route_callback))
        self.application.add_handler(
            TelegramMessageHandler(filters.TEXT, self._route_message),
        )

    async def _route_message(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
    ) -> None:
        if not update.message:
            return
        await self.route_message(TelegramMessageAdapter(update.message, context.bot))

    async def _route_callback(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
    ) -> None:
        if not update.callback_query:
            return
        await update.callback_query.answer()
        await self.route_callback(
            TelegramCallbackQueryAdapter(update.callback_query, context.bot),
        )

    def run(self) -> None:
        self.logger.info("🚀 ربات تلگرام در حال اجرا...")
        self.application.run_polling(allowed_updates=["message", "callback_query"])


def to_telegram_markup(components: Any):
    """Convert Bale-style markup objects into Telegram reply markup."""
    if components is None:
        return None

    items = getattr(components, "keyboards", None)
    if not items:
        return None

    rows = _group_markup_rows(items)
    if _is_inline_rows(rows):
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        text=getattr(button, "text", ""),
                        callback_data=getattr(button, "callback_data", None),
                        url=getattr(button, "url", None),
                    )
                    for button in row
                ]
                for row in rows
            ],
        )

    return ReplyKeyboardMarkup(
        [
            [KeyboardButton(text=getattr(button, "text", "")) for button in row]
            for row in rows
        ],
        resize_keyboard=True,
    )


def _group_markup_rows(items: list[Any]) -> list[list[Any]]:
    grouped: dict[int, list[Any]] = defaultdict(list)
    for item in items:
        grouped[int(getattr(item, "row", 1))].append(getattr(item, "item", item))
    return [grouped[row] for row in sorted(grouped)]


def _is_inline_rows(rows: list[list[Any]]) -> bool:
    return any(
        getattr(button, "callback_data", None) is not None
        or getattr(button, "url", None) is not None
        for row in rows
        for button in row
    )
