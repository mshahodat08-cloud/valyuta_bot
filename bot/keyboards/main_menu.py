from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from bot.config import ADMINS

def get_main_keyboard(user_id: int = 0) -> ReplyKeyboardMarkup:
    """Asosiy menyu tugmalari"""
    buttons = [
        [
            KeyboardButton(text="💱 Valyuta Kurslari"),
            KeyboardButton(text="🔄 Valyuta Konvertori")
        ],
        [
            KeyboardButton(text="💵 Mening Mablag'im"),
            KeyboardButton(text="🪙 Kriptovalyutalar")
        ],
        [
            KeyboardButton(text="🧮 Moliya Kalkulyatori"),
            KeyboardButton(text="🏆 Metal Narxlari")
        ],
        [
            KeyboardButton(text="🔔 Kunlik Dayjest"),
            KeyboardButton(text="ℹ️ Bot Haqida")
        ]
    ]

    # Admin bo'lsa extra tugma qo'shish
    if user_id in ADMINS:
        buttons.append([KeyboardButton(text="⚙️ Admin Panel")])

    return ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
        is_persistent=True
    )
