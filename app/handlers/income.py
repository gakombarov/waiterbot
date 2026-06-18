from datetime import datetime
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import StateFilter
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from app.handlers.HandleFactory import HandlerFactory
import app.database.requests as rq
import app.keyboards as kb

class IncomeStates(StatesGroup):
    choosing_date = State()
    input_date = State()

income = Router()

income_factory = HandlerFactory(income)

async def get_sales_success_message(amount, date_str, tg_id):
    income = await rq.get_income_by_date(tg_id, date_str)
    if income and income.sales_income:
        return f"💲 Продажи в размере {float(amount):.2f} ₽ успешно сохранены!\n🔥 Ваш процент с продаж составил {float(income.sales_income):.2f} ₽"
    return f"💲 Продажи в размере {float(amount):.2f} ₽ успешно сохранены!"

async def get_hours_worked_success_message(amount, date_str, tg_id):
    income = await rq.get_income_by_date(tg_id, date_str)
    if income and income.hours_worked:
        return f"⏱️ {float(amount):.2f} часов успешно сохранено!\n🔥 Ваш заработок за часы составил {float(income.hours_salary):.2f} ₽"
    return f"{float(amount):.2f} часов успешно сохранено!"

income_factory.register_type(
    'tips', rq.update_tips,
    'Введите сумму чаевых',
    'Чаевые в размере {amount} ₽ успешно сохранены!',
    success_reply_markup_func=kb.get_income_menu
)

income_factory.register_type(
    'sales', rq.update_sales,
    'Введите сумму продаж',
    'Продажи в размере {amount} ₽ успешно сохранены!',
    success_message_func=get_sales_success_message,
    success_reply_markup_func=kb.get_income_menu
)

income_factory.register_type(
    'worked_hours', rq.update_worked_hours,
    'Введите отработанные часы',
    '{amount} часов успешно сохранено!',
    success_message_func=get_hours_worked_success_message,
    success_reply_markup_func=kb.get_income_menu
)

income_factory.register_type(
    'another_income', rq.update_another_income,
    'Введите общее число ваших других доходов\nНапример премии и т.п.',
    'Ваш дополнительный доход в размере {amount} ₽ успешно сохранен!',
    success_reply_markup_func=kb.get_income_menu
)

income_factory.register_type(
    'penalties', rq.update_penalties,
    'Введите общее число ваших штрафов',
    'Ваши штрафы в размере {amount} ₽ успешно сохранены!',
    success_reply_markup_func=kb.get_income_menu
)

@income.callback_query(F.data == 'income')
async def input_income(callback: CallbackQuery, state: FSMContext):
    await callback.answer('Меню ввода доходов')
    await callback.message.answer('За какую дату вводим доход?', 
                                reply_markup=kb.get_date_choise_keyboard())
    await state.set_state(IncomeStates.choosing_date)

@income.callback_query(IncomeStates.choosing_date, F.data == 'today')
async def choose_today(callback: CallbackQuery, state: FSMContext):
    today = datetime.now().strftime("%d.%m.%Y")
    await state.update_data(income_date=today)
    await callback.message.answer(f'Выбрана дата: {today}\nЧто будем вводить?', 
                                reply_markup=kb.get_income_menu())
    await state.set_state(None)

@income.callback_query(IncomeStates.choosing_date, F.data == 'other_date')
async def choose_other_date(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer('Введите дату в формате ДД.ММ.ГГГГ')
    await state.set_state(IncomeStates.input_date)

@income.message(IncomeStates.input_date)
async def input_other_date(message: Message, state: FSMContext):
    try:
        input_date = datetime.strptime(message.text, "%d.%m.%Y")
        await state.update_data(income_date=message.text)
        await message.answer(f'Выбрана дата: {message.text}\nЧто будем вводить?', 
                           reply_markup=kb.get_income_menu())
        await state.set_state(None)
    except ValueError:
        await message.answer("❌ Неверный формат даты. Введите дату в формате ДД.ММ.ГГГГ")

@income.callback_query(F.data == 'confirm_income')
async def confirm_all_income(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    date_str = data.get('income_date')
    
    if not date_str:
        await callback.answer("❌ Сначала выберите дату!")
        return

    income_record = await rq.get_income_by_date(callback.from_user.id, date_str)
    
    if not income_record:
        await callback.answer("❌ Нет данных за выбранную дату")
        return

    summary = f"📊 Сводка за {date_str}:\n\n"
    summary += f"💲 Продажи: {float(income_record.sales_amount):.2f} ₽\n"
    summary += f"🔥 Процент с продаж: {float(income_record.sales_income):.2f} ₽\n"
    summary += f"⏱️ Отработано часов: {float(income_record.hours_worked):.2f}\n"
    summary += f"💰 Зарплата: {float(income_record.hours_salary):.2f} ₽\n"
    summary += f"🪙 Чаевые: {float(income_record.tips):.2f} ₽\n"
    summary += f"💸 Доп. доход: {float(income_record.another_incomes):.2f} ₽\n"
    summary += f"🚩 Штрафы: {float(income_record.deductions):.2f} ₽\n"
    summary += f"———————————————\n"
    summary += f"💵 Общий доход: {float(income_record.total_income):.2f} ₽"

    await callback.answer('Все данные сохранены!')
    await callback.message.answer(summary, reply_markup=kb.get_main_menu())
    await state.clear()