# 系统架构简图

## 来源说明

本图依据上游项目 `waza-ari/fastapi-template`（MIT，Copyright © 2024 Daniel Herrmann）的真实源码绘制，主要文件：

- `src/app/main.py.jinja`（应用装配、中间件、lifespan）
- `src/app/api/__init__.py` 与 `src/app/api/v1/__init__.py`（路由前缀 `/api`、`/api/v1`）
- `src/app/api/v1/hero.py`、`ability.py`
- `src/app/core/crud_endpoints.py`（动态端点生成器）
- `src/app/crud/base.py`（泛型 CRUD 基类）
- `src/app/core/queue.py`（ARQ/Redis 队列）

fork 来源：https://github.com/waza-ari/fastapi-template

## 请求处理链路（来自源码）

1. 客户端请求进入 FastAPI 应用（`main.py.jinja:36`）。
2. 中间件按注册顺序处理：`SQLAlchemyMiddleware`（注入 DB session，`main.py:44`）、`StructLogMiddleware`、`XForwardedMiddleware`、`CorrelationIdMiddleware`（`main.py:56-60`）。
3. 路由前缀：`/api`（api/__init__.py:5）→ `/api/v1`（api/v1/__init__.py）。
4. 具体端点分两类：
   - 自定义端点：`GET /api/v1/hero/{hero_id}/ability`（hero.py:15）。
   - 动态生成端点：由 `CrudEndpointCreator.add_routes_to_router()` 注册，包含 `/all`、`/deleted`、`/{id}`、`/paginated`、`POST ""` 等（crud_endpoints.py:247-343）。
5. 端点调用 `crud_hero` / `crud_ability`（`CRUDBase` 实例）。
6. `CRUDBase` 通过 SQLAlchemy `AsyncSession` 访问数据库。
7. 自定义端点额外调用 `enqueue_job()`，经 ARQ 推送至 Redis（queue.py:16-29）。

## Mermaid 架构图

```mermaid
flowchart TD
    C[客户端] --> M[FastAPI 中间件链<br/>SQLAlchemy / StructLog / XForwarded / CorrelationId]
    M --> R[路由 /api/v1]
    R --> E1[自定义端点<br/>GET /hero/{id}/ability]
    R --> E2[CrudEndpointCreator<br/>动态生成的 CRUD 端点]
    E1 --> Q[enqueue_job → ARQ → Redis]
    E1 --> CRUD[CRUDBase]
    E2 --> CRUD
    CRUD --> ORM[SQLAlchemy AsyncSession]
    ORM --> DB[(PostgreSQL<br/>models: heroes / abilities)]
```

## fork 版本的运行差异

上游模板依赖 PostgreSQL + Redis，且为 copier 模板（含 `.jinja` 文件），本地开箱不可运行。fork 版本做了如下可验证的改动：

- 用 SQLite + aiosqlite 替代 PostgreSQL，使项目无需外部服务即可运行。
- 移除 ARQ/Redis 队列依赖，保留队列调用点为空实现，并注明来源。
- 将 `.jinja` 模板渲染为实际配置文件。

上述改动不改变上游的模块划分与调用链，ER 模型与接口形态保持一致。
