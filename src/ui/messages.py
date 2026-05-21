"""Message formatters kept separate from handlers."""

from __future__ import annotations

from math import ceil

from ..database.models import Poem
from ..utils.persian_text import rtl
from .keyboards import BOOKS_PAGE_SIZE, POETS_PAGE_SIZE, SEARCH_PAGE_SIZE


def welcome_message() -> str:
    return rtl(
        "🌟 به ربات اشعار برکه‌نگار خوش آمدید!\n\n"
        "با دکمه‌های پایین سریع‌تر کار کنید:\n"
        "🎲 شعر تصادفی: دریافت یک شعر کامل\n"
        "🔮 فال حافظ: دریافت غزل حافظ همراه با تعبیر\n"
        "🔍 جستجوی شعر: عنوان یا بخشی از متن شعر را بفرستید\n"
        "👤 جستجوی شاعر: نام شاعر را جداگانه جستجو کنید\n"
        "✍️ فهرست شاعران: انتخاب شاعر با دکمه\n"
        "❤️ علاقه‌مندی‌ها: ذخیره شعرهای محبوب\n"
        "📊 آمار ربات: وضعیت دیتابیس\n\n"
        "💡 بعد از جستجو، نتایج صفحه‌بندی می‌شوند و محدود به ۲۰ مورد نیستند.\n\n"
        "ساخته شده با عشق توسط بولوب❤️\n\n"
        "جهت مشاهده هرگونه مشکل،ایده،انتقاد و حمایت از ربات لطفا با بولوب در تماس باشید.\n"
        "@bolooob\n"
        "لطفا با عضو شدن در کانال و فرستادن محتوا به بولوب از این پروژه حمایت کنید .\n"
        "کانال ما : http://ble.ir/berkeh_negar"
    ) 


def search_prompt() -> str:
    return rtl(
        "🔍 عنوان یا بخشی از متن شعر را بفرستید.\n\n"
        "مثال‌ها:\n"
        "`/search الا یا ایها الساقی`\n"
        "`الا یا ایها الساقی`"
    )


def poet_search_prompt() -> str:
    return rtl(
        "👤 نام شاعر را بفرستید.\n\n"
        "مثال‌ها:\n"
        "`/poet حافظ`\n"
        "`مولانا`"
    )


def search_results_message(poems: list[Poem], query: str, page: int, page_size: int = SEARCH_PAGE_SIZE) -> str:
    total_pages = max(1, ceil(len(poems) / page_size))
    page = max(1, min(page, total_pages))
    start = (page - 1) * page_size
    visible_poems = poems[start : start + page_size]
    lines = [
        f"🔍 نتیجه جستجو برای: {query}",
        f"📊 تعداد نتیجه‌ها: {len(poems)} شعر",
        f"📄 صفحه {page} از {total_pages}",
        "",
        "📖 نتیجه‌های این صفحه:",
    ]
    for offset, poem in enumerate(visible_poems, 1):
        lines.append(f"{start + offset}. {poem.title or 'بدون عنوان'} - {poem.poet}")
    lines.append("")
    lines.append("👇 برای مشاهده شعر کامل، دکمه همان شعر را بزنید.")
    return rtl("\n".join(lines))


def poets_message(poets: list[str], page: int, total_count: int, page_size: int) -> str:
    total_pages = max(1, ceil(total_count / page_size))
    start = (page - 1) * page_size
    lines = [
        "✍️ فهرست شاعران",
        f"📊 تعداد کل: {total_count} شاعر",
        f"📄 صفحه {page} از {total_pages}",
        "",
    ]
    for offset, poet in enumerate(poets, 1):
        lines.append(f"{start + offset}. {poet}")
    lines.append("")
    lines.append("👇 روی نام شاعر بزنید تا شعرهایش را ببینید.")
    return rtl("\n".join(lines))


def poet_search_results_message(poets: list[str], query: str, page: int, page_size: int = POETS_PAGE_SIZE) -> str:
    total_pages = max(1, ceil(len(poets) / page_size))
    page = max(1, min(page, total_pages))
    start = (page - 1) * page_size
    visible_poets = poets[start : start + page_size]
    lines = [
        f"👤 نتیجه جستجوی شاعر برای: {query}",
        f"📊 تعداد نتیجه‌ها: {len(poets)} شاعر",
        f"📄 صفحه {page} از {total_pages}",
        "",
    ]
    for offset, poet in enumerate(visible_poets, 1):
        lines.append(f"{start + offset}. {poet}")
    lines.append("")
    lines.append("👇 روی نام شاعر بزنید.")
    return rtl("\n".join(lines))


def poet_books_message(poet: str, books: list[str], page: int) -> str:
    total_pages = max(1, ceil(len(books) / BOOKS_PAGE_SIZE))
    page = max(1, min(page, total_pages))
    start = (page - 1) * BOOKS_PAGE_SIZE
    visible_books = books[start : start + BOOKS_PAGE_SIZE]
    lines = [
        f"✍️ {poet}",
        f"📚 کتاب‌های موجود: {len(books)}",
        f"📄 صفحه {page} از {total_pages}",
        "",
    ]
    for offset, book in enumerate(visible_books, 1):
        lines.append(f"{start + offset}. {book}")
    lines.append("")
    lines.append("👇 اول کتاب را انتخاب کنید تا شعرهای همان کتاب نمایش داده شود.")
    return rtl("\n".join(lines))


def poet_poems_message(poems: list[Poem], poet: str, page: int, page_size: int = SEARCH_PAGE_SIZE, book: str = "") -> str:
    total_pages = max(1, ceil(len(poems) / page_size))
    page = max(1, min(page, total_pages))
    start = (page - 1) * page_size
    visible_poems = poems[start : start + page_size]
    header = f"📚 {book}" if book else f"✍️ شعرهای {poet}"
    lines = [
        header,
        f"📊 تعداد شعرها: {len(poems)}",
        f"📄 صفحه {page} از {total_pages}",
        "",
    ]
    for offset, poem in enumerate(visible_poems, 1):
        lines.append(f"{start + offset}. {poem.title or 'بدون عنوان'}")
    lines.append("")
    lines.append("👇 برای مشاهده شعر کامل، دکمه همان شعر را بزنید.")
    return rtl("\n".join(lines))
