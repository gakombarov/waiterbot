from datetime import datetime
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import StateFilter
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from app.handlers.HandleFactory import HandlerFactory
import app.database.requests as rq
import app.keyboards as kb


class StatsStates(StatesGroup):
    waiting_for_date = State()

stats = Router()


@stats.callback_query(F.data == 'stats')
async def start_stats(callback: CallbackQuery, state: FSMContext):
    await callback.answer('Меню статистики')
    await callback.message.answer('Введите дату в формате ДД.ММ.ГГГГ\nИли введите период в формате ДД.ММ.ГГГГ-ДД.ММ.ГГГГ',
                                  reply_markup=kb.cancel_button())
    await state.set_state(StatsStates.waiting_for_date)
    await callback.answer()


@stats.callback_query(F.data == 'back_main_menu')
async def back_to_main_menu(callback: CallbackQuery):
    await callback.answer('Возвращаемся в главное меню')
    await callback.message.answer('Добро пожаловать в главное меню!\nОзнакомьтесь с меню ниже и выберете нужный вам пункт.\nДля получения информации введите \\help',
                                  reply_markup=kb.get_main_menu())


@stats.message(StatsStates.waiting_for_date)
async def proccess_data_input(message: Message, state: FSMContext):
    user_input = message.text.strip()

    if '-' in user_input:
        dates = user_input.split('-')
        if len(dates) != 2:
            await message.answer("Неверный формат периода. Используйте ДД.ММ.ГГГГ-ДД.ММ.ГГГГ")
            return
        try:
            start_date = dates[0].strip()
            end_date = dates[1].strip()

            if end_date < start_date:
                await message.answer("Конечная дата не может быть раньше начальной")
                return

            stats_data = await rq.get_income_by_date(message.from_user.id, start_date, end_date)
            summary = f"📊 Сводка за период с {start_date} по {end_date}:\n\n"
            summary += f"💲 Продажи: {stats_data.sales_amount} ₽\n"
            summary += f"🔥 Процент с продаж: {stats_data.sales_income} ₽\n"
            summary += f"⏱️ Отработано часов: {stats_data.hours_worked}\n"
            summary += f"💰 Зарплата: {stats_data.hours_salary} ₽\n"
            summary += f"🪙 Чаевые: {stats_data.tips} ₽\n"
            summary += f"💸 Доп. доход: {stats_data.another_incomes} ₽\n"
            summary += f"🚩 Штрафы: {stats_data.deductions} ₽\n"
            summary += f"———————————————\n"
            summary += f"💵 Общий доход: {stats_data.total_income} ₽"

            await message.answer(summary, reply_markup=kb.get_main_menu())
            
        except ValueError:
            await message.answer("Ошибка в формате дат. Проверьте правильность ввода.")
    
    else:
        try:
            target_date = user_input
            
            stats_data = await rq.get_income_by_date(message.from_user.id, target_date)
            summary = f"📊 Сводка за {target_date}:\n\n"
            summary += f"💲 Продажи: {stats_data.sales_amount} ₽\n"
            summary += f"🔥 Процент с продаж: {stats_data.sales_income} ₽\n"
            summary += f"⏱️ Отработано часов: {stats_data.hours_worked}\n"
            summary += f"💰 Зарплата: {stats_data.hours_salary} ₽\n"
            summary += f"🪙 Чаевые: {stats_data.tips} ₽\n"
            summary += f"💸 Доп. доход: {stats_data.another_incomes} ₽\n"
            summary += f"🚩 Штрафы: {stats_data.deductions} ₽\n"
            summary += f"———————————————\n"
            summary += f"💵 Общий доход: {stats_data.total_income} ₽"

            await message.answer(summary, reply_markup=kb.get_main_menu())
            
        except ValueError:
            await message.answer("Неверный формат даты. Используйте ДД.ММ.ГГГГ")
    
    await state.clear()