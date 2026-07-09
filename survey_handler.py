from aiogram import Router, F, Bot
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
)
from config import CHAT_ID
import stats
import re

# Импортируем текст и кнопку из start.py
from start import WELCOME_TEXT, kb_start

router = Router()


# --- СОСТОЯНИЯ (FSM) ---
class SurveyStates(StatesGroup):
    intro = State()
    origin = State()
    status = State()
    country = State()
    scope = State()
    phone = State()


# Словари для красивого вывода в заявку
ORIGINS = {"origin_rf": "Россия", "origin_kz": "СНГ (Казахстан)", "origin_kg": "СНГ (Киргизия)",
           "origin_rb": "СНГ (Беларусь)", "origin_other": "Другая страна"}
STATUSES = {"status_visa": "Виза (Digital Nomad)", "status_vnzh": "ВНЖ / ПМЖ", "status_citizen": "Гражданство"}
SCOPES = {
    "scope_law_only": "Только документы",
    "scope_banking": "Документы + Банковский счет",
    "scope_rent": "Документы + Аренда жилья",
    "scope_business": "Документы + Открытие бизнеса",
    "scope_vip": "Полный комплекс «Под ключ»"
}


# ==========================================
# ФУНКЦИЯ ОЧИСТКИ И ПРОВЕРКИ НОМЕРА
# ==========================================
def clean_and_validate_phone(text: str) -> str | None:
    """
    Очищает номер от всех символов кроме цифр.
    Возвращает строку с цифрами или None, если в тексте были буквы.
    """
    # Удаляем все разрешенные символы (пробелы, скобки, тире, плюс)
    cleaned = re.sub(r'[\s\-\+\(\)]', '', text)

    # Проверяем, остались ли только цифры
    if cleaned.isdigit():
        return cleaned
    else:
        return None  # Значит, были буквы или другие символы


# ==========================================
# ВХОД В ОПРОСНИК
# ==========================================
@router.callback_query(F.data == "start_survey")
async def process_start_button(callback: CallbackQuery, state: FSMContext):
    stats.increment_starts()
    await state.set_state(SurveyStates.intro)

    await callback.message.edit_text(
        "Оставьте заявку на бесплатную консультацию, ответив всего на 4 вопроса.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Начать", callback_data="begin_survey")],
            [InlineKeyboardButton(text="🔙 Главное меню", callback_data="back_to_start")]
        ])
    )
    await callback.answer()


@router.callback_query(F.data == "back_to_start")
async def back_to_start(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(WELCOME_TEXT, reply_markup=kb_start)
    await callback.answer()


# ==========================================
# ШАГ 1: Откуда
# ==========================================
@router.callback_query(F.data == "begin_survey")
async def begin_survey(callback: CallbackQuery, state: FSMContext):
    await state.set_state(SurveyStates.origin)
    await callback.message.edit_text(
        "Гражданином какой страны вы являетесь / откуда планируется подача документов?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🇷🇺 Россия", callback_data="origin_rf")],
            [InlineKeyboardButton(text="🇰🇿 СНГ (Казахстан)", callback_data="origin_kz")],
            [InlineKeyboardButton(text="🇰🇬 СНГ (Киргизия)", callback_data="origin_kg")],
            [InlineKeyboardButton(text="🇧🇾 СНГ (Беларусь)", callback_data="origin_rb")],
            [InlineKeyboardButton(text="🌍 Другая страна", callback_data="origin_other")]
        ])
    )
    await callback.answer()


@router.callback_query(SurveyStates.origin, F.data.startswith("origin_"))
async def process_origin(callback: CallbackQuery, state: FSMContext):
    await state.update_data(origin=callback.data)
    await state.set_state(SurveyStates.status)

    await callback.message.edit_text(
        "Какой юридический статус для вас актуален?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✈️ Получение визы (в т.ч. Digital Nomad)", callback_data="status_visa")],
            [InlineKeyboardButton(text="🏡 Получение ВНЖ / ПМЖ", callback_data="status_vnzh")],
            [InlineKeyboardButton(text="🛂 Получение гражданства", callback_data="status_citizen")]
        ])
    )
    await callback.answer()


# ==========================================
# ШАГ 2: Статус -> Шаг 3
# ==========================================
@router.callback_query(SurveyStates.status, F.data.startswith("status_"))
async def process_status(callback: CallbackQuery, state: FSMContext):
    await state.update_data(status=callback.data)
    await state.set_state(SurveyStates.country)

    if callback.data == "status_visa":
        kb = [
            [InlineKeyboardButton(text="🇪🇸 Испания", callback_data="geo_spain")],
            [InlineKeyboardButton(text="🇮🇹 Италия", callback_data="geo_italy")],
            [InlineKeyboardButton(text="🇫🇷 Франция", callback_data="geo_france")],
            [InlineKeyboardButton(text="🌍 Другая страна", callback_data="geo_other")]
        ]
    elif callback.data == "status_vnzh":
        kb = [
            [InlineKeyboardButton(text="🇪🇸 Испания", callback_data="geo_spain"),
             InlineKeyboardButton(text="🇮🇹 Италия", callback_data="geo_italy")],
            [InlineKeyboardButton(text="🇫🇷 Франция", callback_data="geo_france"),
             InlineKeyboardButton(text="🇨🇭 Швейцария", callback_data="geo_switzerland")],
            [InlineKeyboardButton(text="🇷🇸 Сербия", callback_data="geo_serbia"),
             InlineKeyboardButton(text="🇭🇷 Хорватия", callback_data="geo_croatia")],
            [InlineKeyboardButton(text="🇸🇰 Словакия", callback_data="geo_slovakia"),
             InlineKeyboardButton(text="🇷🇴 Румыния", callback_data="geo_romania")],
            [InlineKeyboardButton(text="🌍 Другая страна", callback_data="geo_other")]
        ]
    else:
        kb = [
            [InlineKeyboardButton(text="🇰🇬 Киргизия", callback_data="geo_kyrgyzstan"),
             InlineKeyboardButton(text="🇷🇴 Румыния", callback_data="geo_romania")],
            [InlineKeyboardButton(text="🇷🇸 Сербия", callback_data="geo_serbia"),
             InlineKeyboardButton(text="🇭🇷 Хорватия", callback_data="geo_croatia")],
            [InlineKeyboardButton(text="🌍 Другая страна", callback_data="geo_other")]
        ]

    await callback.message.edit_text(
        "Укажите приоритетную страну для оформления статуса:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=kb)
    )
    await callback.answer()


