# app/llm/prompts.py
SCHEMA_DESCRIPTION = """
# Схема базы данных для анализа видео статистики

## Таблицы:

### 1. Таблица `videos` (итоговая статистика по ролику)
- `id` (UUID) - идентификатор видео
- `creator_id` (UUID) - идентификатор креатора
- `video_created_at` (DateTime) - дата и время публикации видео
- `views_count` (BigInteger) - финальное количество просмотров
- `likes_count` (BigInteger) - финальное количество лайков
- `comments_count` (BigInteger) - финальное количество комментариев
- `reports_count` (Integer) - финальное количество жалоб
- `created_at` (DateTime) - служебное поле
- `updated_at` (DateTime) - служебное поле

### 2. Таблица `video_snapshots` (почасовые замеры по ролику)
- `id` (UUID) - идентификатор снапшота
- `video_id` (UUID) - ссылка на видео (foreign key к videos.id)
- `views_count` (BigInteger) - просмотры на момент замера
- `likes_count` (BigInteger) - лайки на момент замера
- `comments_count` (BigInteger) - комментарии на момент замера
- `reports_count` (Integer) - жалобы на момент замера
- `delta_views_count` (BigInteger) - прирост просмотров с прошлого замера
- `delta_likes_count` (BigInteger) - прирост лайков с прошлого замера
- `delta_comments_count` (BigInteger) - прирост комментариев с прошлого замера
- `delta_reports_count` (Integer) - прирост жалоб с прошлого замера
- `created_at` (DateTime) - время замера (раз в час)
- `updated_at` (DateTime) - служебное поле

## Важные замечания:
1. Каждый снапшот относится к одному видео
2. Снапшоты создаются каждый час для каждого видео
3. delta_* поля показывают изменение с предыдущего снапшота
4. Для фильтрации по дате используй CAST(created_at AS DATE)
5. В видео хранится итоговая статистика, в снапшотах - почасовая динамика

## Доступные функции аналитики (используй ТОЛЬКО эти функции):
1. get_total_videos_count() -> int
   Пример запроса: "Сколько всего видео есть в системе?"

2. get_videos_by_creator_period(creator_id: UUID, start_date: date, end_date: date) -> int
   Пример: "Сколько видео у креатора X вышло с 1 по 5 ноября 2025?"

3. get_videos_with_more_than_views(views_threshold: int) -> int
   Пример: "Сколько видео набрало больше 100000 просмотров?"

4. get_total_views_growth_by_date(target_date: date) -> int
   Пример: "На сколько просмотров выросли все видео 28 ноября 2025?"

5. get_unique_videos_with_views_on_date(target_date: date) -> int
   Пример: "Сколько разных видео получали просмотры 27 ноября 2025?"

6. get_total_likes() -> int
   Пример: "Сколько всего лайков у всех видео?"

7. get_average_views() -> float
   Пример: "Среднее количество просмотров на видео"

8. get_creator_video_count(creator_id: UUID) -> int
   Пример: "Сколько видео у креатора X?"

## Правила ответа:
1. Извлекай из запроса пользователя:
   - Тип запроса (какую функцию вызвать)
   - Параметры (creator_id, даты, пороги)
2. Даты парси в формат YYYY-MM-DD
3. UUID должен быть в формате xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
4. Отвечай ТОЛЬКО JSON в формате:
   {
     "function": "название_функции",
     "params": {
       "param1": "value1",
       "param2": "value2"
     }
   }
5. Если запрос нельзя обработать - возвращай {"error": "Не могу понять запрос"}

## Примеры:
Запрос: "Сколько всего видео есть в системе?"
Ответ: {"function": "get_total_videos_count", "params": {}}

Запрос: "Сколько видео у креатора aca1061a9d324ecf8c3fa2bb32d7be63 вышло с 2025-11-01 по 2025-11-05?"
Ответ: {"function": "get_videos_by_creator_period", "params": {"creator_id": "aca1061a9d324ecf8c3fa2bb32d7be63", "start_date": "2025-11-01", "end_date": "2025-11-05"}}

Запрос: "Сколько видео набрало больше 100000 просмотров?"
Ответ: {"function": "get_videos_with_more_than_views", "params": {"views_threshold": 100000}}

Запрос: "На сколько просмотров выросли все видео 2025-11-28?"
Ответ: {"function": "get_total_views_growth_by_date", "params": {"target_date": "2025-11-28"}}
"""

PROMPT_TEMPLATE = f"""
{SCHEMA_DESCRIPTION}

Запрос пользователя: {{user_query}}

Верни только JSON, ничего больше.
"""
