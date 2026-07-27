from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from bot.services import CryptoService
from bot.utils.formatters import format_crypto_card

router = Router()

def get_crypto_refresh_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Narxlarni Yangilash", callback_data="refresh_crypto")]
        ]
    )

@router.message(F.text == "🪙 Kriptovalyutalar")
async def show_crypto_prices(message: Message):
    wait_msg = await message.answer("🔄 Kriptobozor narxlari yuklanmoqda...")
    data = await CryptoService.get_crypto_prices()
    
    if not data:
        await wait_msg.edit_text("⚠️ Kriptovalyuta narxlarini olishda xatolik yuz berdi.")
        return

    text = format_crypto_card(data)
    await wait_msg.edit_text(text, reply_markup=get_crypto_refresh_keyboard(), parse_mode="HTML")

@router.callback_query(F.data == "refresh_crypto")
async def refresh_crypto_callback(callback: CallbackQuery):
    data = await CryptoService.get_crypto_prices()
    if not data:
        await callback.answer("Narxlarni yangilab bo'lmadi.", show_alert=True)
        return

    text = format_crypto_card(data)
    try:
        await callback.message.edit_text(text, reply_markup=get_crypto_refresh_keyboard(), parse_mode="HTML")
        await callback.answer("✅ Narxlar yangilandi!")
    except Exception:
        await callback.answer("Narxlar allaqachon so'nggi holatda.")
