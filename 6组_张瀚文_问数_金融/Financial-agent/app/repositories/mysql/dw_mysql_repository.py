import re

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

_IDENTIFIER = re.compile(r"[a-z_][a-z0-9_]*", re.IGNORECASE)
_BLOCKED_SQL = re.compile(
    r"\b(?:INTO|LOAD_FILE|SLEEP|BENCHMARK|GET_LOCK|RELEASE_LOCK)\b"
    r"|\bFOR\s+UPDATE\b|\bLOCK\s+IN\s+SHARE\s+MODE\b",
    re.IGNORECASE,
)


class DWMysqlRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_column_values(self, table_name: str, column_name: str, limit: int = 10) -> list:
        if not all(_IDENTIFIER.fullmatch(name) for name in (table_name, column_name)):
            raise ValueError("元数据配置中的 MySQL 表名或列名无效")
        column = f"`{column_name}`"
        table = f"`{table_name}`"
        statement = text(f"SELECT DISTINCT {column} FROM {table} WHERE {column} IS NOT NULL LIMIT :limit")
        result = await self.session.execute(statement, {"limit": limit})
        return list(result.scalars().all())

    async def get_db_infos(self) -> dict[str, str]:
        result = await self.session.execute(text("SELECT VERSION()"))
        return {
            "version": str(result.scalar_one()),
            "dialect": self.session.get_bind().dialect.name,
        }

    async def validate_sql(self, sql: str) -> None:
        await self.session.execute(text("EXPLAIN " + self._read_only_statement(sql)))

    async def execute_sql(self, sql: str) -> list[dict]:
        result = await self.session.stream(text(self._read_only_statement(sql)))
        try:
            rows = await result.mappings().fetchmany(200)
            return [dict(row) for row in rows]
        finally:
            await result.close()

    @staticmethod
    def _read_only_statement(sql: str) -> str:
        """限制模型输出的形式。数据库连接仍须使用只读账号。"""
        statement = sql.strip().removesuffix(";").rstrip()
        if (
            not re.match(r"SELECT\b", statement, re.IGNORECASE)
            or any(marker in statement for marker in (";", "--", "/*", "#"))
            or _BLOCKED_SQL.search(statement)
        ):
            raise ValueError("只接受一条普通 SELECT 查询")
        return statement

