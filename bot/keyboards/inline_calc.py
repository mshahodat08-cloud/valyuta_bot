from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_converter_keyboard() -> InlineKeyboardMarkup:
    """Valyuta konvertori tezkor tugmalari"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇸 100 USD ➡️ UZS", callback_data="calc_quick_100_USD_UZS"),
                InlineKeyboardButton(text="🇺🇸 1 000 USD ➡️ UZS", callback_data="calc_quick_1000_USD_UZS")
            ],
            [
                InlineKeyboardButton(text="🇪🇺 100 EUR ➡️ UZS", callback_data="calc_quick_100_EUR_UZS"),
                InlineKeyboardButton(text="🇷🇺 10 000 RUB ➡️ UZS", callback_data="calc_quick_10000_RUB_UZS")
            ],
            [
                InlineKeyboardButton(text="✏️ Boshqa summa va valyuta kiritish", callback_data="calc_custom")
            ]
        ]
    )

def get_finance_calc_keyboard() -> InlineKeyboardMarkup:
    """Moliyaviy kalkulyator tanlovi"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🏦 Kredit Kalkulyatori", callback_data="calc_type_loan"),
                InlineKeyboardButton(text="💰 Omonat Kalkulyatori", callback_data="calc_type_deposit")
            ]
        ]
    )

def get_wallet_currency_keyboard() -> InlineKeyboardMarkup:
    """Mablag'ni konvertatsiya qilish uchun valyuta tanlash tugmalari"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇸 USD (AQSh Dollari)", callback_data="wcurr_USD"),
                InlineKeyboardButton(text="🇪🇺 EUR (Yevro)", callback_data="wcurr_EUR")
            ],
            [
                InlineKeyboardButton(text="🇷🇺 RUB (Rubl)", callback_data="wcurr_RUB"),
                InlineKeyboardButton(text="🇨🇳 CNY (Yuan)", callback_data="wcurr_CNY")
            ],
            [
                InlineKeyboardButton(text="🇬🇧 GBP (Funt)", callback_data="wcurr_GBP"),
                InlineKeyboardButton(text="🇰🇿 KZT (Tenge)", callback_data="wcurr_KZT")
            ],
            [
                InlineKeyboardButton(text="📊 Barcha Valyutalarga Bir Yo'la", callback_data="wcurr_ALL")
            ]
        ]
    )
