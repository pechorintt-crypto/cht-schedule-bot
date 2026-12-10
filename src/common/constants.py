"""Общие константы бота."""

from datetime import time

# Сайт ЧКТ
BASE_URL = "https://21chkt.ru"
RASPISANIE_PAGE_URL = f"{BASE_URL}/raspisanie"

# PDF расписания по дням недели (пн=0 ... пт=4)
DAY_PDF_URLS = {
    0: f"{BASE_URL}/sites/default/files/files/Zamena/1_ponedelnik.pdf",
    1: f"{BASE_URL}/sites/default/files/files/Zamena/2_vtornik.pdf",
    2: f"{BASE_URL}/sites/default/files/files/Zamena/3_sreda.pdf",
    3: f"{BASE_URL}/sites/default/files/files/Zamena/4_chetverg.pdf",
    4: f"{BASE_URL}/sites/default/files/files/Zamena/5_pyatnica.pdf",
}

# Основной PDF расписания (полугодие)
MAIN_SCHEDULE_PDF_URL = f"{BASE_URL}/sites/default/files/files/studentu/raspisanie.pdf"

# Расписание звонков (с сайта ЧКТ)
BELL_SCHEDULE = [
    # (пары 1-7 для пн/вт/пт, пары 1-6 для ср/чт)
    {
        "days": "пн, вт, пт",
        "lessons": [
            (1, "08:00", "09:30"),
            (2, "09:50", "11:20"),
            (3, "11:50", "13:20"),
            (4, "13:30", "15:00"),
            (5, "15:30", "17:00"),
            (6, "17:10", "18:40"),
            (7, "18:50", "20:20"),
        ],
    },
    {
        "days": "ср, чт",
        "lessons": [
            (1, "08:00", "09:30"),
            (2, "09:50", "11:20"),
            (3, "11:50", "13:20"),
            (4, "14:10", "15:40"),
            (5, "16:00", "17:30"),
            (6, "17:40", "19:10"),
            (7, "19:20", "20:50"),
        ],
    },
]

# Дни недели по-русски
WEEKDAY_RU = {
    0: "Понедельник",
    1: "Вторник",
    2: "Среда",
    3: "Четверг",
    4: "Пятница",
    5: "Суббота",
    6: "Воскресенье",
}

WEEKDAY_RU_SHORT = {
    0: "пн",
    1: "вт",
    2: "ср",
    3: "чт",
    4: "пт",
    5: "сб",
    6: "вс",
}

WEEKDAY_GENITIVE = {
    0: "понедельник",
    1: "вторник",
    2: "среду",
    3: "четверг",
    4: "пятницу",
    5: "субботу",
    6: "воскресенье",
}

# Сообщения
MSG_WELCOME = (
    "👋 С возвращением!\n\n"
    "Ваша группа: <b>{group}</b>\n\n"
    "Выберите день в главном меню:"
)

MSG_START = (
    "👋 С возвращением!\n\n"
    "Добро пожаловать в бота расписания ЧКТ!\n\n"
    "Сначала выберите свою группу в пункте «Моя группа», "
    "а затем смотрите пары на сегодня, завтра или неделю."
)

MSG_GROUP_SAVED = "✅ Группа сохранена: <b>{group}</b>"
MSG_GROUP_NOT_SET = (
    "⚠️ Группа не выбрана. Перейдите в «Моя группа» и выберите её из списка."
)
MSG_NO_LESSONS = "Сегодня пар нет. 🎉"
MSG_NO_LESSONS_DATE = "На <b>{date}</b> пар нет."
MSG_FETCH_ERROR = (
    "⚠️ Не удалось загрузить расписание с сайта ЧКТ. Попробуйте позже."
)
MSG_PARSING_ERROR = (
    "⚠️ Ошибка при обработке расписания. Обратитесь к администратору."
)

# Кнопки главного меню
BTN_TODAY = "📅 Сегодня"
BTN_TOMORROW = "📅 Завтра"
BTN_WEEK = "📅 На неделю"
BTN_MY_GROUP = "👥 Моя группа"
BTN_TEACHERS = "👨‍🏫 Преподаватели"
BTN_ROOMS = "🚪 Кабинеты"
BTN_NOTIFICATIONS = "🔔 Уведомления"
BTN_BELLS = "🔔 Расписание звонков"
BTN_BACK = "◀️ Назад"