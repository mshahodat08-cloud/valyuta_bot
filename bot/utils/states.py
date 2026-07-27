from aiogram.fsm.state import State, StatesGroup

class ConverterState(StatesGroup):
    waiting_for_amount = State()

class WalletCalcState(StatesGroup):
    waiting_for_amount = State()
    waiting_for_target = State()

class LoanCalcState(StatesGroup):
    waiting_for_amount = State()
    waiting_for_percent = State()
    waiting_for_months = State()

class DepositCalcState(StatesGroup):
    waiting_for_amount = State()
    waiting_for_percent = State()
    waiting_for_months = State()

class AdminBroadcastState(StatesGroup):
    waiting_for_message = State()
