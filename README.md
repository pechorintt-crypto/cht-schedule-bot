# ЧКТ Schedule Bot

Telegram-бот расписания Чебоксарского кооперативного техникума (ЧКТ).

## Возможности

- 📅 Расписание на сегодня, завтра и неделю
- 👥 Выбор и смена группы
- 👨‍🏫 Расписание преподавателей
- 🚪 Расписание кабинетов
- 🔔 Уведомления о расписании на завтра (настраиваемое время)
- 🔔 Расписание звонков
- Автоматическое обновление расписания с сайта ЧКТ

## Установка

### 1. Клонирование/создание проекта

Файлы уже находятся в папке `cht-schedule-bot/`.

### 2. Настройка окружения

```bash
cd cht-schedule-bot
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -e .
```

### 3. Настройка токена

Скопируйте `.env.example` в `.env` и впишите токен бота от @BotFather:

```bash
copy .env.example .env
```

Откройте `.env` и замените `BOT_TOKEN` на реальный токен.

**Важно:** токен хранится только в `.env`, который не попадает в git (см. `.gitignore`). Не передавайте токен в чат.

### 4. Запуск

```bash
python -m src.bot.main
```

Или через точку входа:

```bash
cht-bot
```

### 5. Запуск как сервис (systemd, Linux)

Создайте файл `/etc/systemd/system/cht-bot.service`:

```ini
[Unit]
Description=CHK Schedule Bot
After=network.target

[Service]
Type=simple
WorkingDirectory=/opt/cht-schedule-bot
ExecStart=/opt/cht-schedule-bot/.venv/bin/python -m src.bot.main
Restart=always
User=chtbot

[Install]
WantedBy=multi-user.target
```

Затем:
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now cht-bot
```

## Структура проекта

```
src/
  config.py             # Настройки (pydantic-settings, .env)
  common/
    constants.py        # Константы, URL, расписание звонков
    exceptions.py       # Исключения
  database/
    crud.py             # Запросы к SQLite
    models.py           # Схемы таблиц
    init_db.py          # Инициализация БД
  parser/
    pdf_downloader.py   # Скачивание PDF
    pdf_parser.py       # Извлечение таблиц (pdfplumber + PyMuPDF)
    schedule_normalizer.py  # Нормализация уроков
    schedule_updater.py   # Оркестрация обновления
  bot/
    main.py             # Точка входа
    handlers/           # Хендеры команд и кнопок
    keyboards/          # Reply и Inline клавиатуры
    middlewares/        # Анти-флуд, контекст пользователя
    states/             # FSM состояния
    utils/              # Форматирование, кэш,helpers
    scheduler/          # APScheduler задачи
```

## Безопасность

- Токен бота хранится в `.env` (не в коде).
- `.env` добавлен в `.gitignore`.
- При коммите в репозиторий никогда не добавляйте реальный токен.
- Если токен был опубликован, отзовите его в @BotFather и выпустите новый.

## Требования

- Python 3.11+
- Доступ в интернет (для скачивания PDF с сайта ЧКТ)