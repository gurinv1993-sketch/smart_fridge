from contextlib import asynccontextmanager
import uvicorn
from fastapi import FastAPI
from routers.pages import router as pages_router
from routers.recipes import router as recipes_router
from models import RecipeIngredient, RecipeCookingMethod, Recipe, Ingredient, CookingMethod
from database import engine, Model

# Специальная функция жизни приложения, автоматически создаст таблицы, если файла smart_fridge.db еще нет
@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- КОД ПРИ СТАРТЕ ---
    # Импортируем СТРОГО здесь, локально
    from database import Model
    import models  # Нам нужно, чтобы Python прочитал этот файл и зарегистрировал таблицы
    # Мы обращаемся к движку и просим создать все таблицы
    async with engine.begin() as conn:
        await conn.run_sync(Model.metadata.create_all)
    print("База данных готова к работе")
    yield  # Разделяет старт и выключение


app = FastAPI(lifespan=lifespan, title="Умный холодильник", version="0.0.1", description="Приложение для подбора блюд к продуктам пользователя")

app.include_router(pages_router)
app.include_router(recipes_router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
