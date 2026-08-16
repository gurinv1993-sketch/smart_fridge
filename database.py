from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from typing import Annotated
from fastapi import Depends

# Указываем, что база данных будет храниться в файле smart_fridge.db прямо в папке проекта
DATABASE_URL = "sqlite+aiosqlite:///./smart_fridge.db"

# Создаем асинхронный движок (engine) для работы с файлом БД
engine = create_async_engine(DATABASE_URL, echo=True) # echo=True покажет в консоли все SQL-запросы

# Создаем фабрику сессий — через неё мы будем сохранять рецепты
async_session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

class Model(DeclarativeBase):
    pass

# Наша зависимость (Ассистент), откроет сессию и вернется закрыть после завершения yield в отличии от return
async def get_db():
    async with async_session() as session:
        yield session

# Создаем аннотацию для типа
# Аннотация говорит: "Это переменная типа AsyncSession,
# и чтобы её получить, нужно выполнить функцию get_db"
SessionDep = Annotated[AsyncSession, Depends(get_db)]