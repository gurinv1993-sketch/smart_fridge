from sqlalchemy import String, Integer, Float, Text, ForeignKey
from sqlalchemy.dialects.mssql import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List
from database import Model

# 1. Связующая таблица: Рецепты <-> Продукты (сколько грамм какого продукта нужно). Связь многие ко многим через вн.ключи
class RecipeIngredient(Model):
    __tablename__ = "recipe_ingredients"

    recipe_id: Mapped[int] = mapped_column(ForeignKey("recipes.id", ondelete="CASCADE"), primary_key=True)
    ingredient_id: Mapped[int] = mapped_column(ForeignKey("ingredients.id", ondelete="CASCADE"), primary_key=True)
    amount: Mapped[float] = mapped_column(Float)
    unit: Mapped[str] = mapped_column(String(50))  # г, мл, шт

# 2. Связующая таблица: Рецепты <-> Способы приготовления
class RecipeCookingMethod(Model):
    __tablename__ = "recipe_cooking_methods"

    recipe_id: Mapped[int] = mapped_column(ForeignKey("recipes.id", ondelete="CASCADE"), primary_key=True)
    cooking_method_id: Mapped[int] = mapped_column(ForeignKey("cooking_methods.id", ondelete="CASCADE"), primary_key=True)

# 3. Таблица Рецептов
class Recipe(Model):
    __tablename__ = "recipes"

    # id создает сама БД автоматически
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255))
    cooking_time: Mapped[int] = mapped_column(Integer)
    instructions: Mapped[str] = mapped_column(Text)
    meal_type: Mapped[str] = mapped_column(String(50), default="полезная")

    # картинки изначально может не быть, ставим nullable=True
    image_url: Mapped[str | None] = mapped_column(String(512), nullable=True)

    # связи Many-to-Many связываются в одну строчку через secondary
    ingredients: Mapped[List["Ingredient"]] = relationship(
        secondary="recipe_ingredients", back_populates="recipes"
    )
    cooking_methods: Mapped[List["CookingMethod"]] = relationship(
        secondary="recipe_cooking_methods", back_populates="recipes"
    )

''' 4. Таблица Продуктов связана с таблицей рецептов, но будет играть и самостоятельную роль - 
 надо чтобы названия продуктов и введенных пользователем и выданых нейронкой совпадали и в этой таблице 
 будет изначальный список продуктов на который нейронка и пользователь будут опираться'''
class Ingredient(Model):
    __tablename__ = "ingredients"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), unique=True)

    recipes: Mapped[list["Recipe"]] = relationship(
        secondary="recipe_ingredients", back_populates="ingredients"
    )
    fridge: Mapped[List["UserFridge"]] = relationship(secondary="fridge_ingredients", back_populates="products")

# 5. Таблица Способов приготовления (варка, жарка...)
class CookingMethod(Model):
    __tablename__ = "cooking_methods"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)

    recipes: Mapped[List["Recipe"]] = relationship(
        secondary="recipe_cooking_methods", back_populates="cooking_methods"
    )
# поля с relationship не настоящие, это скорее аналог join в sql.
class User(Model):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(255))
    fridge_id: Mapped[int] = mapped_column(ForeignKey("user_fridges.id"), nullable=True)
    fridge: Mapped["UserFridge | None"] = relationship(back_populates="user")

''' в описании связи через relationship указан тип данных - список с пользователями; 
у одного холодильника может быть несколько пользователей (семья)'''
class UserFridge(Model):
    __tablename__ = "user_fridges"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    products: Mapped[List["Ingredient"]] = relationship(secondary="fridge_ingredients", back_populates="fridge")
    user: Mapped[List["User"]] = relationship(back_populates="fridge")

# связующая таблица для холодильника и продуктов
class FridgeIngredients(Model):
    __tablename__ = "fridge_ingredients"
    ingredient_id: Mapped[int] = mapped_column(ForeignKey("ingredients.id", ondelete="CASCADE"), primary_key=True)
    user_fridge_id: Mapped[int] = mapped_column(ForeignKey("user_fridges.id", ondelete="CASCADE"), primary_key=True)

