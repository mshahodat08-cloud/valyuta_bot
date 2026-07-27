from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.keyboards import get_finance_calc_keyboard
from bot.utils.states import LoanCalcState, DepositCalcState
from bot.utils.formatters import calculate_loan, calculate_deposit, format_number

router = Router()

@router.message(F.text == "🧮 Moliya Kalkulyatori")
async def show_finance_calc_menu(message: Message):
    text = (
        "<b>🧮 Moliyaviy Kalkulyator Bo'limi</b>\n\n"
        "Qaysi kalkulyatordan foydalanmoqchisiz?\n"
        "• <b>Kredit kalkulyatori:</b> Oylik to'lov va umumiy foizlarni hisoblash\n"
        "• <b>Omonat kalkulyatori:</b> Bank depozitidan olinadigan daromadni hisoblash"
    )
    kb = get_finance_calc_keyboard()
    await message.answer(text, reply_markup=kb, parse_mode="HTML")

# --- KREDIT KALKULYATORI FSM ---
@router.callback_query(F.data == "calc_type_loan")
async def start_loan_calc(callback: CallbackQuery, state: FSMContext):
    await state.set_state(LoanCalcState.waiting_for_amount)
    await callback.message.answer(
        "🏦 <b>Kredit Kalkulyatori</b>\n\n1️⃣ Kredit summasini kiriting (masalan: <code>50000000</code> yoki <code>5000000</code>):",
        parse_mode="HTML"
    )
    await callback.answer()

@router.message(LoanCalcState.waiting_for_amount)
async def process_loan_amount(message: Message, state: FSMContext):
    try:
        amount = float(message.text.replace(" ", "").replace(",", "."))
        if amount <= 0:
            raise ValueError
        await state.update_data(amount=amount)
        await state.set_state(LoanCalcState.waiting_for_percent)
        await message.answer("2️⃣ Yillik foiz stavkasini kiriting (masalan: <code>24</code> yoki <code>22.5</code>):", parse_mode="HTML")
    except ValueError:
        await message.answer("⚠️ Iltimos, faqat musbat son kiriting!")

@router.message(LoanCalcState.waiting_for_percent)
async def process_loan_percent(message: Message, state: FSMContext):
    try:
        percent = float(message.text.replace(",", "."))
        if percent <= 0 or percent > 100:
            raise ValueError
        await state.update_data(percent=percent)
        await state.set_state(LoanCalcState.waiting_for_months)
        await message.answer("3️⃣ Kredit muddatini oylarda kiriting (masalan: <code>12</code>, <code>24</code>, <code>36</code>):", parse_mode="HTML")
    except ValueError:
        await message.answer("⚠️ Iltimos, 1 va 100 orasidagi to'g'ri foiz stavkasini kiriting!")

@router.message(LoanCalcState.waiting_for_months)
async def process_loan_months(message: Message, state: FSMContext):
    try:
        months = int(message.text.strip())
        if months <= 0:
            raise ValueError
        
        data = await state.get_data()
        await state.clear()

        res = calculate_loan(data["amount"], data["percent"], months)

        text = (
            f"<b>📊 Kredit Hisob-Kitob Natijasi:</b>\n\n"
            f"💰 <b>Kredit summasi:</b> {format_number(res['amount'])} UZS\n"
            f"📈 <b>Yillik stavka:</b> {res['rate']}%\n"
            f"📅 <b>Muddat:</b> {res['months']} oy\n\n"
            f"📌 <b>Oylik annuitet to'lov:</b> <code>{format_number(res['monthly_payment'])} UZS</code>\n"
            f"💸 <b>Jami foiz to'lovi:</b> <code>{format_number(res['total_interest'])} UZS</code>\n"
            f"💳 <b>Jami qaytariladigan summa:</b> <code>{format_number(res['total_payment'])} UZS</code>"
        )
        await message.answer(text, parse_mode="HTML")

    except ValueError:
        await message.answer("⚠️ Iltimos, kredit muddatini musbat butun son ko'rinishida kiriting!")

# --- OMONAT KALKULYATORI FSM ---
@router.callback_query(F.data == "calc_type_deposit")
async def start_deposit_calc(callback: CallbackQuery, state: FSMContext):
    await state.set_state(DepositCalcState.waiting_for_amount)
    await callback.message.answer(
        "💰 <b>Omonat (Depozit) Kalkulyatori</b>\n\n1️⃣ Omonat summasini kiriting (masalan: <code>10000000</code>):",
        parse_mode="HTML"
    )
    await callback.answer()

@router.message(DepositCalcState.waiting_for_amount)
async def process_dep_amount(message: Message, state: FSMContext):
    try:
        amount = float(message.text.replace(" ", "").replace(",", "."))
        if amount <= 0:
            raise ValueError
        await state.update_data(amount=amount)
        await state.set_state(DepositCalcState.waiting_for_percent)
        await message.answer("2️⃣ Yillik daromad foizini kiriting (masalan: <code>21</code> yoki <code>23</code>):", parse_mode="HTML")
    except ValueError:
        await message.answer("⚠️ Iltimos, to'g'ri summa kiriting!")

@router.message(DepositCalcState.waiting_for_percent)
async def process_dep_percent(message: Message, state: FSMContext):
    try:
        percent = float(message.text.replace(",", "."))
        if percent <= 0:
            raise ValueError
        await state.update_data(percent=percent)
        await state.set_state(DepositCalcState.waiting_for_months)
        await message.answer("3️⃣ Omonat muddatini oylarda kiriting (masalan: <code>6</code>, <code>12</code>, <code>24</code>):", parse_mode="HTML")
    except ValueError:
        await message.answer("⚠️ Iltimos, to'g'ri foiz kiriting!")

@router.message(DepositCalcState.waiting_for_months)
async def process_dep_months(message: Message, state: FSMContext):
    try:
        months = int(message.text.strip())
        if months <= 0:
            raise ValueError

        data = await state.get_data()
        await state.clear()

        res = calculate_deposit(data["amount"], data["percent"], months)

        text = (
            f"<b>📊 Omonat Daromadi Natijasi:</b>\n\n"
            f"💵 <b>Boshlang'ich summa:</b> {format_number(res['amount'])} UZS\n"
            f"📈 <b>Yillik foiz:</b> {res['rate']}%\n"
            f"📅 <b>Muddat:</b> {res['months']} oy\n\n"
            f"🎁 <b>Oylik o'rtacha daromad:</b> <code>{format_number(res['monthly_profit'])} UZS</code>\n"
            f"💰 <b>Jami olinadigan sof foyda:</b> <code>{format_number(res['total_interest'])} UZS</code>\n"
            f"🏆 <b>Muddat oxiridagi jami mablag':</b> <code>{format_number(res['total_amount'])} UZS</code>"
        )
        await message.answer(text, parse_mode="HTML")

    except ValueError:
        await message.answer("⚠️ Iltimos, muddatni oylarda to'g'ri kiriting!")
