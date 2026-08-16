import os
import asyncio
import json
import httpx
from dotenv import load_dotenv

# Подключаем наши «формочки» для проверки ответа ИИ
from schemas import RecipeResponseSchema

# 1. Автоматически загружаем ключи из файла .env в память программы
load_dotenv()
API_KEY = os.getenv("YANDEX_API_KEY")
FOLDER_ID = os.getenv("YANDEX_FOLDER_ID")


async def generate_recipe_with_gpt(user_products: list[str], meal_type: str = "полезная") -> RecipeResponseSchema | None:
    """
    Асинхронная функция, которая обращается к YandexGPT 4 Pro
    и просит придумать структурированный рецепт на основе ингредиента.
    """
    url = "https://ai.api.cloud.yandex.net/v1/chat/completions"

    # ИСПРАВЛЕНИЕ 1: Передаем Folder ID в специальном заголовке OpenAI-Project
    headers = {
        "Authorization": f"Api-Key {API_KEY}",
        "OpenAI-Project": f"{FOLDER_ID}",
        "Content-Type": "application/json"  # Сообщает Яндексу, что наше тело запроса будет в формате JSON
    }

    # Яндекс не знает Python. Метод превращает структуру класса-схемы в универсальный текстовый JSON.
    json_schema = RecipeResponseSchema.model_json_schema()
    user_products_string = ", ".join(user_products)
    # Составляем тело запроса
    payload = {
        "model": f"gpt://{FOLDER_ID}/yandexgpt/latest",
        "messages": [
            {
                "role": "system",
                "content": "Ты профессиональный шеф-повар. Генерируй кулинарные рецепты строго по указанной схеме. Не пиши вступлений."
            },
            {
                "role": "user",
                "content": (
                    f"Придумай рецепт блюда. Категория блюда: {meal_type} еда.\n"
                    f"Вот список продуктов, которые есть у пользователя: {user_products_string}.\n"
                    "ПРАВИЛА ГЕНЕРАЦИИ:\n"
                    "1. Максимально опирайся именно на продукты пользователя, "
                    "но ты не обязан использовать ВСЕ продукты из списка - выбери из них только те, "
                    "которые логически сочетаются и подходят для хорошего блюда.\n"
                    "2. Если для полноценного рецепта не хватает важных базовых ингредиентов "
                    "(например: соль, масло, вода, специи или сопутствующий продукт), "
                    "ты МОЖЕШЬ самостоятельно добавить их в рецепт")
            }
        ],
        "temperature": 0.3,
        "max_tokens": 2000,
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "recipe_schema",
                "schema": json_schema
            }
        }
    }

    # Открываем асинхронный клиент для сетевого запроса
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            # Делаем асинхронный POST-запрос к серверу Яндекса
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()  # Если Яндекс вернет ошибку, код пойдет в блок except

            result = response.json()

            # ИСПРАВЛЕНИЕ 2: Читаем текст из объекта choices (без)
            raw_text = result["choices"][0]["message"]["content"]

            # Очищаем текст от возможных '```json' оберток, которые ИИ иногда добавляет от себя
            clean_json = raw_text.strip().removeprefix("```json").removesuffix("```").strip()

            # Парсим очищенную строку в Python-словарь
            recipe_dict = json.loads(clean_json)

            # Заставляем Pydantic проверить, все ли поля на месте и правильных ли они типов.
            validated_recipe = RecipeResponseSchema(**recipe_dict)
            return validated_recipe

        except Exception as e:
            print(f"[ОШИБКА] Не удалось сгенерировать рецепт для '{ingredient}': {e}")
            if 'response' in locals():
                print(f"Ответ сервера: {response.text}")
            return None


async def main():
    print("=== ЗАПУСК ТЕСТОВОГО КОНВЕЙЕРА ===")

    # Берем один тестовый продукт
    test_ingredient = "куриное филе"
    print(f"[ИИ] Отправляем запрос к YandexGPT для ингредиента: {test_ingredient}...")

    # Вызываем нашу асинхронную функцию через await
    recipe = await generate_recipe_with_gpt(test_ingredient)

    if recipe:
        print("\n[УСПЕХ] Нейросеть прислала валидный рецепт!")
        print(f"Название блюда: {recipe.title}")
        print(f"Время приготовления: {recipe.cooking_time} мин.")
        print(f"Способы приготовления: {recipe.cooking_methods}")
        print(f"Количество ингредиентов: {len(recipe.ingredients)}")
        print(f"Инструкция (Шаг 1): {recipe.instructions[0] if recipe.instructions else 'Нет шагов'}")
    else:
        print("\n[ПРОВАЛ] Рецепт не был создан. Проверьте ошибки выше.")


if __name__ == "__main__":
    asyncio.run(main())