from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton

router = Router()

WELCOME_TEXT = (
    "Добро пожаловать в NovaTerra 🌍\n"
    "Планируете переезд, второй паспорт или бизнес за рубежом?\n\n"
    "Мы сопровождаем вас на каждом этапе: от первой визы до ключей от новой квартиры. "
    "Никакой бюрократии и стресса — мы решаем все вопросы под ключ.\n\n"
    "Запишитесь на консультацию, чтобы узнать, какие варианты подходят именно вам.\n\n"
    "Расскажите пару слов о своей ситуации — и мы предложим подходящий путь."
)

kb_start = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="📝 Записаться на консультацию", callback_data="start_survey")]
])

@router.message(F.text == "/start")
async def cmd_start(message: Message):
    await message.answer(WELCOME_TEXT, reply_markup=kb_start)