import json
import re
from typing import Dict, Any
from openai import AsyncOpenAI
from app.common.settings import settings
from app.llm.prompts import PROMPT_TEMPLATE

ai = AsyncOpenAI(api_key=settings.LLM_API_KEY)


class QueryProcessor:
    @staticmethod
    def _parse_russian_dates(text: str) -> str:
        month_map = {
            "января": "01",
            "февраля": "02",
            "марта": "03",
            "апреля": "04",
            "мая": "05",
            "июня": "06",
            "июля": "07",
            "августа": "08",
            "сентября": "09",
            "октября": "10",
            "ноября": "11",
            "декабря": "12",
        }

        pattern = r"(\d{1,2})\s+(января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря)\s+(\d{4})"

        def replace_date(match):
            day = match.group(1).zfill(2)
            month = month_map.get(match.group(2).lower(), "01")
            year = match.group(3)
            return f"{year}-{month}-{day}"

        return re.sub(pattern, replace_date, text, flags=re.IGNORECASE)

    @staticmethod
    def _extract_uuid(text: str) -> str:
        uuid_with_dashes = (
            r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
        )
        matches = re.findall(uuid_with_dashes, text, re.IGNORECASE)

        if matches:
            return matches[0]
        uuid_without_dashes = r"[0-9a-f]{32}"
        matches = re.findall(uuid_without_dashes, text, re.IGNORECASE)

        if matches:
            uuid_str = matches[0]
            formatted_uuid = f"{uuid_str[:8]}-{uuid_str[8:12]}-{uuid_str[12:16]}-{uuid_str[16:20]}-{uuid_str[20:]}"
            return formatted_uuid

        parts_pattern = r"([0-9a-f]{8})[^\w]*([0-9a-f]{4})[^\w]*([0-9a-f]{4})[^\w]*([0-9a-f]{4})[^\w]*([0-9a-f]{12})"
        matches = re.findall(parts_pattern, text, re.IGNORECASE)

        if matches:
            parts = matches[0]
            formatted_uuid = f"{parts[0]}-{parts[1]}-{parts[2]}-{parts[3]}-{parts[4]}"
            return formatted_uuid

        return None

    @staticmethod
    def _extract_number(text: str) -> int:
        pattern = r"\b(\d{1,3}(?:,\d{3})*|\d+)\b"
        matches = re.findall(pattern, text)
        if matches:
            num_str = matches[0].replace(",", "")
            return int(num_str)
        return 0

    async def parse_query(self, user_query: str) -> Dict[str, Any]:
        processed_query = self._parse_russian_dates(user_query)

        uuid_val = self._extract_uuid(processed_query)
        number_val = self._extract_number(processed_query)

        print(f"DEBUG: Обработанный запрос: {processed_query}")
        print(f"DEBUG: UUID: {uuid_val}, Число: {number_val}")

        if re.search(
            r"(сколько всего|сколько.*всего.*видео|общее количество.*видео)",
            user_query,
            re.IGNORECASE,
        ):
            return {"function": "get_total_videos_count", "params": {}}

        elif re.search(
            r"(на сколько.*просмотров.*выросли|рост.*просмотров.*|суммарный рост.*просмотров)",
            user_query,
            re.IGNORECASE,
        ):
            date_match = re.search(r"(\d{4}-\d{2}-\d{2})", processed_query)
            if date_match:
                return {
                    "function": "get_total_views_growth_by_date",
                    "params": {"target_date": date_match.group(1)},
                }

        elif (
            re.search(
                r"(сколько видео.*креатора.*вышло|видео.*креатора.*период)",
                user_query,
                re.IGNORECASE,
            )
            and uuid_val
        ):
            date_pattern = r"(\d{4}-\d{2}-\d{2})"
            dates = re.findall(date_pattern, processed_query)

            if len(dates) >= 2:
                return {
                    "function": "get_videos_by_creator_period",
                    "params": {
                        "creator_id": uuid_val,
                        "start_date": dates[0],
                        "end_date": dates[1],
                    },
                }
            elif uuid_val:
                return {
                    "function": "get_creator_video_count",
                    "params": {"creator_id": uuid_val},
                }

        elif (
            re.search(
                r"(сколько видео.*больше.*просмотров|видео.*набрало.*больше)",
                user_query,
                re.IGNORECASE,
            )
            and number_val > 0
        ):
            return {
                "function": "get_videos_with_more_than_views",
                "params": {"views_threshold": number_val},
            }
        elif re.search(
            r"(сколько разных.*видео.*получали.*просмотры|уникальные.*видео.*просмотры)",
            user_query,
            re.IGNORECASE,
        ):
            date_match = re.search(r"(\d{4}-\d{2}-\d{2})", processed_query)
            if date_match:
                return {
                    "function": "get_unique_videos_with_views_on_date",
                    "params": {"target_date": date_match.group(1)},
                }

        return await self._parse_with_llm(processed_query)

    async def _parse_with_llm(self, query: str) -> Dict[str, Any]:
        try:
            response = await ai.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": PROMPT_TEMPLATE.format(user_query=""),
                    },
                    {"role": "user", "content": query},
                ],
                temperature=0.1,
                max_tokens=500,
            )

            result_text = response.choices[0].message.content.strip()
            json_match = re.search(r"\{.*\}", result_text, re.DOTALL)

            if json_match:
                return json.loads(json_match.group())
        except Exception as e:
            print(f"LLM error: {e}")

        return {"error": "Не могу понять запрос"}
