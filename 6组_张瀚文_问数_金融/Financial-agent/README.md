# 金融问数 Financial-agent

这是基于课程版 `data-agent` 分层搭建的金融问数后端框架。示例覆盖客户、账户、交易、理财、信贷、还款、逾期、风控和催收。运营类问数可以从新增开户客户数开始扩展。SQL 中的记录均为虚构数据，六个指标是项目示例口径。

## 搭建和跟读顺序

| 顺序 | 文件位置 | 这一步做什么 |
| --- | --- | --- |
| 1 | `pyproject.toml`、`.python-version`、`uv.lock` | 沿用课件的 Python 3.12、uv 和依赖版本，项目名改为 `financial-agent` |
| 2 | `sql/`、`conf/`、`app/conf/` | 准备独立的金融业务库和元数据库，写金融表、字段和指标配置，再用 OmegaConf 读取 |
| 3 | `app/clients/`、`app/models/`、`app/repositories/` | 创建连接对象、定义数据结构、封装 MySQL/Qdrant/ES 数据访问 |
| 4 | `app/scripts/build_meta_knowledge.py`、`app/services/meta_knowledge_service.py` | 搭建建库入口。将表、字段和指标信息写入 MySQL，生成 Qdrant 向量索引和 ES 字段值索引 |
| 5 | `app/agent/`、`app/prompt/`、`prompts/` | 搭建 LangGraph 的 State、Context 和节点，接入金融检索与 SQL 提示词 |
| 6 | `app/core/`、`app/services/query_service.py`、`app/api/`、`main.py` | 配置请求 ID 和客户端生命周期，接上 FastAPI 路由及 SSE 输出 |
| 7 | 启动入口和请求接口 | 先验证无需中间件的演示模式，再配置真实服务进行联调 |

课程中的 `dw` 对应这里的 `financial_dw`，`meta` 对应 `financial_meta`。Qdrant 和 ES 也使用独立命名的集合和索引。`sql/` 提供本项目自己的初始化脚本，方便复用课件启动的中间件。

## 演示模式

在项目根目录的 PowerShell 执行：

```powershell
uv sync --locked
uv run -m main
```

浏览器打开 <http://127.0.0.1:8000/docs>，用 `POST /api/query` 提交：

```json
{"query":"2026年2月入账金额是多少？"}
```

接口会返回一个 `mode: demo` 的 SSE 事件，表示请求已到达。演示模式用于验证入口和响应格式。

## 真实服务联调

1. 启动 MySQL、Qdrant、Elasticsearch 和支持 Hugging Face Embedding 调用的服务。默认端口依次为 3306、6333、9200、8081。
2. 在目标 MySQL 上执行 `sql/dw.sql` 与 `sql/meta.sql`。为业务库配置只拥有 `financial_dw` 查询权限的账号，为元数据库配置能对 `financial_meta` 读写的账号。
3. 在同一个 PowerShell 会话设置 `FIN_DW_USER`、`FIN_DW_PASSWORD`、`FIN_META_USER`、`FIN_META_PASSWORD`、`FIN_LLM_MODEL`、`FIN_LLM_API_KEY`。当前依赖沿用课件的 DeepSeek 集成，模型名请填你的已开通模型标识（带 `deepseek:` 前缀）。地址、端口和向量维数可按 `conf/app_config.yaml` 中的环境变量调整。
4. 执行 `uv run -m app.scripts.build_meta_knowledge`。这个脚本会重建本金融项目的 Qdrant 集合和 ES 索引，适合在本地停服时运行。
5. 设置 `$env:FINANCIAL_AGENT_MODE = "live"`，执行 `uv run -m main`。再通过同一接口提问。

真实查询沿用课程的三路召回流程。SQL 节点接收普通的单条 `SELECT`，由 MySQL `EXPLAIN` 校验，修正后的 SQL 会再次校验，单次响应最多返回 200 行。正式接入业务数据前，需由使用方确定指标口径、部署环境和数据权限。

