from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

def kb_lang() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="🇷🇺 Рус", callback_data="lang:ru")
    b.button(text="🇬🇧 Eng", callback_data="lang:en")
    b.button(text="🇺🇿 Uzb", callback_data="lang:uz")
    b.adjust(3)
    return b.as_markup()

def kb_main(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="💱 Курсы валют" if lang=="ru" else ("💱 Exchange rates" if lang=="en" else "💱 Valyuta kurslari"),
             callback_data="menu:rates")
    b.button(text="🪙 Криптовалюта" if lang=="ru" else ("🪙 Crypto" if lang=="en" else "🪙 Kripto"),
             callback_data="menu:crypto")
    b.button(text="💬 Онлайн поддержка" if lang=="ru" else ("💬 Support" if lang=="en" else "💬 Yordam"),
             callback_data="menu:support")
    b.button(text="🌍 Язык" if lang=="ru" else ("🌍 Language" if lang=="en" else "🌍 Til"),
             callback_data="menu:lang")
    b.adjust(2, 2)
    return b.as_markup()

def kb_back_to_main(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="🏠 Главное меню" if lang=="ru" else ("🏠 Main menu" if lang=="en" else "🏠 Asosiy menyu"),
             callback_data="menu:home")
    return b.as_markup()

def kb_rates_categories(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    # Категория 1 (USD)
    b.button(text="💵 Доллар" if lang=="ru" else ("💵 Dollar" if lang=="en" else "💵 Dollar"),
             callback_data="rates:cat:usd")
    # Категория 2 (EUR/RUB)
    b.button(text="💶 Евро / ₽ Рубль" if lang=="ru" else ("💶 Euro / ₽ Ruble" if lang=="en" else "💶 Yevro / ₽ Rubl"),
             callback_data="rates:cat:eur")
    b.button(text="⬅️ Назад" if lang=="ru" else ("⬅️ Back" if lang=="en" else "⬅️ Orqaga"),
             callback_data="menu:home")
    b.adjust(1, 1, 1)
    return b.as_markup()

def kb_rates_usd(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="🔄 Обновить все" if lang=="ru" else ("🔄 Refresh all" if lang=="en" else "🔄 Yangilash"),
             callback_data="rates:refresh:usd")
    b.button(text="⬅️ Назад" if lang=="ru" else ("⬅️ Back" if lang=="en" else "⬅️ Orqaga"),
             callback_data="menu:rates")
    b.adjust(1, 1)
    return b.as_markup()

def kb_rates_eur(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="🔄 Обновить все" if lang=="ru" else ("🔄 Refresh all" if lang=="en" else "🔄 Yangilash"),
             callback_data="rates:refresh:eur")
    b.button(text="⬅️ Назад" if lang=="ru" else ("⬅️ Back" if lang=="en" else "⬅️ Orqaga"),
             callback_data="menu:rates")
    b.adjust(1, 1)
    return b.as_markup()

def kb_crypto(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="🪙 BTC→USD", callback_data="crypto:btc_usd")
    b.button(text="🪙 BTC→UZS", callback_data="crypto:btc_uzs")
    b.button(text="🪙 BTC→EUR", callback_data="crypto:btc_eur")
    b.button(text="⬅️ Назад" if lang=="ru" else ("⬅️ Back" if lang=="en" else "⬅️ Orqaga"),
             callback_data="menu:home")
    b.adjust(1, 1, 1, 1)
    return b.as_markup()
