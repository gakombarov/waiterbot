from datetime import date, datetime
from decimal import Decimal
from app.database.models import async_session, User, Income
from sqlalchemy import select, update, func


async def get_or_create_user(tg_id):
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))

        if not user:
            session.add(User(tg_id=tg_id))
            await session.commit()
        return user
    

async def register_user(tg_id, name, rest_name, hourly_rate, sale_percentage):
    async with async_session() as session:
        await session.execute(
            update(User)
            .where(User.tg_id == tg_id)
            .values(
                name=name,
                rest_name=rest_name,
                hourly_rate=hourly_rate,
                sale_percentage=sale_percentage
            )
        )
        await session.commit()


async def update_user_field(tg_id, field_name, value):
    if isinstance(value, (int, float)):
        value = Decimal(str(value))
    elif isinstance(value, str):
        value = str(value)

    user = await get_or_create_user(tg_id)
    if not user:
        return False
    
    async with async_session() as session:
        result = await session.execute(
            update(User)
            .where(User.tg_id == tg_id)
            .values(**{field_name: value})
        )
        await session.commit()
        return result.rowcount


async def update_sale_percentage(tg_id, sale_percentage):
    return await update_user_field(tg_id, 'sale_percentage', sale_percentage)
    

async def update_hourly_rate(tg_id, hourly_rate):
    return await update_user_field(tg_id, 'hourly_rate', hourly_rate)
      

async def update_rest_name(tg_id, rest_name):
    return await update_user_field(tg_id, 'rest_name', rest_name)


async def get_or_create_income(tg_id, date_str=None):
    if date_str:
        income_date = datetime.strptime(date_str, "%d.%m.%Y").date()
    else:
        income_date = date.today()

    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))

        if not user:
            return False
        
        income = await session.scalar(select(Income).where(Income.user_id == user.id, Income.income_date == income_date))

        if not income:
            income = Income(
                user_id=user.id,
                income_date=income_date,
                hours_worked=0,
                hours_salary=0,
                sales_income=0,
                sales_amount=0,
                tips=0,
                another_incomes=0,
                deductions=0,
                total_income=0
            )
            session.add(income)
            await session.commit()
            await session.refresh(income)

    return income

async def calculate_total_income(tg_id, date_str=None):
    income = await get_or_create_income(tg_id, date_str)
    if not income:
        return None
    
    total = (
        income.hours_salary +
        income.sales_income +
        income.tips +
        income.another_incomes -
        income.deductions
    )

    async with async_session() as session:
        income.total_income = total
        session.add(income)
        await session.commit()

    return total


async def update_income_field(tg_id, field_name, amount, date_str=None):
    if isinstance(amount, (int, float)):
        amount = Decimal(str(amount))

    if date_str:
        try:
            income_date = datetime.strptime(date_str, "%d.%m.%Y").date()
        except ValueError:
            income_date = date.today()
    else:
        income_date = date.today()
    
    income = await get_or_create_income(tg_id, date_str)
    if not income:
        return False

    async with async_session() as session:
        setattr(income, field_name, amount)

        if field_name == 'sales_amount':
            user = await get_or_create_user(tg_id)
            income.sales_income = (user.sale_percentage / 100) * amount
        
        elif field_name == 'hours_worked':
            user = await get_or_create_user(tg_id)
            income.hours_salary = user.hourly_rate * amount
        
        session.add(income)
        await session.commit()
    
    await calculate_total_income(tg_id, date_str)
    return True


async def get_income_by_date(tg_id, date_start, date_end=None):

    if date_end is None:
        income_date = datetime.strptime(date_start, "%d.%m.%Y").date()
        
        async with async_session() as session:
            user = await session.scalar(select(User).where(User.tg_id == tg_id))
            if not user:
                return None
                
            income = await session.scalar(
                select(Income).where(
                    Income.user_id == user.id,
                    Income.income_date == income_date
                )
            )

            return income
            
    else:
        date_start = datetime.strptime(date_start, "%d.%m.%Y").date()
        date_end = datetime.strptime(date_end, "%d.%m.%Y").date()

        async with async_session() as session:
            user = await session.scalar(select(User).where(User.tg_id == tg_id))
            if not user:
                return None
            income = await session.execute(
                select(
                    func.sum(Income.sales_amount).label("sales_amount"),
                    func.sum(Income.sales_income).label("sales_income"),
                    func.sum(Income.hours_worked).label("hours_worked"),
                    func.sum(Income.hours_salary).label("hours_salary"),
                    func.sum(Income.tips).label("tips"),
                    func.sum(Income.another_incomes).label("another_incomes"),
                    func.sum(Income.deductions).label("deductions"),
                    func.sum(
                        Income.sales_income + 
                        Income.hours_salary + 
                        Income.tips + 
                        Income.another_incomes - 
                        Income.deductions
                    ).label("total_income")
                ).where(
                    Income.user_id == user.id,
                    Income.income_date.between(date_start, date_end)
                )
            )

            return income.mappings().first()
            

async def update_tips(tg_id, tips_amount, date_str=None):
    return await update_income_field(tg_id, 'tips', tips_amount, date_str)

async def update_sales(tg_id, sales_amount, date_str=None):
    return await update_income_field(tg_id, 'sales_amount', sales_amount, date_str)

async def update_worked_hours(tg_id, worked_hours, date_str=None):
    return await update_income_field(tg_id, 'hours_worked', worked_hours, date_str)

async def update_another_income(tg_id, another_amount, date_str=None):
    return await update_income_field(tg_id, 'another_incomes', another_amount, date_str)

async def update_penalties(tg_id, penalties, date_str=None):
    return await update_income_field(tg_id, 'deductions', penalties, date_str)