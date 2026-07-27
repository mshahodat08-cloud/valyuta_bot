from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from bot.services import CBUService
from bot.keyboards import (
    get_currency_selector_keyboard,
    get_currency_card_keyboard,
    get_all_currencies_keyboard
)
from bot.utils.formatters import format_daily_digest, format_currency_card, format_number

router = Router()

@router.message(F.text == "💱 Valyuta Kurslari")
async def show_currency_rates(message: Message):
    rates = await CBUService.get_popular()
    if not rates:
        await message.answer("⚠️ Valyuta kurslarini olishda vaqtinchalik uzilish bo'ldi. Birozdan so'ng qayta urinib ko'ring.")
        return

    text = format_daily_digest(rates)
    kb = get_currency_selector_keyboard()
    await message.answer(text, reply_markup=kb, parse_mode="HTML")

@router.message(F.text == "🏆 Metal Narxlari")
async def show_precious_metals(message: Message):
    metals = await CBUService.get_metals()
    if not metals:
        await message.answer("⚠️ Qimmatbaho metallar narxlarini yuklashda xatolik yuz berdi.")
        return

    text = "<b>🏆 Qimmatbaho Metallar Narxlari (CBU)</b>\n\n"
    icons = {"XAU": "🥇 Oltin (999.9)", "XAG": "🥈 Kumush", "XPT": "⚪ Platina", "XPD": "🔘 Palladiy"}

    for item in metals:
        code = item.get("Ccy", "")
        name = icons.get(code, item.get("CcyNm_UZ", code))
        rate = float(item.get("Rate", 0))
        diff = item.get("Diff", "0")
        diff_str = f"+{diff} 🟢" if float(diff) > 0 else (f"{diff} 🔴" if float(diff) < 0 else "0.00 ⚪")

        text += f"<b>{name}:</b>\n"
        text += f" ├ 1 gramm narxi: <b>{format_number(rate)} UZS</b>\n"
        text += f" └ O'zgarish: {diff_str}\n\n"

    text += f"📅 <i>Sana: {metals[0].get('Date', '')}</i>"
    await message.answer(text, parse_mode="HTML")

@router.callback_query(F.data.startswith("curr_"))
async def process_currency_callback(callback: CallbackQuery):
    data = callback.data
    
    if data == "curr_all_1" or data.startswith("curr_all_"):
        page = int(data.split("_")[-1])
        all_rates = await CBUService.get_rates()
        kb = get_all_currencies_keyboard(all_rates, page=page)
        await callback.message.edit_text(
            f"<b>📋 Barcha Valyutalar Ro'yxati (Jami: {len(all_rates)} ta):</b>\nBatafsil ko'rish uchun valyutani tanlang:",
            reply_markup=kb,
            parse_mode="HTML"
        )
        await callback.answer()
        return

    code = data.replace("curr_", "")
    info = await CBUService.get_by_code(code)
    if info:
        text = format_currency_card(info)
        kb = get_currency_card_keyboard(code)
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    else:
        await callback.answer("Valyuta topilmadi!", show_alert=True)

@router.callback_query(F.data == "refresh_rates")
async def refresh_rates_callback(callback: CallbackQuery):
    rates = await CBUService.get_popular(force_refresh=True)
    text = format_daily_digest(rates)
    kb = get_currency_selector_keyboard()
    try:
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
        await callback.answer("✅ Kurslar yangilandi!")
    except Exception:
        await callback.answer("Kurslar allaqachon eng so'nggi holatda.")

@router.callback_query(F.data == "back_to_currencies")
async def back_to_currencies(callback: CallbackQuery):
    rates = await CBUService.get_popular()
    text = format_daily_digest(rates)
    kb = get_currency_selector_keyboard()
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()
