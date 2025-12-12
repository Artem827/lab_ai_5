import asyncio
from app.database.models import async_main, async_session, User

async def create_admin():
    await async_main()  # Створюємо таблиці
    
    async with async_session() as session:
        user = User(
            username="pavartem769@gmail.com",
            password="pavartem769@gmail.com",  # Замініть на свій пароль
            balance=0
        )
        session.add(user)
        await session.commit()
        print(f"✅ Користувач створений з ID: {user.id}")

if __name__ == "__main__":
    asyncio.run(create_admin())