# ==========================================
# ШАГ 3: Страна -> Шаг 4
# ==========================================
@router.callback_query(SurveyStates.country, F.data.startswith("geo_"))
async def process_country(callback: CallbackQuery, state: FSMContext):
    await state.update_data(country=callback.data)
    await state.set_state(SurveyStates.scope)

    await callback.message.edit_text(
        "Какие сопутствующие задачи необходимо решить в рамках вашего кейса? (Выберите главный приоритет)",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📄 Только оформление документов", callback_data="scope_law_only")],
            [InlineKeyboardButton(text="🏦 + Открытие банковского счёта", callback_data="scope_banking")],
            [InlineKeyboardButton(text="🏠 + Съём / аренда жилья", callback_data="scope_rent")],
            [InlineKeyboardButton(text="🏢 + Открытие бизнеса / фирмы", callback_data="scope_business")],
            [InlineKeyboardButton(text="💎 Полный комплекс «Под ключ»", callback_data="scope_vip")]
        ])
    )
    await callback.answer()


# ==========================================
# ШАГ 4: Услуги -> Шаг 5 (Сбор телефона)
# ==========================================
@router.callback_query(SurveyStates.scope, F.data.startswith("scope_"))
async def process_scope(callback: CallbackQuery, state: FSMContext):
    await state.update_data(scope=callback.data)
    await state.set_state(SurveyStates.phone)

    # Клавиатура с кнопкой запроса контакта
    request_phone_kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Предоставить номер телефона", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True
    )

    # ОБНОВЛЕННЫЙ ТЕКСТ - говорим, что можно ввести вручную
    await callback.message.edit_text(
        "Спасибо! Данные приняты, структура вашего кейса сформирована.\n\n"
        "Пожалуйста, нажмите кнопку ниже, чтобы отправить номер телефона, "
        "или введите его вручную в формате: +7 (999) 123-45-67\n\n"
        "Наш профильный эксперт вышлет вам готовый чек-лист релокации и расчет стоимости проекта.",
        reply_markup=request_phone_kb
    )
    await callback.answer()


# ==========================================
# ФИНАЛ: Обработка контакта (кнопка)
# ==========================================
@router.message(SurveyStates.phone, F.contact)
async def process_contact(callback: Message, state: FSMContext, bot: Bot):
    await send_lead_and_finish(callback, callback.contact.phone_number, state, bot)


# ==========================================
# ФИНАЛ: Обработка текста (ручной ввод номера)
# ==========================================
@router.message(SurveyStates.phone, F.text)
async def process_phone_text(message: Message, state: FSMContext, bot: Bot):
    # Очищаем и проверяем номер
    phone_number = clean_and_validate_phone(message.text)

    if phone_number is None:
        # Если в тексте были буквы - просим ввести заново
        await message.answer(
            "❌ В номере телефона не должно быть букв. Пожалуйста, введите только цифры.\n\n"
            "Пример: +7 (999) 123-45-67 или 79991234567"
        )
        return

    # Если номер валиден - отправляем заявку
    await send_lead_and_finish(message, phone_number, state, bot)


# ==========================================
# ОБЩАЯ ФУНКЦИЯ: Отправка заявки и завершение
# ==========================================
async def send_lead_and_finish(message: Message, phone_number: str, state: FSMContext, bot: Bot):
    data = await state.get_data()
    await state.clear()

    stats.increment_leads()

    # Формируем карточку
    lead_text = (
        f"==== НОВЫЙ ИММИГРАЦИОННЫЙ КЕЙС ====\n"
        f"👤 Клиент: @{message.from_user.username or 'без ника'} (ID: {message.from_user.id})\n"
        f"📞 Телефон: {phone_number}\n\n"
        f"📍 Откуда подача: [{data['origin']}] {ORIGINS.get(data['origin'], data['origin'])}\n"
        f"🎯 Что хочет: [{data['status']}] {STATUSES.get(data['status'], data['status'])}\n"
        f"🗺 Куда: [{data['country']}] {data['country'].replace('geo_', '').capitalize()}\n"
        f"🛠 Задачи: [{data['scope']}] {SCOPES.get(data['scope'], data['scope'])}\n"
        f"=================================="
    )

    try:
        await bot.send_message(CHAT_ID, lead_text)
        await message.answer(
            "✅ Ваш номер успешно передан! Эксперт свяжется с вами в ближайшее время.",
            reply_markup=ReplyKeyboardRemove()
        )
    except Exception as e:
        await message.answer("Произошла ошибка при отправке заявки. Пожалуйста, напишите нам напрямую.")
        print(f"Ошибка отправки в CHAT_ID: {e}")