from bale import Bot, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from .config import Config
from .database.faal_repository import FaalRepository
from .database.poem_repository import PoemRepository
from .services.poem_service import PoemService
from .services.cache_service import CacheService
from .handlers import (
    StartHandler,
    RandomHandler,
    SearchHandler,
    PoetsHandler,
    PoetHandler,
    StatsHandler,
    FavoriteHandler,
    FaalHandler
)
from .utils.logger import Logger


class SheranoBot:
    """کلاس اصلی بات"""
    SEARCH_MODE_POEM = "poem"
    SEARCH_MODE_POET = "poet"
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = Logger()
        self.bot = Bot(token=config.BALE_TOKEN)  # ✅ اصلاح شد: bot_token → BALE_TOKEN
        self._known_user_ids: set[int] = set()
        self._user_search_modes: dict[int, str] = {}
        
        self._setup_dependencies()
        self._setup_handlers()
        
        self.logger.info("✅ بات آماده است")
    
    def _setup_dependencies(self) -> None:
        self.repository = PoemRepository(self.config.CSV_PATHS)
        self.faal_repository = FaalRepository(self.config.FAAL_SQL_PATH)
        self.cache = CacheService(ttl_seconds=self.config.CACHE_TTL)
        self.poem_service = PoemService(
            repository=self.repository,
            cache=self.cache,
            faal_repository=self.faal_repository,
            max_search_results=self.config.MAX_SEARCH_RESULTS,
            max_poem_length=self.config.MAX_POEM_LENGTH
        )
    
    def _setup_handlers(self) -> None:
        self.start_handler = StartHandler()
        self.random_handler = RandomHandler(self.poem_service)
        self.search_handler = SearchHandler(self.poem_service)
        self.poets_handler = PoetsHandler(self.poem_service)
        self.poet_handler = PoetHandler(self.poem_service)
        self.stats_handler = StatsHandler(self.poem_service)
        self.favorite_handler = FavoriteHandler(self.poem_service)
        self.faal_handler = FaalHandler(self.poem_service)
        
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
        text = message.text or ""
        
        try:
            self._remember_user(message)
            if not await self._ensure_channel_membership(message):
                return

            if text.startswith('/broadcast'):
                await self._handle_admin_broadcast(message, text)
                return

            if text == "🎲 شعر تصادفی":
                await self.random_handler.handle(message)
            elif text in {"🔮 فال حافظ", "فال حافظ", "فال"}:
                await self.faal_handler.handle(message)
            elif text in {"✍️ فهرست شاعران", "✍️ لیست شاعران"}:
                await self.poets_handler.handle(message)
            elif text == "🔍 جستجوی شاعر/شعر":
                self._set_user_search_mode(message, self.SEARCH_MODE_POEM)
                await self.start_handler.search_help(message)
            elif text == "🔍 جستجوی شعر":
                self._set_user_search_mode(message, self.SEARCH_MODE_POEM)
                await self.start_handler.search_help(message)
            elif text == "👤 جستجوی شاعر":
                self._set_user_search_mode(message, self.SEARCH_MODE_POET)
                await self.start_handler.poet_search_help(message)
            elif text == "❤️ علاقه‌مندی‌ها":
                await self.favorite_handler.handle(message)
            elif text in {"📊 آمار ربات", "📊 آمار"}:
                await self._handle_admin_stats(message)
            elif text == "ℹ️ راهنما":
                await self.start_handler.handle(message)
            elif text.startswith('/start') or text.startswith('/help'):
                await self.start_handler.handle(message)
            elif text.startswith('/random'):
                await self.random_handler.handle(message)
            elif text.startswith(('/faal', '/fal')):
                await self.faal_handler.handle(message)
            elif text.startswith('/search'):
                query = text.replace('/search', '').strip()
                await self.search_handler.handle(message, query)
            elif text.startswith('/poets'):
                await self.poets_handler.handle(message)
            elif text.startswith('/poet'):
                query = text.replace('/poet', '').strip()
                await self.search_handler.handle_poet_search(message, query)
            elif text.startswith('/stats'):
                await self._handle_admin_stats(message)
            elif text.startswith('/favorite'):
                poet = text.replace('/favorite', '').strip()
                await self.favorite_handler.handle(message, poet)
            else:
                if self._pop_user_search_mode(message) == self.SEARCH_MODE_POET:
                    await self.search_handler.handle_poet_search(message, text)
                else:
                    await self.search_handler.handle(message, text)
        
        except Exception as e:
            self.logger.error(f"خطا در پردازش پیام: {e}", exc_info=True)
            await message.reply("⚠️ خطایی رخ داد. لطفاً دوباره تلاش کنید.")

    async def _route_callback(self, callback_query: CallbackQuery) -> None:
        data = callback_query.data or ""
        message = callback_query.message

        try:
            if not message:
                return
            self._remember_user(message, callback_query)

            if data == "check_membership":
                if await self._ensure_channel_membership(message, callback_query=callback_query):
                    await self.start_handler.handle(message)
                return

            if not await self._ensure_channel_membership(message, callback_query=callback_query):
                return

            if data.startswith("poem:"):
                await self._handle_poem_callback(message, data)
            elif data.startswith("search:"):
                await self._handle_search_callback(message, data)
            elif data.startswith("poetsearch:"):
                await self._handle_poet_search_callback(message, data)
            elif data.startswith("poets:"):
                await self._handle_poets_callback(message, data)
            elif data.startswith("poet:"):
                await self._handle_poet_callback(message, data)
            elif data.startswith("book:"):
                await self._handle_book_callback(message, data)
            elif data.startswith("fav:"):
                await self.favorite_handler.add_poem_from_callback(callback_query)
            elif data.startswith("faal:"):
                await self.faal_handler.handle(message)
            else:
                await message.reply("⚠️ دکمه نامعتبر است.")

        except Exception as e:
            self.logger.error(f"خطا در پردازش دکمه: {e}", exc_info=True)
            if message:
                await message.reply("⚠️ خطایی رخ داد. لطفاً دوباره تلاش کنید.")

    async def _ensure_channel_membership(
        self,
        message: Message,
        callback_query: CallbackQuery | None = None,
    ) -> bool:
        """Block bot usage until the user joins the configured channel."""
        channel = self.config.REQUIRED_CHANNEL_USERNAME
        if not channel:
            return True

        user = self._get_event_user(message, callback_query)
        user_id = getattr(user, "user_id", None) or getattr(user, "id", None)
        if not user_id:
            await message.reply("⚠️ امکان تشخیص کاربر وجود ندارد. لطفاً دوباره تلاش کنید.")
            return False

        try:
            member = await self.bot.get_chat_member(channel, user_id)
        except Exception as e:
            self.logger.error(f"خطا در بررسی عضویت کانال {channel}: {e}", exc_info=True)
            await message.reply(
                "⚠️ فعلاً امکان بررسی عضویت کانال وجود ندارد. "
                "لطفاً مطمئن شوید ربات در کانال ادمین است و دوباره تلاش کنید."
            )
            return False

        if self._is_joined_channel(member):
            return True

        await message.reply(
            "برای استفاده از ربات، ابتدا عضو کانال برکه‌نگار شوید و بعد دکمه بررسی عضویت را بزنید.",
            components=self._join_channel_markup(),
        )
        return False

    @staticmethod
    def _get_event_user(message: Message, callback_query: CallbackQuery | None = None):
        if callback_query:
            user = getattr(callback_query, "from_user", None) or getattr(callback_query, "author", None)
            if user:
                return user
        return getattr(message, "author", None)

    @staticmethod
    def _is_joined_channel(member) -> bool:
        if not member:
            return False
        status = getattr(member, "status", "")
        return bool(
            getattr(member, "is_member", False)
            or status in {"member", "administrator", "creator"}
            or getattr(member, "is_admin", False)
            or getattr(member, "is_owner", False)
        )

    def _join_channel_markup(self) -> InlineKeyboardMarkup:
        return (
            InlineKeyboardMarkup()
            .add(InlineKeyboardButton("عضویت در کانال", url=self.config.REQUIRED_CHANNEL_URL), row=1)
            .add(InlineKeyboardButton("✅ بررسی عضویت", callback_data="check_membership"), row=2)
        )
    

    async def _handle_poem_callback(self, message: Message, data: str) -> None:
        parts = data.split(":")
        poem_id = int(parts[1])
        back_callback = None
        if len(parts) >= 5 and parts[2] == "s":
            back_callback = ":".join(parts[3:])

        poem = self.poem_service.get_poem_by_id(poem_id)
        if not poem:
            await message.reply("⚠️ این شعر پیدا نشد.")
            return

        await self.random_handler.send_poem(message, poem, back_callback=back_callback)

    async def _handle_search_callback(self, message: Message, data: str) -> None:
        _, packed_query, page_text = data.split(":", 2)
        await self.search_handler.handle_callback(message, packed_query, int(page_text))

    async def _handle_poet_search_callback(self, message: Message, data: str) -> None:
        _, packed_query, page_text = data.split(":", 2)
        await self.search_handler.handle_poet_search_callback(message, packed_query, int(page_text))

    async def _handle_poet_callback(self, message: Message, data: str) -> None:
        _, poet_token, page_text = data.split(":", 2)
        await self.poet_handler.handle(message, poet_token, int(page_text))

    async def _handle_book_callback(self, message: Message, data: str) -> None:
        _, poet_token, book_token, page_text = data.split(":", 3)
        await self.poet_handler.handle_book(message, poet_token, book_token, int(page_text))

    async def _handle_admin_broadcast(self, message: Message, text: str) -> None:
        if not self._admin_user_ids():
            await message.reply("⚠️ ADMIN_USER_IDS تنظیم نشده است.")
            return
        if not self._is_admin(message):
            await message.reply("⚠️ این دستور فقط برای ادمین‌ها فعال است.")
            return

        payload = text.replace("/broadcast", "", 1).strip()
        if not payload:
            await message.reply("⚠️ متن پیام را بعد از /broadcast بنویسید.")
            return

        user_ids = self._poem_service_user_ids()
        if not user_ids:
            await message.reply("⚠️ کاربر فعالی برای ارسال پیام پیدا نشد.")
            return

        sent = 0
        failed = 0
        for user_id in user_ids:
            try:
                await self.bot.send_message(user_id, payload)
                sent += 1
            except Exception as e:
                failed += 1
                self.logger.error(f"خطا در ارسال پیام به {user_id}: {e}")

        await message.reply(f"✅ پیام برای {sent} کاربر ارسال شد. ❌ خطا: {failed}")

    async def _handle_admin_stats(self, message: Message) -> None:
        if not self._admin_user_ids():
            await message.reply("⚠️ ADMIN_USER_IDS تنظیم نشده است.")
            return
        if not self._is_admin(message):
            await message.reply("⚠️ این بخش فقط برای ادمین‌ها فعال است.")
            return

        await self.stats_handler.handle(message)

    def _is_admin(self, message: Message) -> bool:
        admin_ids = self._admin_user_ids()
        if not admin_ids:
            self.logger.error("ADMIN_USER_IDS تنظیم نشده است.")
            return False

        user = getattr(message, "author", None)
        author_id = getattr(user, "user_id", None) or getattr(user, "id", None)
        if author_id is None:
            return False

        try:
            return int(author_id) in admin_ids
        except (TypeError, ValueError):
            return False

    def _admin_user_ids(self) -> set[int]:
        admin_ids: set[int] = set()
        for user_id in self.config.ADMIN_USER_IDS or []:
            try:
                admin_ids.add(int(str(user_id).strip()))
            except (TypeError, ValueError):
                self.logger.error(f"شناسه ادمین نامعتبر است: {user_id}")
        return admin_ids

    def _poem_service_user_ids(self) -> list[int]:
        favorite_handler = self.favorite_handler
        favorites = getattr(favorite_handler, "_favorites", {})
        return sorted(self._known_user_ids | set(favorites.keys()))

    def _remember_user(
        self,
        message: Message,
        callback_query: CallbackQuery | None = None,
    ) -> None:
        user = self._get_event_user(message, callback_query)
        user_id = getattr(user, "user_id", None) or getattr(user, "id", None)
        if user_id:
            self._known_user_ids.add(int(user_id))

    def _get_user_id(
        self,
        message: Message,
        callback_query: CallbackQuery | None = None,
    ) -> int | None:
        user = self._get_event_user(message, callback_query)
        user_id = getattr(user, "user_id", None) or getattr(user, "id", None)
        return int(user_id) if user_id else None

    def _set_user_search_mode(self, message: Message, mode: str) -> None:
        user_id = self._get_user_id(message)
        if user_id:
            self._user_search_modes[user_id] = mode

    def _pop_user_search_mode(self, message: Message) -> str | None:
        user_id = self._get_user_id(message)
        if not user_id:
            return None
        return self._user_search_modes.pop(user_id, None)

    async def _handle_poets_callback(self, message: Message, data: str) -> None:
        _, page_text = data.split(":", 1)
        await self.poets_handler.handle(message, page=int(page_text))

    def run(self) -> None:
        self.logger.info("🚀 بات در حال اجرا...")
        self.bot.run()
