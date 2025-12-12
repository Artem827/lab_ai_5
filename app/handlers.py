import logging
from typing import Dict

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

import app.database.requests as rq
import app.keyboards as kb

router = Router()
log = logging.getLogger(__name__)

TYPE_LABELS: Dict[str, str] = {
    "gaming": "Ігри",
    "office": "Робота",
    "study": "Навчання",
}

BUDGET_LABELS: Dict[str, str] = {
    "low": "До 20 000 грн",
    "mid": "20 000 - 40 000 грн",
    "high": "Від 40 000 грн",
}

RECOMMENDATIONS: Dict[str, Dict[str, Dict[str, str]]] = {
    "gaming": {
        "low": {
            "title": "Lenovo IdeaPad Gaming 3",
            "price": "≈ 23 000 грн",
            "desc": "Ryzen 5 • RTX 3050 • 120 Гц — мінімум для комфортного ігрового досвіду.",
            "photo": "https://i.citrus.world/imgcache/size_800/uploads/shop/1/6/1699261049-opt.webp",
        },
        "mid": {
            "title": "ASUS TUF Gaming A15",
            "price": "≈ 32 000 грн",
            "desc": "Ryzen 7 • RTX 4060 • 144 Гц — баланс FPS та автономності.",
            "photo": "https://dlcdnwebimgs.asus.com/gain/7909b0a1-1457-4953-a9e7-41b2be78affa/",
        },
        "high": {
            "title": "Lenovo Legion Pro 5",
            "price": "≈ 50 000 грн",
            "desc": "Ryzen 7 • RTX 4070 • QHD 165 Гц — для кіберспорту й важких AAA.",
            "photo": "https://img.mta.ua/image/cache/data/foto/z108/10839/photos/Lenovo-83DF00APUS-14-Picture-01-600x600.jpg",
        },
    },
    "office": {
        "low": {
            "title": "HP 15s",
            "price": "≈ 18 000 грн",
            "desc": "Intel i5 • 16 ГБ • SSD — швидкий старт і робота з документами.",
            "photo": "https://defis.ua/image/cache/catalog/1/19/19438-xW.jpg",
        },
        "mid": {
            "title": "Dell Inspiron 14",
            "price": "≈ 28 000 грн",
            "desc": "Intel i7 • 16 ГБ • легкий корпус — для відряджень і офісу.",
            "photo": "https://content.rozetka.com.ua/goods/images/big/486512553.jpg",
        },
        "high": {
            "title": "Apple MacBook Air M2",
            "price": "≈ 52 000 грн",
            "desc": "M2 • безшумний • до 18 год автономності — ідеальний супутник у поїздках.",
            "photo": "https://yabloki.ua/media/cache/sylius_shop_product_original/0b/1b/macbook-air-13-apple-m2-256gb-midnight-2022-mly33-1.png.webp",
        },
    },
    "study": {
        "low": {
            "title": "Acer Aspire 5",
            "price": "≈ 17 000 грн",
            "desc": "Intel i5 • 16 ГБ — достатньо для навчальних проєктів та Zoom.",
            "photo": "https://i.imgur.com/N9DxTht.jpg",
        },
        "mid": {
            "title": "Lenovo IdeaPad Slim 5",
            "price": "≈ 25 000 грн",
            "desc": "Ryzen 5 • IPS екран — комфортне навчання і просте редагування фото/відео.",
            "photo": "https://i.moyo.ua/img/gallery/6275/82/2811866_middle.jpg",
        },
        "high": {
            "title": "Apple MacBook Pro 14 M3",
            "price": "≈ 65 000 грн",
            "desc": "M3 • якісний дисплей • автономність — вистачить на весь день занять.",
            "photo": "https://sm.pcmag.com/pcmag_uk/review/a/apple-macb/apple-macbook-pro-14-inch-2023-m3_99pf.jpg",
        },
    },
}

