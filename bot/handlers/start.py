from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from bot.keyboards import get_main_keyboard
from bot.database import Database
from bot.services import CBUService
from bot.utils.formatters import format_daily_digest

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message, db: Database):
    user_name = message.from_user.first_name
    text = (
        f"<b>Assalomu alaykum, {user_name}! 👋</b>\n\n"
        f"🤖 <b>Valyuta va Moliya Botiga xush kelibsiz!</b>\n\n"
        f"Ushbu bot orqali siz:\n"
        f"  💱 Markaziy Bankning eng so'nggi valyuta kurslarini ko'rishingiz;\n"
        f"  🔄 Valyutalarni lahzalik konvertatsiya qilishingiz;\n"
        f"  🪙 Kriptovalyuta (BTC, ETH, TON, USDT) narxlarini kuzatishingiz;\n"
        f"  🧮 Kredit va Omonat kalkulyatoridan foydalanishingiz;\n"
        f"  🏆 Oltin va Kumush narxlarini bilishingiz mumkin.\n\n"
        f"👇 Kerakli bo'limni tanlash uchun pastdagi menyudan foydalaning:"
    )
    await message.answer(text, reply_markup=get_main_keyboard(message.from_user.id), parse_mode="HTML")

@router.message(F.text == "ℹ️ Bot Haqida")
@router.message(Command("help"))
async def cmd_about(message: Message):
    text = (
        "<b>ℹ️ Bot Haqida Ma'lumot:</b>\n\n"
        "🏛 <b>Manba:</b> O'zbekiston Respublikasi Markaziy Banki (cbu.uz) rasmiy ochiq API xizmati.\n"
        "⚡️ <b>Tezkorlik:</b> Ma'lumotlar avtomatik tarzda keshlanadi va uzluksiz yangilanadi.\n"
        "💡 <b>Kengaytiruv:</b> Valyutadan tashqari kriptovalyuta hamda moliyaviy kalkulyatorlar jamlangan.\n\n"
        "<b>💬 Tezkor buyruqlar:</b>\n"
        "Shunchaki botga <code>100 usd</code>, <code>50 eur</code> yoki <code>100000 uzs</code> deb yuboring, bot avtomatik hisoblab beradi!\n"
    )
    await message.answer(text, parse_mode="HTML")

@router.message(F.text == "🔔 Kunlik Dayjest")
async def cmd_toggle_digest(message: Message, db: Database):
    user_id = message.from_user.id
    status = await db.toggle_daily_digest(user_id)
    if status:
        msg = "✅ <b>Kunlik avto-bildirishnoma yoqildi!</b>\nHar kuni ertalab sizga eng so'nggi valyuta kurslari yuboriladi."
    else:
        msg = "❌ <b>Kunlik avto-bildirishnoma o'chirildi!</b>"
    await message.answer(msg, parse_mode="HTML")
