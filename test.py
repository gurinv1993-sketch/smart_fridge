import asyncio
import json
from sqlalchemy import insert, select
from database import engine, Model, async_session
from models import UserFridge, User, Ingredient

async def generation_for_testing():
    if False: # функция деактивирована так как уже сработала 1 раз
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

async def generation_table_ingredient():
    if False: # функция активирована так как еще не сработала
        with open("ingredients_seed.json", "r", encoding="utf-8") as file:
            temp_data = json.load(file)

        async with async_session() as db:
            await db.execute(insert(Ingredient), [{"name": s} for s in temp_data])
            await db.commit()

            check_data = select(Ingredient).where(Ingredient.id == 100)
            result = await db.execute(check_data)
            res = result.scalar_one_or_none()
        print(f"успех, данные внесены. Пример продукта из таблицы: {res.name}")

if __name__ == "__main__":
    if False:
        asyncio.run(generation_for_testing())
    if False:
        asyncio.run(generation_table_ingredient())