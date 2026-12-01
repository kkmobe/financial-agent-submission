from typing import Annotated

from pydantic import BaseModel, StringConstraints


class QuerySchema(BaseModel):
    query: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]

