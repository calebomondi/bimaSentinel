from typing import Any

from pydantic import BaseModel


class StreamEvent(BaseModel):
    event: str  # node_start | node_end | tool_start | tool_end | llm_token | complete | error
    data: dict[str, Any]
