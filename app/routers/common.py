from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
import asyncio

from app.texts import t, SUPPORTED_LANGS
from app.keyboards import (
    kb_lang, kb_main, kb_back_to_main,
    kb_rates_categories, kb_rates_usd, kb_rates_eur, kb_crypto
)
from app.services.rates import get_fiat_pair, get_crypto_pair

router = Router()

# Память языка "на минималках" (в боевом варианте лучше хранить в БД)
USER_LANG: dict[int, str] = {}

def get_lang(user_id: int) -> str:
    return USER_LANG.get(user_id, "ru")

def set_lang(user_id: int, lang: str) -> None:
    if lang in SUPPORTED_LANGS:
        USER_LANG[user_id] = lang

def _fmt_value(pair_key: str, value: float) -> str:
    if pair_key in ("usd_uzs", "eur_uzs", "rub_uzs"):
        return f"{value:,.2f} UZS"
    return f"{value:,.4f}"

async def render_usd_category(lang: str) -> tuple[str, str]:
    pairs = ["usd_rub", "usd_uzs", "usd_eur"]
    results = await asyncio.gather(*(get_fiat_pair(p) for p in pairs))  # [(value, ts), ...]
    # ts одинаковый (из кэша ЦБ), берем первый
    ts = results[0][1]

    lines = [
        "💵 *Доллар*",
        "",
        f"• {t(lang,'pair_usd_rub')}: *{_fmt_value('usd_rub', results[0][0])}*",
        f"• {t(lang,'pair_usd_uzs')}: *{_fmt_value('usd_uzs', results[1][0])}*",
        f"• {t(lang,'pair_usd_eur')}: *{_fmt_value('usd_eur', results[2][0])}*",
        "",
        f"🕒 {ts}",
        "📌 Источник: CBU (UZ) 🇺🇿",
    ]
    return "\n".join(lines), ts

async def render_eur_category(lang: str) -> tuple[str, str]:
    pairs = ["eur_usd", "eur_rub", "eur_uzs", "rub_uzs"]
    results = await asyncio.gather(*(get_fiat_pair(p) for p in pairs))
    ts = results[0][1]

    lines = [
        "💶 *Евро / ₽ Рубль*",
        "",
        f"• {t(lang,'pair_eur_usd')}: *{_fmt_value('eur_usd', results[0][0])}*",
        f"• {t(lang,'pair_eur_rub')}: *{_fmt_value('eur_rub', results[1][0])}*",
        f"• {t(lang,'pair_eur_uzs')}: *{_fmt_value('eur_uzs', results[2][0])}*",
        f"• {t(lang,'pair_rub_uzs')}: *{_fmt_value('rub_uzs', results[3][0])}*",
        "",
        f"🕒 {ts}",
        "📌 Источник: CBU (UZ) 🇺🇿",
    ]
    return "\n".join(lines), ts

@router.message(Command("start"))
async def start(message: Message):
    await message.answer(t("ru", "choose_lang"), reply_markup=kb_lang())

@router.callback_query(F.data.startswith("lang:"))
async def choose_lang(call: CallbackQuery):
    lang = call.data.split(":", 1)[1]
    set_lang(call.from_user.id, lang)
    await call.message.edit_text(t(lang, "welcome"), reply_markup=kb_main(lang), parse_mode="Markdown")
    await call.answer()

@router.callback_query(F.data == "menu:lang")
async def menu_lang(call: CallbackQuery):
    await call.message.edit_text(t(get_lang(call.from_user.id), "choose_lang"), reply_markup=kb_lang())
    await call.answer()

@router.callback_query(F.data == "menu:home")
async def menu_home(call: CallbackQuery):
    lang = get_lang(call.from_user.id)
    await call.message.edit_text(t(lang, "welcome"), reply_markup=kb_main(lang), parse_mode="Markdown")
    await call.answer()

@router.callback_query(F.data == "menu:support")
async def menu_support(call: CallbackQuery):
    lang = get_lang(call.from_user.id)
    await call.message.edit_text(t(lang, "support_text"), reply_markup=kb_back_to_main(lang))
    await call.answer()

@router.callback_query(F.data == "menu:rates")
async def menu_rates(call: CallbackQuery):
    lang = get_lang(call.from_user.id)
    await call.message.edit_text(t(lang, "rates_title"), reply_markup=kb_rates_categories(lang))
    await call.answer()

@router.callback_query(F.data == "rates:cat:usd")
async def rates_cat_usd(call: CallbackQuery):
    lang = get_lang(call.from_user.id)
    await call.answer(t(lang, "loading"))
    try:
        text, _ = await render_usd_category(lang)
    except Exception:
        await call.message.answer(t(lang, "error"))
        return
    await call.message.edit_text(text, reply_markup=kb_rates_usd(lang), parse_mode="Markdown")

