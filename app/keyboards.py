from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

# Головне меню
main = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="💻 Підбір ноутбука")],
        [KeyboardButton(text="👤 Профіль/Баланс")],
        [KeyboardButton(text="📞 Контакти")],
    ],
    resize_keyboard=True,
    input_field_placeholder="Виберіть дію...",
)

# Меню підбору (Тип ноутбука)
type_choice = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🎮 Ігри", callback_data="type_gaming")],
        [InlineKeyboardButton(text="💼 Робота", callback_data="type_office")],
        [InlineKeyboardButton(text="📚 Навчання", callback_data="type_study")],
    ]
)

# Меню бюджету
budget_choice = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="До 20 000 грн", callback_data="budget_low")],
        [
            InlineKeyboardButton(
                text="20 000 - 40 000 грн", callback_data="budget_mid"
            )
        ],
        [InlineKeyboardButton(text="Від 40 000 грн", callback_data="budget_high")],
    ]
)

# Кнопка поповнення (Завдання 2)
topup = InlineKeyboardMarkup(
    inline_keyboard=[[InlineKeyboardButton(text="Поповнити на 100 грн", callback_data="add_100")]]
)