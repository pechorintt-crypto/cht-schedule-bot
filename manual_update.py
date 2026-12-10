import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.database.crud import init_db
from src.parser.schedule_updater import update_all_days

async def main():
    await init_db()
    print("🔄 Обновление расписания с сайта ЧКТ...")
    results = await update_all_days()
    for r in results:
        status = "❌ ОШИБКА: " + r.get("error", "") if r.get("error") else "✅"
        print(
            f"{status} День {r['day']}: уроков={r['lessons_count']}, "
            f"групп={r['groups_count']}, изменено={r['changed']}"
        )
    print("✅ Готово! Теперь в боте можно выбирать группу.")

if __name__ == "__main__":
    asyncio.run(main())
