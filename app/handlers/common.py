from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command, StateFilter
from aiogram.fsm.context import FSMContext

from app.database.requests import get_or_create_user, register_user
import app.keyboards as kb


common = Router()


@common.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    is_user = await get_or_create_user(message.from_user.id)
    if not is_user: 
        await message.answer('Привет! Я помогу тебе вести учет дохода официанта!\nДавай пройдем небольшую регистрацию.\nВведите ваше имя.',
                             reply_markup=await kb.client_name(message.from_user.first_name))
        await state.set_state('reg_name')
    else:
        await message.answer('Добро пожаловать в главное меню!\nОзнакомьтесь с меню ниже и выберете нужный вам пункт.\nДля получения информации введите \\help ',
                             reply_markup=kb.get_main_menu())
        

@common.message(StateFilter('reg_name'))
async def get_reg_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer('Введите название заведения в котором вы работаете', reply_markup=await kb.rest_name())
    await state.set_state('rest_name')


@common.message(StateFilter('rest_name'))
async def get_rest_name(message: Message, state: FSMContext):
    await state.update_data(rest_name=message.text)
    await message.answer('Введите часовую ставку или 0')
    await state.set_state('hourly_rate')

@common.message(StateFilter('hourly_rate'))
async def get_hourly_rate(message: Message, state: FSMContext):
    try:
        hourly_rate = float(message.text)
        if hourly_rate < 0:
            raise ValueError
        await state.update_data(hourly_rate=hourly_rate)
        await message.answer('Введите процент с продаж (например, 4.5 для 3)')
        await state.set_state('sale_percentage')
    except ValueError:
        await message.answer('Пожалуйста, введите корректное число для часовой ставки (больше 0)')

@common.message(StateFilter('sale_percentage'))
async def get_sale_percentage(message: Message, state: FSMContext):
    try:
        sale_percentage = float(message.text)
        if sale_percentage < 0:
            raise ValueError
        await state.update_data(sale_percentage=sale_percentage)
        
        data = await state.get_data()
        await register_user(
            message.from_user.id,
            data['name'], 
            data['rest_name'],
            data['hourly_rate'],
            data['sale_percentage']
        )
        
        await message.answer('Пользователь успешно зарегистрирован.\nДобро пожаловать в главное меню!',
                             reply_markup=kb.get_main_menu())
        await state.clear()
    except ValueError:
        await message.answer('Пожалуйста, введите корректное число для процента с продаж (неотрицательное число)')


@common.message(Command('help'))
async def cmd_help(message: Message):
    await message.answer('...')