@router.callback_query(F.data == "rates:cat:eur")
async def rates_cat_eur(call: CallbackQuery):
    lang = get_lang(call.from_user.id)
    await call.answer(t(lang, "loading"))
    try:
        text, _ = await render_eur_category(lang)
    except Exception:
        await call.message.answer(t(lang, "error"))
        return
    await call.message.edit_text(text, reply_markup=kb_rates_eur(lang), parse_mode="Markdown")

@router.callback_query(F.data == "rates:cat:eur")
async def rates_cat_eur(call: CallbackQuery):
    lang = get_lang(call.from_user.id)
    await call.message.edit_text("💶 Евро / ₽ Рубль", reply_markup=kb_rates_eur(lang))
    await call.answer()

@router.callback_query(F.data.startswith("rate:"))
async def show_rate(call: CallbackQuery):
    lang = get_lang(call.from_user.id)
    pair_key = call.data.split(":", 1)[1]

    await call.answer(t(lang, "loading"))

    try:
        value, ts = await get_fiat_pair(pair_key)
    except Exception:
        await call.message.answer(t(lang, "error"))
        return

    # названия пар
    pair_name_map = {
        "usd_rub": t(lang, "pair_usd_rub"),
        "usd_uzs": t(lang, "pair_usd_uzs"),
        "usd_eur": t(lang, "pair_usd_eur"),
        "eur_usd": t(lang, "pair_eur_usd"),
        "eur_rub": t(lang, "pair_eur_rub"),
        "eur_uzs": t(lang, "pair_eur_uzs"),
        "rub_uzs": t(lang, "pair_rub_uzs"),
    }

    # форматирование чисел
    if pair_key in ("usd_uzs", "eur_uzs", "rub_uzs"):
        value_txt = f"{value:,.2f} UZS"
    else:
        value_txt = f"{value:,.4f}"

    text = t(lang, "rate_format").format(pair=pair_name_map[pair_key], value=value_txt, ts=ts)

    # оставим пользователя в том же разделе кнопок:
    kb = kb_rates_usd(lang) if pair_key.startswith("usd_") else kb_rates_eur(lang)
    await call.message.answer(text, reply_markup=kb, parse_mode="Markdown")

@router.callback_query(F.data == "menu:crypto")
async def menu_crypto(call: CallbackQuery):
    lang = get_lang(call.from_user.id)
    await call.message.edit_text(t(lang, "crypto_title"), reply_markup=kb_crypto(lang))
    await call.answer()

@router.callback_query(F.data.startswith("crypto:"))
async def show_crypto(call: CallbackQuery):
    lang = get_lang(call.from_user.id)
    pair_key = call.data.split(":", 1)[1]

    await call.answer(t(lang, "loading"))

    try:
        value, ts = await get_crypto_pair(pair_key)
    except Exception:
        await call.message.answer(t(lang, "error"))
        return

    pair_name_map = {
        "btc_usd": t(lang, "pair_btc_usd"),
        "btc_uzs": t(lang, "pair_btc_uzs"),
        "btc_eur": t(lang, "pair_btc_eur"),
    }

    if pair_key == "btc_uzs":
        value_txt = f"{value:,.0f} UZS"
    elif pair_key == "btc_usd":
        value_txt = f"{value:,.2f} USD"
    else:
        value_txt = f"{value:,.2f} EUR"

    text = t(lang, "rate_format").format(pair=pair_name_map[pair_key], value=value_txt, ts=ts)
    await call.message.answer(text, reply_markup=kb_crypto(lang), parse_mode="Markdown")
@router.callback_query(F.data == "rates:refresh:usd")
async def refresh_usd(call: CallbackQuery):
    lang = get_lang(call.from_user.id)
    await call.answer(t(lang, "loading"))
    try:
        text, _ = await render_usd_category(lang)
    except Exception:
        await call.answer(t(lang, "error"), show_alert=True)
        return
    await call.message.edit_text(text, reply_markup=kb_rates_usd(lang), parse_mode="Markdown")
    await call.answer("✅ Обновлено" if lang=="ru" else ("✅ Updated" if lang=="en" else "✅ Yangilandi"))

@router.callback_query(F.data == "rates:refresh:eur")
async def refresh_eur(call: CallbackQuery):
    lang = get_lang(call.from_user.id)
    await call.answer(t(lang, "loading"))
    try:
        text, _ = await render_eur_category(lang)
    except Exception:
        await call.answer(t(lang, "error"), show_alert=True)
        return
    await call.message.edit_text(text, reply_markup=kb_rates_eur(lang), parse_mode="Markdown")
    await call.answer("✅ Обновлено" if lang=="ru" else ("✅ Updated" if lang=="en" else "✅ Yangilandi"))
