from sqlalchemy import select

from app.database.models import User, async_session


async def set_user(tg_id: int) -> None:
    """Створюємо запис користувача при першому зверненні."""
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))
        if not user:
            session.add(User(tg_id=tg_id))
            await session.commit()


async def get_balance(tg_id: int) -> int:
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))
        return user.balance if user else 0


async def add_balance(tg_id: int, amount: int) -> int:
    """Поповнення балансу користувача (імітація оплати)."""
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))
        if not user:
            user = User(tg_id=tg_id, balance=0)
            session.add(user)
            await session.flush()

        user.balance += amount
        await session.commit()
        return user.balance