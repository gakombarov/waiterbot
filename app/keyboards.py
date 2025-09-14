from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton


async def client_name(name):
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=name)]],
                               resize_keyboard=True,
                               input_field_placeholder='Введите ваше имя или оставьте такое же.')


async def rest_name():
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text='Какое-то заведение')]],
                               resize_keyboard=True,
                               input_field_placeholder='Введите название вашего заведения.')


def get_main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='💰 Ввести доход', callback_data='income'), InlineKeyboardButton(text='📈Статитстика', callback_data='stats')],
        [InlineKeyboardButton(text='⚙️ Редактировать', callback_data='edit')]
    ], resize_keyboard=True, input_field_placeholder='Выберите пункт меню.')


def get_income_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='💲 Продажи', callback_data='sales'), 
         InlineKeyboardButton(text='⏱️ Часы работы', callback_data='worked_hours'), 
         InlineKeyboardButton(text='🪙 Чаевые', callback_data='tips')],
        [InlineKeyboardButton(text='💸 Другой доход', callback_data='another_income'), 
         InlineKeyboardButton(text='🚩 Выплаты', callback_data='penalties')],
        [InlineKeyboardButton(text='✅ Подтвердить', callback_data='confirm_income')],
        [InlineKeyboardButton(text='🔙 Назад', callback_data='back_main_menu')]
    ], resize_keyboard=True)


def get_settings_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='% Процент с продаж', callback_data='update_sale_percentage'), InlineKeyboardButton(text='⏳ Часовая ставка', callback_data='update_hourly_rate'), InlineKeyboardButton(text='🍽️ Название заведения', callback_data='update_rest_name')],
        [InlineKeyboardButton(text='🔙 Назад', callback_data='back_main_menu')]
    ], resize_keyboard=True)


def get_confirm_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='✅ Да', callback_data='yes'), InlineKeyboardButton(text='❌ Нет', callback_data='no')],
        [InlineKeyboardButton(text='🔙 Назад', callback_data='back_income_menu')]
    ], resize_keyboard=True, input_field_placeholder='Подтвердите изменения')


def get_date_choise_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Сегодня", callback_data='today')],
        [InlineKeyboardButton(text="Другая дата", callback_data='other_date')],
        [InlineKeyboardButton(text="🔙 Назад", callback_data='back_main_menu')]
    ])

def get_date_confirmation_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='✅ Подтвердить', callback_data='confirm_income')],
        [InlineKeyboardButton(text='📅 Изменить дату', callback_data='change_date')],
        [InlineKeyboardButton(text='🔙 Назад', callback_data='back_income_menu')]
    ])

def cancel_button():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='🔙 Назад', callback_data='back_main_menu')]
    ]) 