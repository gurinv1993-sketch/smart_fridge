from fastapi import APIRouter
# Здесь будут эндпоинты возвращающие страницы сайта
router = APIRouter()

@router.get("/")
async def home():
    return {"message": "Добро пожаловать на страницу вашего умного холодильника"}