import json
from collections.abc import AsyncIterator

from app.agent.context import DataAgentContext
from app.agent.graph import compiled_graph
from app.agent.state import DataAgentState
from app.core.log import logger


class QueryService:
    def __init__(self, context: DataAgentContext | None = None):
        self.context = context

    async def search(self, query: str) -> AsyncIterator[str]:
        if self.context is None:
            payload = {"mode": "demo", "stage": "已接收提问", "message": "演示模式未执行数据查询"}
            yield f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"
            return

        state = DataAgentState(query=query, fail_count=0)
        try:
            async for event in compiled_graph.astream(
                input=state,
                context=self.context,
                stream_mode="custom",
            ):
                yield f"data: {json.dumps(event, ensure_ascii=False, default=str)}\n\n"
        except Exception as exc:
            logger.error("查询失败，异常类型为 {}", type(exc).__name__)
            payload = {"error": "查询失败，请查看后端日志和服务配置"}
            yield f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"

