from contextlib import AsyncExitStack, asynccontextmanager

from fastapi import FastAPI

from app.clients.embedding_client_manager import embedding_client_manager
from app.clients.es_client_manager import es_client_manager
from app.clients.mysql_client_manager import dw_mysql_client_manager, meta_mysql_client_manager
from app.clients.qdrant_client_manager import qdrant_client_manager
from app.conf.app_config import app_config


@asynccontextmanager
async def managed_clients():
    """供 API 和建库脚本复用客户端的初始化与关闭。"""
    async with AsyncExitStack() as cleanup:
        for manager in (
            dw_mysql_client_manager,
            meta_mysql_client_manager,
            es_client_manager,
            qdrant_client_manager,
        ):
            manager.init()
            cleanup.push_async_callback(manager.close)
        embedding_client_manager.init()
        yield


@asynccontextmanager
async def lifespan(app: FastAPI):
    if app_config.mode == "demo":
        yield
        return

    async with managed_clients():
        yield

