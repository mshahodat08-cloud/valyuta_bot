# 💱 Valyuta va Moliya Telegram Boti (aiogram 3.x)

Ushbu bot O'zbekiston Respublikasi Markaziy Banki (CBU) va Kriptovalyuta birja API'lari integratsiyasiga ega, aiogram 3.x da mukammal va modulli arxitektura asosida yaratilgan telegram bot loyihasidir.

---

## 🌟 Asosiy Imkoniyatlari

1. 🏛 **Markaziy Bank Valyuta Kurslari**:
   - 50+ valyutalarning rasmiy kursi va kunlik o'zgarishi (+/- 🟢🔴)
   - Pagination (sahifalash) va qidiruv imkoniyati
   - Oltin va Kumush metallari gramm narxlari

2. 🔄 **Aqlli Valyuta Konvertori**:
   - Telegram chatda to'g'ridan-to'g'ri matn ko'rinishida hisoblash (Masalan: `100 usd`, `50 eur`, `500000 uzs`)
   - Inline kalkulyator va tezkor konvertatsiya tugmalari

3. 🪙 **Kriptovalyuta Narxlari**:
   - BTC, ETH, TON, USDT, BNB, SOL narxlari (USD va UZS ekvivalentida)
   - 24 soatlik o'zgarish foizlari

4. 🧮 **Moliyaviy Kalkulyatorlar**:
   - **Kredit Kalkulyatori**: Oylik annuitet to'lov, jami foiz va umumiy summani hisoblash
   - **Omonat Kalkulyatori**: Bank depoziti daromadliligini oylar bo'yicha hisoblash

5. 🔔 **Avto-Bildirishnoma**:
   - Kunlik valyuta dayjestiga obuna bo'lish/o'chirish

6. ⚙️ **Admin Panel & Baza**:
   - SQLite (`aiosqlite`) asynchronous ma'lumotlar bazasi
   - Foydalanuvchilar statistikasi va barcha foydalanuvchilarga xabar tarqatish (broadcast)

---

## 📂 Loyiha Strukturasi

```
valyuta_bot/
├── bot/
│   ├── config.py              # Konfiguratsiya va .env sozlamalari
│   ├── loader.py              # Bot, Dispatcher va Background tasklar
│   ├── database/              # SQLite ma'lumotlar bazasi (aiosqlite)
│   │   ├── db.py              # DB so'rovlar menejeri
│   │   └── models.py
│   ├── handlers/              # Telegram handlerlari
│   │   ├── start.py           # Start buyruqlari
│   │   ├── currency.py        # Valyuta kurslari va metallar
│   │   ├── converter.py       # Valyuta konvertori
│   │   ├── crypto.py          # Kriptovalyuta narxlari
│   │   ├── calculators.py     # Kredit va omonat kalkulyatorlari
│   │   └── admin.py           # Admin boshqaruv paneli
│   ├── keyboards/             # Reply va Inline tugmalar
│   │   ├── main_menu.py
│   │   ├── inline_currency.py
│   │   └── inline_calc.py
│   ├── middlewares/           # Avto-foydalanuvchi ro'yxatga olish middleware
│   ├── services/              # CBU va Crypto API servislar
│   │   ├── cbu_api.py
│   │   └── crypto_api.py
│   └── utils/                 # Formatlash va FSM holatlari
│       ├── formatters.py
│       └── states.py
├── main.py                    # Ishga tushirish fayli
├── requirements.txt           # Kerakli kutubxonalar
├── .env.example               # Namuna sozlamalar fayli
└── README.md                  # Yo'riqnoma
```

---

## 🚀 Ishga Tushirish Ketma-ketligi

### 1. Kutubxonalarni o'rnatish
```bash
pip install -r requirements.txt
```

### 2. `.env` faylini sozlash
`.env.example` faylidan nusxa olib, `.env` faylini yarating:
```env
BOT_TOKEN=123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ
ADMINS=123456789
DB_PATH=bot_database.db
```
- `BOT_TOKEN`: @BotFather botidan olingan Bot Token.
- `ADMINS`: O'zingizning Telegram user ID ingiz (masalan, @userinfobot orqali olishingiz mumkin).

### 3. Botni ishga tushirish
```bash
python main.py
```

---

## ⚡ Mualliflik va Texnologiyalar
- **Python 3.10+**
- **aiogram 3.x** (Asynchronous Telegram Bot Framework)
- **aiohttp** (Asynchronous HTTP Client)
- **aiosqlite** (Asynchronous SQLite Database Engine)
