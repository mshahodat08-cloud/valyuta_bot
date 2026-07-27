from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_currency_selector_keyboard() -> InlineKeyboardMarkup:
    """Mashhur valyutalar inline tugmalari"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇸 USD (Dollar)", callback_data="curr_USD"),
                InlineKeyboardButton(text="🇪🇺 EUR (Yevro)", callback_data="curr_EUR")
            ],
            [
                InlineKeyboardButton(text="🇷🇺 RUB (Rubl)", callback_data="curr_RUB"),
                InlineKeyboardButton(text="🇨🇳 CNY (Yuan)", callback_data="curr_CNY")
            ],
            [
                InlineKeyboardButton(text="🇬🇧 GBP (Funt)", callback_data="curr_GBP"),
                InlineKeyboardButton(text="🇰🇿 KZT (Tenge)", callback_data="curr_KZT")
            ],
            [
                InlineKeyboardButton(text="📋 Barcha Valyutalar Ro'yxati", callback_data="curr_all_1"),
            ],
            [
                InlineKeyboardButton(text="🔄 Yangilash 🔄", callback_data="refresh_rates")
            ]
        ]
    )
    return keyboard

def get_currency_card_keyboard(code: str) -> InlineKeyboardMarkup:
    """Valyuta kartochkasi pastidagi harakat tugmalari"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=f"🔄 {code} ni UZS ga o'tkazish", callback_data=f"convert_quick_{code}_UZS"),
            ],
            [
                InlineKeyboardButton(text="⬅️ Ortga", callback_data="back_to_currencies")
            ]
        ]
    )
    return keyboard

def get_all_currencies_keyboard(currencies: list, page: int = 1, per_page: int = 10) -> InlineKeyboardMarkup:
    """Barcha valyutalar uchun paginationli tugmalar"""
    total_pages = (len(currencies) + per_page - 1) // per_page
    start_idx = (page - 1) * per_page
    end_idx = start_idx + per_page
    current_items = currencies[start_idx:end_idx]

    inline_keyboard = []
    # 2-ta dan bitta qatorda
    row = []
    for item in current_items:
        code = item.get("Ccy", "")
        btn = InlineKeyboardButton(text=f"{code} - {item.get('CcyNm_UZ', '')[:12]}", callback_data=f"curr_{code}")
        row.append(btn)
        if len(row) == 2:
            inline_keyboard.append(row)
            row = []
    if row:
        inline_keyboard.append(row)

    # Navigation buttons
    nav_row = []
    if page > 1:
        nav_row.append(InlineKeyboardButton(text="⬅️ Avvalgisi", callback_data=f"curr_all_{page - 1}"))
    nav_row.append(InlineKeyboardButton(text=f"📄 {page}/{total_pages}", callback_data="noop"))
    if page < total_pages:
        nav_row.append(InlineKeyboardButton(text="Keyingisi ➡️", callback_data=f"curr_all_{page + 1}"))
    
    inline_keyboard.append(nav_row)
    inline_keyboard.append([InlineKeyboardButton(text="🏠 Asosiy Menyuga", callback_data="back_to_currencies")])

    return InlineKeyboardMarkup(inline_keyboard=inline_keyboard)
