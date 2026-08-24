from pydantic import BaseModel, Field
from typing import List

# 1. Описываем, как должен выглядеть один ингредиент в рецепте ИИ
class IngredientSchema(BaseModel):
    name: str    # Название (например: "Куриное филе")
    amount: float # Количество (например: 200.0)
    unit: str    # Единица измерения (например: "г")

# 2. Описываем структуру всего ответа, который требуем от нейросети яндекса
class RecipeResponseSchema(BaseModel):
    title: str                        # Название блюда
    cooking_time: int                 # Время готовки в минутах
    cooking_methods: List[str]        # Способы (например: ["Жарка", "Запекание"])
    ingredients: List[IngredientSchema] # Список продуктов (использует схему выше)
    instructions: List[str]           # Пошаговые шаги приготовления










