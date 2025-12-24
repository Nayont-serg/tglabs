from datetime import date
from uuid import UUID

from app.analytics.service import analytics_service
from app.llm.query_processor import QueryProcessor


class AnalyticsHandler:
    def __init__(self):
        self.query_processor = QueryProcessor()

    async def process_query(self, user_query: str) -> str:
        parsed = await self.query_processor.parse_query(user_query)
        if "error" in parsed:
            print(f"Query parsing error: {parsed['error']}")
            return "0"
        try:
            result = await self._execute_function(parsed)
            print(f"Result: {result}")
            return str(result)
        except Exception as e:
            print(f"Execution error: {e}")
            return "0"

    async def _execute_function(self, parsed: dict):
        func_name = parsed["function"]
        params = parsed.get("params", {})

        if func_name == "get_total_videos_count":
            return await analytics_service.get_total_videos_count()

        elif func_name == "get_videos_by_creator_period":
            return await analytics_service.get_videos_by_creator_period(
                UUID(params["creator_id"]),
                date.fromisoformat(params["start_date"]),
                date.fromisoformat(params["end_date"]),
            )

        elif func_name == "get_videos_with_more_than_views":
            return await analytics_service.get_videos_with_more_than_views(
                int(params["views_threshold"])
            )

        elif func_name == "get_total_views_growth_by_date":
            result = await analytics_service.get_total_views_growth_by_date(
                date.fromisoformat(params["target_date"])
            )
            return result or 0

        elif func_name == "get_unique_videos_with_views_on_date":
            return await analytics_service.get_unique_videos_with_views_on_date(
                date.fromisoformat(params["target_date"])
            )

        elif func_name == "get_creator_video_count":
            return await analytics_service.get_creator_video_count(
                UUID(params["creator_id"])
            )

        else:
            raise ValueError(f"Unknown function: {func_name}")