HELP_TEXT = (
    "ℹ️ <b>Допомога</b>\n\n"
    "Доступні команди:\n"
    "/start — запустити бота та показати меню\n"
    "/help або /info — опис можливостей\n"
    "Кнопки меню: підбір ноутбука, профіль/баланс, контакти.\n\n"
    "Порада: почніть з кнопки «💻 Підбір ноутбука» і дотримуйтеся підказок."
)

CONTACT_TEXT = (
    "📞 <b>Контакти</b>\n"
    "Email: support@laptopbot.example\n"
    "Telegram: @laptop_bot_support\n"
    "Графік: Пн-Пт 10:00–18:00 (EET)"
)


# Машина станів для підбору
class LaptopSelection(StatesGroup):
    laptop_type = State()
    budget = State()


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await rq.set_user(message.from_user.id)  # Реєстрація в БД
    log.info("User %s started bot", message.from_user.id)
    await message.answer(
        f"Вітаю, {message.from_user.first_name}! Оберіть дію нижче.",
        reply_markup=kb.main,
    )


@router.message(Command("help"))
@router.message(Command("info"))
async def get_help(message: Message) -> None:
    await message.answer(HELP_TEXT)


# --- Логіка підбору (Завдання 1) ---
@router.message(F.text == "💻 Підбір ноутбука")
async def start_selection(message: Message, state: FSMContext) -> None:
    await state.set_state(LaptopSelection.laptop_type)
    await message.answer("Для чого вам ноутбук?", reply_markup=kb.type_choice)


@router.callback_query(LaptopSelection.laptop_type, F.data.startswith("type_"))
async def set_type(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    selected_type = callback.data.split("_", maxsplit=1)[1]  # gaming, office, study
    await state.update_data(laptop_type=selected_type)
    await state.set_state(LaptopSelection.budget)
    await callback.message.edit_text("Який бюджет?", reply_markup=kb.budget_choice)


@router.callback_query(LaptopSelection.budget, F.data.startswith("budget_"))
async def set_budget(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    data = await state.get_data()
    laptop_type = data.get("laptop_type")
    budget_key = callback.data.split("_", maxsplit=1)[1]

    if not laptop_type or laptop_type not in RECOMMENDATIONS:
        await callback.message.answer("Сталася помилка з вибором типу. Почніть заново: «💻 Підбір ноутбука».")
        await state.clear()
        return

    recommendation = RECOMMENDATIONS.get(laptop_type, {}).get(budget_key)
    if not recommendation:
        await callback.message.answer("Немає рекомендації для цього бюджету. Спробуйте іншу опцію.")
        return

    caption = (
        "🔎 <b>Ваша рекомендація</b>\n\n"
        f"Тип: {TYPE_LABELS.get(laptop_type)}\n"
        f"Бюджет: {BUDGET_LABELS.get(budget_key)}\n\n"
        f"{recommendation['title']}\n"
        f"{recommendation['desc']}\n"
        f"Ціна: {recommendation['price']}"
    )

    await callback.message.edit_text("Готую рекомендацію…")
    await callback.message.answer_photo(photo=recommendation["photo"], caption=caption)
    await state.clear()


#  Логіка профілю та балансу (Завдання 2) 
@router.message(F.text == "👤 Профіль/Баланс")
@router.message(Command("balance"))
async def profile(message: Message) -> None:
    await rq.set_user(message.from_user.id)
    balance = await rq.get_balance(message.from_user.id)
    await message.answer(
        f"🆔 ID: {message.from_user.id}\n💰 Баланс: {balance} грн",
        reply_markup=kb.topup,
    )


@router.callback_query(F.data == "add_100")
async def mock_payment(callback: CallbackQuery) -> None:
    new_balance = await rq.add_balance(callback.from_user.id, 100)
    await callback.answer("Рахунок поповнено на 100 грн!", show_alert=True)

    await callback.message.edit_text(
        f"🆔 ID: {callback.from_user.id}\n💰 Баланс: {new_balance} грн",
        reply_markup=kb.topup,
    )


@router.message(F.text == "📞 Контакти")
async def contacts(message: Message) -> None:
    await message.answer(CONTACT_TEXT)