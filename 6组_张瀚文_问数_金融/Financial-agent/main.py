from uuid import uuid4

import uvicorn
from fastapi import FastAPI, Request

from app.api.routers.query_router import query_router
from app.core.context import reset_req_id, set_req_id
from app.core.lifespan import lifespan

app = FastAPI(title="金融问数", lifespan=lifespan)
app.include_router(query_router)


@app.middleware("http")
async def assign_request_id(request: Request, call_next):
    request_id = str(uuid4())
    token = set_req_id(request_id)
    try:
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response
    finally:
        reset_req_id(token)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)

