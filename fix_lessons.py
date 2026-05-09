import re

# Если есть старый файл с модулями – читаем его
import os
if os.path.exists('lessons_data_old.py'):
    filename = 'lessons_data_old.py'
else:
    filename = 'lessons_data.py'  # попробуем текущий

try:
    with open(filename, 'r', encoding='utf-8') as f:
        data = f.read()
except:
    print("Не удалось прочитать файл. Создаю новый на основе встроенных уроков...")
    data = ""

# Если файл пустой или не содержит нужных данных, используем встроенные уроки
if not data or 'modules' not in data:
    # Здесь вставим минимальный набор уроков (0 и 1) как пример,
    # но вы можете добавить остальные вручную.
    # Лучше воспользоваться вашим старым файлом.
    print("Не найден файл с модулями. Пожалуйста, восстановите lessons_data_old.py из резервной копии.")
    exit(1)

# Ищем уроки в формате "номер": { "title": "...", "content": """...""" }
pattern = r'(\d+):\s*{\s*"title":\s*"(.*?)",\s*"content":\s*"""(.*?)"""'
matches = re.findall(pattern, data, re.DOTALL)

lessons = {}
for num, title, content in matches:
    num = int(num)
    if 0 <= num <= 40:
        lessons[num] = {"title": title, "content": content.strip()}

# Добавляем 41-й урок (поздравление)
lessons[41] = {
    "title": "Урок 41: Поздравление с завершением курса!",
    "content": """
🎉 <b>ПОЗДРАВЛЯЮ! Вы прошли полный курс HTML от Caucasus Academy!</b> 🎉

Вы изучили всё: от основ до современных технологий.

Теперь вы можете создавать собственные сайты, вёрстать макеты и уверенно двигаться к профессии frontend-разработчика.

<b>Что дальше?</b>
• Углубляйте CSS (Flexbox, Grid, анимации)
• Изучайте JavaScript
• Практикуйтесь и публикуйте проекты на GitHub
• Пробуйте фреймворки (React, Vue)

💻 <i>Caucasus Academy – ваш путь в IT начинается здесь!</i>

Удачи в ваших проектах! 🚀
"""
}

# Формируем плоский словарь
output_lines = []
output_lines.append("# lessons_data.py – плоский список из 42 уроков (0..41)")
output_lines.append("")
output_lines.append("lessons = {")
for i in range(0, 42):
    if i in lessons:
        output_lines.append(f"    {i}: {repr(lessons[i])},")
    else:
        # Если какого-то урока нет, создаём заглушку
        output_lines.append(f"    {i}: {{'title': 'Урок {i}', 'content': 'Содержание урока временно отсутствует. Пожалуйста, восстановите из резервной копии.'}},")
output_lines.append("}")
output_lines.append("")
output_lines.append("def get_lesson(lesson_id: int):")
output_lines.append("    return lessons.get(lesson_id)")
output_lines.append("")
output_lines.append("def get_total_lessons():")
output_lines.append("    return len(lessons)")

# Записываем новый файл
with open('lessons_data_new.py', 'w', encoding='utf-8') as f:
    f.write("\n".join(output_lines))

print("✅ Создан файл lessons_data_new.py")
print("👉 Переименуйте его в lessons_data.py (предварительно удалив старый или переименовав в .bak)")