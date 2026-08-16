import asyncio
from database import engine, Model, async_session
from models import UserFridge, User


async def generation_for_testing():
    print("Наполняем базу тестовым пользователем и тестовым холодильником")
    async with engine.begin() as conn:
        await conn.run_sync(Model.metadata.create_all)

    async with async_session() as db:
        test_fridge = UserFridge(products = ["картофель", "лук", "куриное филе"])
        db.add(test_fridge)
        await db.flush() # записи еще нет, но мы резервивуем под ее id в базе

        test_user = User(username="Тест", fridge_id=test_fridge.id)
        db.add(test_user)
        await db.commit()

    print(f"Успех! Создан пользователь с именем {test_user.username} и id = 1")
    print(f"В его холодильник добавлены продукты: {test_fridge.products}")

if __name__ == "__main__":
    asyncio.run(generation_for_testing())