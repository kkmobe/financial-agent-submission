from app.agent.context import DataAgentContext
from app.clients.embedding_client_manager import embedding_client_manager
from app.clients.es_client_manager import es_client_manager
from app.clients.mysql_client_manager import dw_mysql_client_manager, meta_mysql_client_manager
from app.clients.qdrant_client_manager import qdrant_client_manager
from app.conf.app_config import app_config
from app.repositories.es.value_es_repository import ValueESRepository
from app.repositories.mysql.dw_mysql_repository import DWMysqlRepository
from app.repositories.mysql.meta_mysql_repository import MetaMysqlRepository
from app.repositories.qdrant.column_qdrant_repository import ColumnQdrantRepository
from app.repositories.qdrant.metric_qdrant_repository import MetricQdrantRepository
from app.services.query_service import QueryService


async def get_query_service():
    if app_config.mode == "demo":
        yield QueryService()
        return

    async with (
        dw_mysql_client_manager.session_factory() as dw_session,
        meta_mysql_client_manager.session_factory() as meta_session,
    ):
        context = DataAgentContext(
            dw_mysql_repo=DWMysqlRepository(dw_session),
            meta_mysql_repo=MetaMysqlRepository(meta_session),
            value_es_repo=ValueESRepository(es_client_manager.client),
            column_qdrant_repo=ColumnQdrantRepository(qdrant_client_manager.client),
            metric_qdrant_repo=MetricQdrantRepository(qdrant_client_manager.client),
            embedding_client=embedding_client_manager.client,
        )
        yield QueryService(context)

