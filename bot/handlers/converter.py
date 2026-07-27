import re
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.services import CBUService
from bot.keyboards import get_converter_keyboard, get_wallet_currency_keyboard
from bot.utils.formatters import format_number
from bot.utils.states import ConverterState, WalletCalcState

router = Router()

@router.message(F.text == "🔄 Valyuta Konvertori")
async def show_converter_menu(message: Message):
    text = (
        "<b>🔄 Valyuta Konvertori</b>\n\n"
        "Tezkor hisoblash tugmalaridan foydalaning yoki biron miqdorni matn ko'rinishida yozing.\n\n"
        "<b>Masalan:</b>\n"
        "• <code>100 usd</code>\n"
        "• <code>50 eur</code>\n"
        "• <code>2500 rub</code>\n"
        "• <code>1000000 uzs</code>"
    )
    kb = get_converter_keyboard()
    await message.answer(text, reply_markup=kb, parse_mode="HTML")

# --- MENING MABLAG'IM (HAMYON) INTERAKTIV XIZMATI ---
@router.message(F.text == "💵 Mening Mablag'im")
async def start_wallet_calc(message: Message, state: FSMContext):
    await state.set_state(WalletCalcState.waiting_for_amount)
    text = (
        "💰 <b>Sizda qancha mablag' (pulingiz) bor?</b>\n\n"
        "Iltimos, summani kiriting (masalan: <code>15000000</code> so'm yoki <code>1200 usd</code>):\n"
        "<i>Agar valyuta yozilmasa, avtomatik So'm (UZS) deb qabul qilinadi.</i>"
    )
    await message.answer(text, parse_mode="HTML")

@router.message(WalletCalcState.waiting_for_amount)
async def process_wallet_amount(message: Message, state: FSMContext):
    raw_text = message.text.strip().lower()
    
    # Check if user typed amount with currency e.g. "1200 usd" or "15000000 uzs"
    match = re.match(r"^(\d+[\.,]?\d*)\s*([a-zA-Z]{3})?$", raw_text)
    if not match:
        await message.answer("⚠️ Iltimos, summani to'g'ri shaklda kiriting (masalan: <code>15000000</code> yoki <code>1500 usd</code>):", parse_mode="HTML")
        return

    amount_val = float(match.group(1).replace(",", "."))
    curr_code = match.group(2).upper() if match.group(2) else "UZS"

    if amount_val <= 0:
        await message.answer("⚠️ Summa musbat son bo'lishi kerak!")
        return

    # Save to state data
    await state.update_data(amount=amount_val, base_currency=curr_code)
    await state.set_state(WalletCalcState.waiting_for_target)

    kb = get_wallet_currency_keyboard()
    text = (
        f"💵 <b>Kiritilgan mablag':</b> <code>{format_number(amount_val)} {curr_code}</code>\n\n"
        f"Ushbu summani qaysi valyutaga o'tkazmoqchisiz?\n"
        f"👇 Quyidagi tugmalardan birini tanlang:"
    )
    await message.answer(text, reply_markup=kb, parse_mode="HTML")

@router.callback_query(F.data.startswith("wcurr_"))
async def process_wallet_currency_selection(callback: CallbackQuery, state: FSMContext):
    target = callback.data.replace("wcurr_", "")
    data = await state.get_data()
    
    amount = data.get("amount", 0)
    base_currency = data.get("base_currency", "UZS")
    await state.clear()

    if not amount:
        await callback.answer("Sessiya muddati tugagan. Qaytadan urinib ko'ring.", show_alert=True)
        return

    # Calculate base amount in UZS first
    if base_currency == "UZS":
        amount_in_uzs = amount
    else:
        info_base = await CBUService.get_by_code(base_currency)
        rate_base = float(info_base["Rate"]) if info_base else 1.0
        amount_in_uzs = amount * rate_base

    if target == "ALL":
        # Convert to all top currencies
        popular = ["USD", "EUR", "RUB", "CNY", "GBP", "KZT"]
        text = f"💰 <b>{format_number(amount)} {base_currency} mablag'ingizning boshqa valyutalardagi ekvivalenti:</b>\n\n"
        
        for c_code in popular:
            if c_code == base_currency:
                continue
            c_info = await CBUService.get_by_code(c_code)
            if c_info:
                c_rate = float(c_info["Rate"])
                converted = amount_in_uzs / c_rate
                text += f"🔹 <b>{c_code} ({c_info.get('CcyNm_UZ', '')}):</b> <code>{format_number(converted, 2)} {c_code}</code>\n"
        
        if base_currency != "UZS":
            text += f"\n🇺🇿 <b>O'zbek so'mida (UZS):</b> <code>{format_number(amount_in_uzs)} UZS</code>\n"
        
        text += "\n🏛 <i>Markaziy Bank rasmiy kurslari bo'yicha hisoblandi.</i>"
        await callback.message.edit_text(text, parse_mode="HTML")
        await callback.answer()
        return

    # Convert to single target currency
    if target == "UZS":
        result = amount_in_uzs
        text = (
            f"<b>💵 Mablag'ingiz Hisob-kitobi:</b>\n\n"
            f"💰 <b>Boshlang'ich mablag':</b> {format_number(amount)} {base_currency}\n"
            f"🇺🇿 <b>So'mdagi miqdori (UZS):</b> <code>{format_number(result)} UZS</code>"
        )
    else:
        info_target = await CBUService.get_by_code(target)
        if not info_target:
            await callback.answer("Valyuta kursi topilmadi.", show_alert=True)
            return

        rate_target = float(info_target["Rate"])
        result = amount_in_uzs / rate_target
        
        text = (
            f"<b>💵 Mablag'ingiz Hisob-kitobi:</b>\n\n"
            f"💰 <b>Boshlang'ich mablag':</b> {format_number(amount)} {base_currency}\n"
            f"🎯 <b>{target} ({info_target.get('CcyNm_UZ', '')}):</b> <code>{format_number(result, 2)} {target}</code>\n\n"
            f"<i>1 {target} = {format_number(rate_target)} UZS</i>"
        )

    await callback.message.edit_text(text, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("convert_quick_"))
