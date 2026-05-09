import re

with open('lessons_data.py', 'r', encoding='utf-8') as f:
    data = f.read()

pattern = r'(\d+):\s*{\s*"title":\s*"(.*?)",\s*"content":\s*"""(.*?)"""'
matches = re.findall(pattern, data, re.DOTALL)

lessons = {}
for num, title, content in matches:
    num = int(num)
    if 0 <= num <= 40:
        lessons[num] = {"title": title, "content": content.strip()}

lessons[41] = {
    "title": "Урок 41: Поздравление с завершением курса!",
    "content": "\n🎉 <b>ПОЗДРАВЛЯЮ! Вы прошли полный курс HTML от Caucasus Academy!</b> 🎉\n\nВы изучили всё: от основ до современных технологий.\n\nТеперь вы можете создавать собственные сайты, вёрстать макеты и уверенно двигаться к профессии frontend-разработчика.\n\n<b>Что дальше?</b>\n• Углубляйте CSS (Flexbox, Grid, анимации)\n• Изучайте JavaScript\n• Практикуйтесь и публикуйте проекты на GitHub\n• Пробуйте фреймворки (React, Vue)\n\n💻 <i>Caucasus Academy – ваш путь в IT начинается здесь!</i>\n\nУдачи в ваших проектах! 🚀"
}

lines = ["# lessons_data.py – плоский список из 42 уроков (0..41)", "", "lessons = {"]
for i in range(0, 42):
    if i in lessons:
        lines.append(f"    {i}: {repr(lessons[i])},")
    else:
        lines.append(f"    {i}: {{'title': 'Урок {i}', 'content': 'Содержание урока отсутствует'}},")
lines.append("}")
lines.append("")
lines.append("def get_lesson(lesson_id: int):")
lines.append("    return lessons.get(lesson_id)")
lines.append("")
lines.append("def get_total_lessons():")
lines.append("    return len(lessons)")

with open('lessons_data_new.py', 'w', encoding='utf-8') as f:
    f.write("\n".join(lines))

print("✅ Готово! Создан файл lessons_data_new.py. Переименуйте его в lessons_data.py (предварительно сделав бэкап старого).")