import os
from datetime import date
from sqlalchemy import Integer, BigInteger, String,  Numeric, ForeignKey, DATE, Column
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncAttrs
from dotenv import load_dotenv


load_dotenv()

engine = create_async_engine(url=os.getenv("DB_URL"),
                             echo=True)

async_session = async_sessionmaker(engine)


class Base(AsyncAttrs, DeclarativeBase):
    pass


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id = mapped_column(BigInteger)
    name: Mapped[str] = mapped_column(String(25), nullable=True)
    rest_name: Mapped[str] = mapped_column(String(25), nullable=True)
    hourly_rate: Mapped[float] = mapped_column(Numeric(10, 2), default=0.0)
    sale_percentage: Mapped[float] = mapped_column(Numeric(10, 5), default=0.0)

    incomes = relationship("Income", back_populates="user", cascade="all, delete-orphan")


class Income(Base):
    __tablename__ = 'incomes'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id = mapped_column(BigInteger, ForeignKey('users.id', ondelete="CASCADE"))
    income_date: Mapped[date] = mapped_column(DATE, default=date.today())
    hours_worked: Mapped[float] = mapped_column(Numeric(4, 2), default=0.0)
    hours_salary: Mapped[float] = mapped_column(Numeric(10, 2), default=0.0)
    sales_income: Mapped[float] = mapped_column(Numeric(10, 2), default=0.0)
    sales_amount: Mapped[float] = mapped_column(Numeric(10, 2), default=0.0)
    tips: Mapped[float] = mapped_column(Numeric(10, 2), default=0.0)
    another_incomes: Mapped[float] = mapped_column(Numeric(10, 2), default=0.0)
    deductions: Mapped[float] = mapped_column(Numeric(10, 2), default=0.0)
    total_income: Mapped[float] = mapped_column(Numeric(20, 2), default=0.0)

    user = relationship("User", back_populates='incomes')


async def init_models():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)