@router.callback_query(F.data.startswith("calc_quick_"))
async def process_quick_conversion(callback: CallbackQuery):
    parts = callback.data.split("_")
    # format: calc_quick_100_USD_UZS
    amount = float(parts[2])
    from_curr = parts[3]
    to_curr = parts[4]

    info_from = await CBUService.get_by_code(from_curr)
    if not info_from and from_curr != "UZS":
        await callback.answer("Valyuta kursi topilmadi", show_alert=True)
        return

    rate_from = float(info_from["Rate"]) if info_from else 1.0
    result_uzs = amount * rate_from

    text = (
        f"<b>🔄 Konvertatsiya Natijasi:</b>\n\n"
        f"💵 <b>{format_number(amount)} {from_curr}</b> = <b>{format_number(result_uzs)} UZS</b>\n\n"
        f"<i>1 {from_curr} = {format_number(rate_from)} UZS (MB kursi bo'yicha)</i>"
    )
    await callback.message.answer(text, parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "calc_custom")
async def start_custom_conversion(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ConverterState.waiting_for_amount)
    text = "✍️ Hisoblamoqchi bo'lgan summangiz va valyutangizni kiriting:\n(Masalan: <code>250 usd</code> yoki <code>750000 uzs</code>)"
    await callback.message.answer(text, parse_mode="HTML")
    await callback.answer()

@router.message(ConverterState.waiting_for_amount)
async def process_custom_amount(message: Message, state: FSMContext):
    await state.clear()
    await parse_and_convert(message)

# Smart regex handler for text pattern like "100 usd", "50000 uzs", "15.5 eur"
@router.message(F.text.regexp(r"^(\d+[\.,]?\d*)\s*([a-zA-Z]{3})$"))
async def handle_regex_conversion(message: Message):
    await parse_and_convert(message)

async def parse_and_convert(message: Message):
    match = re.match(r"^(\d+[\.,]?\d*)\s*([a-zA-Z]{3})$", message.text.strip())
    if not match:
        await message.answer("⚠️ Noto'g me'yor format. Masalan: <code>100 usd</code> shaklida kiriting.", parse_mode="HTML")
        return

    amount_str = match.group(1).replace(",", ".")
    currency_code = match.group(2).upper()
    amount = float(amount_str)

    if currency_code == "UZS":
        # Convert UZS to USD, EUR, RUB
        usd_info = await CBUService.get_by_code("USD")
        eur_info = await CBUService.get_by_code("EUR")
        rub_info = await CBUService.get_by_code("RUB")

        usd_rate = float(usd_info["Rate"]) if usd_info else 12700
        eur_rate = float(eur_info["Rate"]) if eur_info else 13800
        rub_rate = float(rub_info["Rate"]) if rub_info else 140

        text = (
            f"<b>🔄 {format_number(amount)} UZS ning nisbati:</b>\n\n"
            f"🇺🇸 <b>{format_number(amount / usd_rate, 2)} USD</b>\n"
            f"🇪🇺 <b>{format_number(amount / eur_rate, 2)} EUR</b>\n"
            f"🇷🇺 <b>{format_number(amount / rub_rate, 2)} RUB</b>\n"
        )
        await message.answer(text, parse_mode="HTML")
        return

    info = await CBUService.get_by_code(currency_code)
    if not info:
        await message.answer(f"⚠️ <b>{currency_code}</b> valyutasi topilmadi. Qayta urinib ko'ring.", parse_mode="HTML")
        return

    rate = float(info.get("Rate", 0))
    total_uzs = amount * rate

    text = (
        f"<b>🔄 Konvertatsiya Natijasi:</b>\n\n"
        f"💵 <b>{format_number(amount)} {currency_code}</b> = <b>{format_number(total_uzs)} UZS</b>\n\n"
        f"<i>1 {currency_code} = {format_number(rate)} UZS ({info.get('CcyNm_UZ', '')})</i>"
    )
    await message.answer(text, parse_mode="HTML")
