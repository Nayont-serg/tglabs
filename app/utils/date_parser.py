# app/utils/date_parser.py
import re
from datetime import date
from typing import Optional, Tuple


class RussianDateParser:
    MONTHS = {
        "января": 1,
        "февраля": 2,
        "марта": 3,
        "апреля": 4,
        "мая": 5,
        "июня": 6,
        "июля": 7,
        "августа": 8,
        "сентября": 9,
        "октября": 10,
        "ноября": 11,
        "декабря": 12,
        "январь": 1,
        "февраль": 2,
        "март": 3,
        "апрель": 4,
        "май": 5,
        "июнь": 6,
        "июль": 7,
        "август": 8,
        "сентябрь": 9,
        "октябрь": 10,
        "ноябрь": 11,
        "декабрь": 12,
    }

    @staticmethod
    def parse_date(date_str: str) -> Optional[date]:
        date_str = date_str.strip().lower()

        patterns = [
            r"(\d{1,2})\s+(\w+)\s+(\d{4})",
            r"(\d{1,2})\s+(\w+)\s+(\d{4})",
            r"(\d{4})-(\d{1,2})-(\d{1,2})",
        ]

        for pattern in patterns:
            match = re.search(pattern, date_str)
            if match:
                if "-" in date_str:
                    year, month, day = match.groups()
                    return date(int(year), int(month), int(day))
                else:
                    day, month_str, year = match.groups()
                    month = RussianDateParser.MONTHS.get(month_str)
                    if month:
                        return date(int(year), month, int(day))

        return None

    @staticmethod
    def parse_date_range(date_range_str: str) -> Optional[Tuple[date, date]]:
        date_range_str = date_range_str.lower()
        pattern = r"с\s+(\d{1,2})\s+по\s+(\d{1,2})\s+(\w+)\s+(\d{4})"
        match = re.search(pattern, date_range_str)

        if match:
            start_day, end_day, month_str, year = match.groups()
            month = RussianDateParser.MONTHS.get(month_str)

            if month:
                start_date = date(int(year), month, int(start_day))
                end_date = date(int(year), month, int(end_day))
                return start_date, end_date

        return None

    @staticmethod
    def extract_dates_from_text(text: str) -> dict:
        dates = {}
        date_range = RussianDateParser.parse_date_range(text)
        if date_range:
            dates["start_date"], dates["end_date"] = date_range
            return dates
        pattern = r"(\d{1,2}\s+\w+\s+\d{4})"
        matches = re.findall(pattern, text)
        for i, date_str in enumerate(matches):
            parsed_date = RussianDateParser.parse_date(date_str)
            if parsed_date:
                dates[f"date_{i + 1}"] = parsed_date

        return dates
