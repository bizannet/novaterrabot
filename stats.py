import json
import os
import time

STATS_FILE = "stats.json"

# Инициализация файла, если его нет
if not os.path.exists(STATS_FILE):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump({"total_starts": 0, "leads_timestamps": []}, f)


def load_stats():
    with open(STATS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_stats(data):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def increment_starts():
    """Увеличивает счетчик нажатий на кнопку 'Старт'"""
    data = load_stats()
    data["total_starts"] += 1
    save_stats(data)


def increment_leads():
    """Добавляет временную метку новой заявки"""
    data = load_stats()
    data["leads_timestamps"].append(int(time.time()))
    save_stats(data)


def get_stats_text():
    """Формирует текст для команды /stats"""
    data = load_stats()
    total_starts = data["total_starts"]

    # Считаем заявки за последние 24 часа (86400 секунд)
    current_time = int(time.time())
    leads_24h = sum(1 for t in data["leads_timestamps"] if current_time - t < 86400)

    return (
        f"📊 <b>Статистика бота</b>\n\n"
        f"👥 Всего нажали «Старт»: <b>{total_starts}</b>\n"
        f"📝 Заявок за последние 24 часа: <b>{leads_24h}</b>"
    )