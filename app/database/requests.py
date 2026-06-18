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
            user = await session.scalar(select(User).where(User.tg_id == tg_id))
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

        income = await session.scalar(
            select(Income).where(
                Income.user_id == user.id,
                Income.income_date == income_date
            )
        )

        if not income:
            income = Income(
                user_id=user.id,
                income_date=income_date,
                hours_worked=0,
                sales_amount=0,
                tips=0,
                another_incomes=0,
                deductions=0,
                applied_hourly_rate=user.hourly_rate,
                applied_sale_percentage=user.sale_percentage
            )
            session.add(income)
            await session.commit()
            await session.refresh(income)

    return income

async def update_income_field(tg_id, field_name, amount, date_str=None):
    if isinstance(amount, (int, float)):
        amount = Decimal(str(amount))

    income = await get_or_create_income(tg_id, date_str)
    if not income:
        return False

    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))

        if not user:
            return False

        update_data = {field_name: amount}

        if income.applied_hourly_rate == 0 and user.hourly_rate > 0:
            update_data['applied_hourly_rate'] = user.hourly_rate

        if income.applied_sale_percentage == 0 and user.sale_percentage > 0:
            update_data['applied_sale_percentage'] = user.sale_percentage
        if getattr(income, 'applied_hourly_rate', 0) == 0 and user.hourly_rate > 0:
            update_data['applied_hourly_rate'] = user.hourly_rate
        if getattr(income, 'applied_sale_percentage', 0) == 0 and user.sale_percentage > 0:
            update_data['applied_sale_percentage'] = user.sale_percentage

        await session.execute(
            update(Income)
            .where(Income.id == income.id)
            .values(**update_data)
        )
        await session.commit()

    return True

async def get_income_by_date(tg_id, date_start, date_end=None):
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))
        if not user:
            return None

        calc_sales_income = (Income.sales_amount * Income.applied_sale_percentage) / 100
        calc_hours_salary = Income.hours_worked * Income.applied_hourly_rate
        calc_total = calc_sales_income + calc_hours_salary + Income.tips + Income.another_incomes - Income.deductions

        if date_end is None:
            income_date = datetime.strptime(date_start, "%d.%m.%Y").date()
            query = select(
                Income.sales_amount,
                Income.hours_worked,
                Income.tips,
                Income.another_incomes,
                Income.deductions,
                calc_sales_income.label("sales_income"),
                calc_hours_salary.label("hours_salary"),
                calc_total.label("total_income")
            ).where(
                Income.user_id == user.id,
                Income.income_date == income_date
            )
        else:
            d_start = datetime.strptime(date_start, "%d.%m.%Y").date()
            d_end = datetime.strptime(date_end, "%d.%m.%Y").date()

            query = select(
                func.coalesce(func.sum(Income.sales_amount), 0).label("sales_amount"),
                func.coalesce(func.sum(Income.hours_worked), 0).label("hours_worked"),
                func.coalesce(func.sum(Income.tips), 0).label("tips"),
                func.coalesce(func.sum(Income.another_incomes), 0).label("another_incomes"),
                func.coalesce(func.sum(Income.deductions), 0).label("deductions"),
                func.coalesce(func.sum(calc_sales_income), 0).label("sales_income"),
                func.coalesce(func.sum(calc_hours_salary), 0).label("hours_salary"),
                func.coalesce(func.sum(calc_total), 0).label("total_income")
            ).where(
                Income.user_id == user.id,
                Income.income_date.between(d_start, d_end)
            )

        result = await session.execute(query)
        return result.first()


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