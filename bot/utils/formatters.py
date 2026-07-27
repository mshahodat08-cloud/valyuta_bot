def format_number(val: float, decimals: int = 2) -> str:
    """Sonlarni bo'sh joy bilan formatlash (masalan: 12 750.00)"""
    try:
        if val == int(val):
            formatted = f"{int(val):,}".replace(",", " ")
        else:
            formatted = f"{val:,.{decimals}f}".replace(",", " ")
        return formatted
    except Exception:
        return str(val)

def format_currency_diff(diff_str: str) -> str:
    """Valyuta farqini ko'rsatish (+15.20 🟢 yoki -5.10 🔴)"""
    try:
        diff = float(diff_str)
        if diff > 0:
            return f"+{diff_str} 🟢"
        elif diff < 0:
            return f"{diff_str} 🔴"
        else:
            return f"0.00 ⚪"
    except Exception:
        return f"{diff_str} ⚪"

def format_daily_digest(rates_dict: dict) -> str:
    """Asosiy valyutalarning umumiy sharhi (HTML formatda)"""
    text = "<b>🏛 O'zbekiston Respublikasi Markaziy Banki Kurslari</b>\n"
    text += f"📅 <i>Sana: {rates_dict.get('USD', {}).get('Date', 'Beshimash')}</i>\n\n"

    emojis = {
        "USD": "🇺🇸",
        "EUR": "🇪🇺",
        "RUB": "🇷🇺",
        "CNY": "🇨🇳",
        "GBP": "🇬🇧",
        "KZT": "🇰🇿"
    }

    for code, info in rates_dict.items():
        flag = emojis.get(code, "🏳️")
        name = info.get("CcyNm_UZ", code)
        rate = float(info.get("Rate", 0))
        diff = info.get("Diff", "0")
        diff_formatted = format_currency_diff(diff)
        
        text += f"{flag} <b>1 {code}</b> ({name}) = <b>{format_number(rate)} so'm</b>\n"
        text += f"   ┗ O'zgarish: {diff_formatted}\n\n"

    text += "💡 <i>Batafsil valyutalar va konvertor uchun quyidagi menyulardan foydalaning.</i>"
    return text

def format_currency_card(info: dict) -> str:
    """Bitta valyuta haqida to'liq kartochka"""
    code = info.get("Ccy", "")
    name = info.get("CcyNm_UZ", "")
    rate = float(info.get("Rate", 0))
    diff = info.get("Diff", "0")
    date = info.get("Date", "")
    diff_fmt = format_currency_diff(diff)

    text = f"<b>💱 Valyuta Ma'lumoti: {code}</b>\n\n"
    text += f"🔹 <b>Nomi:</b> {name}\n"
    text += f"💵 <b>Rasmiy kursi:</b> 1 {code} = <code>{format_number(rate)}</code> UZS\n"
    text += f"📊 <b>Kechagi kunga nisbatan:</b> {diff_fmt}\n"
    text += f"📅 <b>Yangilangan sana:</b> {date}\n"
    return text

def format_crypto_card(crypto_dict: dict) -> str:
    """Kriptovalyuta kurslari HTML matni"""
    text = "<b>🪙 Kriptovalyuta Kurslari (Bozor narxi)</b>\n\n"

    for symbol, data in crypto_dict.items():
        name = data["name"]
        price_usd = data["price_usd"]
        price_uzs = data["price_uzs"]
        change = data["change_24h"]
        
        c_emoji = "🟢" if change >= 0 else "🔴"
        change_str = f"{change:+.2f}% {c_emoji}"

        text += f"<b>{name} ({symbol})</b>\n"
        text += f" ├ 💲 Narxi: <b>${format_number(price_usd, 4 if price_usd < 1 else 2)}</b>\n"
        text += f" ├ 🇺🇿 So'mda: <b>{format_number(price_uzs)} UZS</b>\n"
        text += f" └ 📈 24s o'zgarish: <b>{change_str}</b>\n\n"

    text += "⏱ <i>Narxlar har 3 daqiqada avtomatik yangilanadi.</i>"
    return text

def calculate_loan(amount: float, annual_rate: float, months: int) -> dict:
    """Annuitet kredit to'lovini hisoblash"""
    monthly_rate = (annual_rate / 100) / 12
    if monthly_rate > 0:
        monthly_payment = amount * (monthly_rate * (1 + monthly_rate)**months) / ((1 + monthly_rate)**months - 1)
    else:
        monthly_payment = amount / months

    total_payment = monthly_payment * months
    total_interest = total_payment - amount

    return {
        "amount": amount,
        "rate": annual_rate,
        "months": months,
        "monthly_payment": monthly_payment,
        "total_payment": total_payment,
        "total_interest": total_interest
    }

def calculate_deposit(amount: float, annual_rate: float, months: int) -> dict:
    """Omonat daromadini hisoblash (oddiy foiz)"""
    total_interest = amount * (annual_rate / 100) * (months / 12)
    total_amount = amount + total_interest

    return {
        "amount": amount,
        "rate": annual_rate,
        "months": months,
        "monthly_profit": total_interest / months,
        "total_interest": total_interest,
        "total_amount": total_amount
    }
