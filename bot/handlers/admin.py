import asyncio
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from bot.config import ADMINS
from bot.database import Database
from bot.utils.states import AdminBroadcastState

router = Router()

def is_admin(user_id: int) -> bool:
    return user_id in ADMINS

@router.message(F.text == "⚙️ Admin Panel")
async def show_admin_panel(message: Message, db: Database):
    if not is_admin(message.from_user.id):
        return

    total_users = await db.count_users()
    subscribed_users = len(await db.get_subscribed_users())

    text = (
        f"<b>⚙️ Admin Boshqaruv Paneli</b>\n\n"
        f"👥 <b>Jami foydalanuvchilar:</b> {total_users} ta\n"
        f"🔔 <b>Kunlik dayjest obunachilari:</b> {subscribed_users} ta\n"
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📢 Barcha foydalanuvchilarga xabar yuborish", callback_data="admin_broadcast")],
            [InlineKeyboardButton(text="📊 Statistikani yangilash", callback_data="admin_refresh_stats")]
        ]
    )
    await message.answer(text, reply_markup=kb, parse_mode="HTML")

@router.callback_query(F.data == "admin_refresh_stats")
async def refresh_admin_stats(callback: CallbackQuery, db: Database):
    if not is_admin(callback.from_user.id):
        return
    total_users = await db.count_users()
    subscribed_users = len(await db.get_subscribed_users())
    text = (
        f"<b>⚙️ Admin Boshqaruv Paneli</b>\n\n"
        f"👥 <b>Jami foydalanuvchilar:</b> {total_users} ta\n"
        f"🔔 <b>Kunlik dayjest obunachilari:</b> {subscribed_users} ta\n"
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📢 Barcha foydalanuvchilarga xabar yuborish", callback_data="admin_broadcast")],
            [InlineKeyboardButton(text="📊 Statistikani yangilash", callback_data="admin_refresh_stats")]
        ]
    )
    try:
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
        await callback.answer("Statistika yangilandi!")
    except Exception:
        await callback.answer("Statistika so'nggi holatda.")

@router.callback_query(F.data == "admin_broadcast")
async def start_broadcast(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminBroadcastState.waiting_for_message)
    await callback.message.answer("📢 Barcha foydalanuvchilarga yubormoqchi bo'lgan xabaringizni kiriting:")
    await callback.answer()

@router.message(AdminBroadcastState.waiting_for_message)
async def process_broadcast_message(message: Message, state: FSMContext, db: Database):
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    
    users = await db.get_all_users()
    status_msg = await message.answer(f"⏳ Xabar {len(users)} ta foydalanuvchiga yuborilmoqda...")

    success = 0
    failed = 0

    for user in users:
        user_id = user["user_id"]
        try:
            await message.send_copy(chat_id=user_id)
            success += 1
            await asyncio.sleep(0.05)  # rate limit bypass
        except Exception:
            failed += 1

    await status_msg.edit_text(
        f"<b>✅ Xabar tarqatish yakunlandi!</b>\n\n"
        f"🟢 Muvaffaqiyatli: {success} ta\n"
        f"🔴 Muvaffaqiyatsiz (bloklagan): {failed} ta",
        parse_mode="HTML"
    )
