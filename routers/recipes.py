from fastapi import APIRouter
# Здесь будут эндпоинты для работы с базой данных рецептов (создать, получить, удалить)

# Создаем изолированный роутер для работы с данными рецептов (API)
router = APIRouter(prefix="/api/recipes", tags=["Recipes"])

