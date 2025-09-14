from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
import app.database.requests as rq
import app.keyboards as kb
from typing import Callable, Awaitable, Dict, Optional

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from typing import Callable, Awaitable, Dict, Optional
import app.keyboards as kb
import app.database.requests as rq

class HandlerFactory:
    def __init__(self, router: Router):
        self.router = router
        self.handlers: Dict[str, Dict] = {}

    def register_type(
        self,
        name: str,
        db_func: Callable[[int, float, str], Awaitable],
        promt: str,
        success_message: str,
        success_message_func: Optional[Callable[[float, str, int], Awaitable[str]]] = None,
        success_reply_markup_func: Optional[Callable] = None,
        requires_date: bool = True
    ):
        if success_reply_markup_func is None:
            success_reply_markup_func = kb.get_income_menu
            
        self.handlers[name] = {
            'db_func': db_func,
            'promt': promt,
            'success_message': success_message,
            'success_message_func': success_message_func,
            'success_reply_markup_func': success_reply_markup_func,
            'requires_date': requires_date
        }

        self._create_handlers_for_type(name)

    def _create_handlers_for_type(self, handler_name: str):
        @self.router.callback_query(F.data == handler_name)
        async def menu_handler(callback: CallbackQuery, state: FSMContext):
            config = self.handlers[handler_name]
            
            if config['requires_date']:
                data = await state.get_data()
                if 'income_date' not in data:
                    await callback.answer("❌ Сначала выберите дату!")
                    return
            
            await callback.answer()
            await callback.message.answer(config['promt'])
            await state.set_state(handler_name)

        @self.router.message(StateFilter(handler_name))
        async def input_handler(message: Message, state: FSMContext):
            try:
                amount = float(message.text.replace(',', '.'))
                if amount < 0:
                    await message.answer("❌ Сумма не может быть отрицательной")
                    return
            except ValueError:
                await message.answer("❌ Введите числовое значение")
                return
            
            await state.update_data({handler_name: amount})
            await message.answer(
                f"Вы ввели: {amount}\nПодтверждаете?",
                reply_markup=kb.get_confirm_keyboard()
            )
            await state.set_state(f'confirm_{handler_name}')
        
        @self.router.callback_query(StateFilter(f'confirm_{handler_name}'), F.data.in_(['yes', 'no', 'back_income_menu']))
        async def confirm_handler(callback: CallbackQuery, state: FSMContext):
            await callback.answer()
            
            if callback.data == 'yes':
                data = await state.get_data()
                amount = data[handler_name]
                config = self.handlers[handler_name]
                
                if config['requires_date']:
                    date_str = data['income_date']
                    result = await config['db_func'](callback.from_user.id, amount, date_str)
                else:
                    result = await config['db_func'](callback.from_user.id, amount)
                
                if result:
                    if config.get('success_message_func'):
                        if config['requires_date']:
                            message = await config['success_message_func'](amount, data['income_date'], callback.from_user.id)
                        else:
                            message = await config['success_message_func'](amount, None, callback.from_user.id)
                    else:
                        message = config['success_message'].format(amount=amount)
                    
                    reply_markup = config['success_reply_markup_func']() 
                    await callback.message.answer(message, reply_markup=reply_markup)
                else:
                    await callback.message.answer("❌ Ошибка при сохранении")
                await state.set_state(None)
            
            elif callback.data == 'no':
                await callback.message.answer(f"Введите {handler_name} заново")
                await state.set_state(handler_name)
            
            elif callback.data == 'back_income_menu':
                await callback.message.edit_text('Что будем вводить?', reply_markup=kb.get_income_menu())
                await state.set_state(None)