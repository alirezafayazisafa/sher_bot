from telegram import InlineKeyboardMarkup, ReplyKeyboardMarkup

from src.telegram_bot import to_telegram_markup
from src.ui.keyboards import join_channel_markup, main_menu_markup


def test_to_telegram_markup_converts_menu_keyboard():
    markup = to_telegram_markup(main_menu_markup())

    assert isinstance(markup, ReplyKeyboardMarkup)
    keyboard = markup.keyboard
    assert keyboard[0][0].text == "🎲 شعر تصادفی"
    assert keyboard[1][0].text == "🔍 جستجوی شعر"


def test_to_telegram_markup_converts_inline_keyboard():
    markup = to_telegram_markup(join_channel_markup("https://t.me/example"))

    assert isinstance(markup, InlineKeyboardMarkup)
    keyboard = markup.inline_keyboard
    assert keyboard[0][0].text == "عضویت در کانال"
    assert keyboard[0][0].url == "https://t.me/example"
    assert keyboard[1][0].callback_data == "check_membership"
