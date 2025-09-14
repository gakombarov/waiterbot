from datetime import datetime
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from app.handlers.income import HandlerFactory
import app.database.requests as rq
import app.keyboards as kb
from typing import Callable, Awaitable, Dict


class EditStates(StatesGroup):
    waiting_for_rest_name = State()
    waiting_for_sale_percentage = State()
    waiting_for_hourly_rate = State()


edit = Router()

edit_factory = HandlerFactory(edit)

@edit.callback_query(F.data == 'edit')
async def edit_menu(callback: CallbackQuery):
    await callback.answer('Меню редактирования')
    await callback.message.answer('Выберете пункт из меню ниже', reply_markup=kb.get_settings_menu())


@edit.callback_query(F.data == 'back_main_menu')
async def back_to_main_menu(callback: CallbackQuery):
    await callback.answer('Возвращаемся в главное меню')
    await callback.message.answer('Добро пожаловать в главное меню!\nОзнакомьтесь с меню ниже и выберете нужный вам пункт.\nДля получения информации введите \\help ',
                             reply_markup=kb.get_main_menu())

@edit.callback_query(F.data == 'update_rest_name')
async def update_rest_name_handler(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer('Введите название заведения в котором вы работаете')
    await state.set_state(EditStates.waiting_for_rest_name)

@edit.message(EditStates.waiting_for_rest_name)
async def process_rest_name(message: Message, state: FSMContext):
    rest_name = message.text.strip()
    
    if not rest_name:
        await message.answer("❌ Название не может быть пустым")
        return
    
    result = await rq.update_rest_name(message.from_user.id, rest_name)
    
    if result:
        await message.answer(f"✅ Теперь название заведения изменено на {rest_name}", 
                           reply_markup=kb.get_settings_menu())
    else:
        await message.answer("❌ Ошибка при сохранении названия")
    
    await state.clear()

edit_factory.register_type(
    'update_sale_percentage', rq.update_sale_percentage,
    'Введите какой у вас процент с продаж',
    'Процент с продаж в размере {amount} % успешно сохранен',
    success_reply_markup_func=kb.get_settings_menu,
    requires_date=False
)

edit_factory.register_type(
    'update_hourly_rate', rq.update_hourly_rate,
    'Введите сколько вам платят за час',
    'Ваша часовая ставка в размере {amount} ₽ успешно сохранена!',
    success_reply_markup_func=kb.get_settings_menu,
    requires_date=False
)