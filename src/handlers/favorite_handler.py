"""
Handler دستور /favorite
قابلیت جدید: مدیریت علاقه‌مندی‌ها
"""
from bale import InlineKeyboardButton, InlineKeyboardMarkup, Message
from .base_handler import BaseHandler
from ..services.poem_service import PoemService
from ..utils.persian_text import rtl, truncate_label


class FavoriteHandler(BaseHandler):
    """مدیریت علاقه‌مندی‌ها"""
    
    def __init__(self, poem_service: PoemService):
        super().__init__()
        self._service = poem_service
        # TODO: اضافه کردن دیتابیس برای ذخیره favorites
        self._favorites = {}  # موقت: {user_id: [poem_ids]}
    
    async def handle(self, message: Message, poet_name: str = None) -> None:
        """مدیریت علاقه‌مندی‌ها"""
        user_id = message.author.user_id
        
        if not poet_name:
            await self._show_favorites(message, user_id)
        else:
            await self._add_favorite_by_text(message, user_id, poet_name)
    
    async def _show_favorites(self, message: Message, user_id: int) -> None:
        """نمایش لیست علاقه‌مندی‌ها با دکمه مشاهده هر شعر"""
        favorites = self._favorites.get(user_id, [])
        
        if not favorites:
            await self.send_message(
                message,
                rtl(
                    "❤️ لیست علاقه‌مندی‌های شما خالی است.\n\n"
                    "برای اضافه کردن، دکمه «❤️ افزودن به علاقه‌مندی‌ها» زیر هر شعر را بزنید."
                ),
                components=self.main_menu_markup(),
            )
            return
        
        poems = self._service.get_poems_by_ids(favorites)
        if not poems:
            await self.send_message(message, rtl("❤️ لیست علاقه‌مندی‌های شما فعلاً خالی است."))
            return

        lines = ["❤️ اشعار مورد علاقه شما:", ""]
        components = InlineKeyboardMarkup()
        for i, poem in enumerate(poems, 1):
            lines.append(f"{i}. {poem.title} - {poem.poet}")
            components.add(
                InlineKeyboardButton(f"📖 {i}. {truncate_label(poem.title)}", callback_data=f"poem:{poem.id}"),
                row=i,
            )
        lines.append("")
        lines.append("👇 برای نمایش کامل، دکمه شعر را بزنید.")
        await self.send_message(message, rtl("\n".join(lines)), components=components)

    async def add_poem_from_callback(self, callback_query) -> None:
        """اضافه کردن شعر به علاقه‌مندی‌ها از طریق دکمه inline."""
        data = callback_query.data or ""
        message = callback_query.message
        user = getattr(callback_query, "from_user", None) or getattr(callback_query, "author", None)
        if not user:
            if message:
                await message.reply("⚠️ اطلاعات کاربر در دسترس نیست.")
            return
        user_id = user.user_id

        if not message:
            return

        try:
            poem_id = int(data.split(":", 1)[1])
        except (IndexError, ValueError):
            await message.reply("⚠️ درخواست نامعتبر است.")
            return

        poem = self._service.get_poem_by_id(poem_id)
        if not poem:
            await message.reply("⚠️ این شعر پیدا نشد.")
            return

        if user_id not in self._favorites:
            self._favorites[user_id] = []

        if poem_id in self._favorites[user_id]:
            await message.reply(rtl(f"❤️ «{poem.title}» قبلاً به علاقه‌مندی‌ها اضافه شده است."))
            return

        self._favorites[user_id].append(poem_id)
        await message.reply(rtl(f"✅ «{poem.title}» به علاقه‌مندی‌های شما اضافه شد."))
    
    async def _add_favorite_by_text(
        self,
        message: Message,
        user_id: int,
        poet_name: str
    ) -> None:
        """سازگاری با دستور قدیمی /favorite؛ اولین شعر شاعر را اضافه می‌کند."""
        poems, error = self._service.search_poems(poet_name)
        
        if error or not poems:
            await self.send_error(message, error or f"شاعری با نام '{poet_name}' پیدا نشد.")
            return

        poem = poems[0]
        
        if user_id not in self._favorites:
            self._favorites[user_id] = []
        
        if poem.id in self._favorites[user_id]:
            await self.send_message(message, rtl(f"❤️ «{poem.title}» قبلاً به علاقه‌مندی‌ها اضافه شده است."))
            return
        
        self._favorites[user_id].append(poem.id)
        
        await self.send_message(
            message,
            rtl(f"✅ «{poem.title}» به علاقه‌مندی‌های شما اضافه شد!\n✍️ {poem.poet}")
        )
        self.log_user_action(message, f"FAVORITE_ADD: {poem.id}")
