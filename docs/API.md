# API 接口文档

## 来源说明

本文档依据上游项目 `waza-ari/fastapi-template`（MIT，Copyright © 2024 Daniel Herrmann）的真实源码编写：

- 路径前缀来自 `src/app/api/__init__.py`（`/api`）与 `src/app/api/v1/__init__.py`。
- 端点路径与 HTTP 方法来自 `src/app/core/crud_endpoints.py:247-343` 与 `src/app/api/v1/hero.py`。
- Schema 字段来自 `src/app/schemas/hero.py`、`ability.py` 与 `mixins.py`。

fork 来源：https://github.com/waza-ari/fastapi-template

## 基础路径

所有接口以 `/api/v1` 为前缀。上游 router 结构为 `/api`（`api/__init__.py:5`）下挂载 v1 router。

## 资源：Hero

Router 前缀：`/hero`（`api/v1/hero.py:11`）

| 方法 | 路径 | 说明 | 来源 |
|---|---|---|---|
| GET | `/api/v1/hero/all` | 读取全部 Hero（未软删除） | crud_endpoints.py:250-258 |
| GET | `/api/v1/hero/deleted` | 读取全部软删除的 Hero | crud_endpoints.py:269-277 |
| GET | `/api/v1/hero/` | 分页读取 Hero | crud_endpoints.py:326-334 |
| POST | `/api/v1/hero/` | 新建 Hero | crud_endpoints.py:335-343 |
| GET | `/api/v1/hero/{id}` | 按 UUID 读取单个 Hero | crud_endpoints.py:296-304 |
| PATCH | `/api/v1/hero/{id}` | 更新单个 Hero | crud_endpoints.py:305-313 |
| DELETE | `/api/v1/hero/{id}` | 软删除单个 Hero | crud_endpoints.py:314-325 |
| PATCH | `/api/v1/hero/{id}/restore` | 恢复软删除的 Hero | crud_endpoints.py:278-286 |
| DELETE | `/api/v1/hero/{id}/purge` | 彻底删除单个 Hero | crud_endpoints.py:287-295 |
| DELETE | `/api/v1/hero/purge` | 清空全部软删除的 Hero | crud_endpoints.py:260-268 |
| GET | `/api/v1/hero/{hero_id}/ability` | 读取 Hero 关联的 Ability | hero.py:15-26 |

### HeroCreateSchema 请求体（schemas/hero.py:11-13）

| 字段 | 类型 | 必填 |
|---|---|---|
| name | str | 是 |
| ability_id | uuid.UUID / null | 否（默认 None） |

### HeroSchema 响应字段

`HeroCreateSchema` + `UUIDSchema` + `TimestampSchema` + `SoftDeleteSchema`（schemas/hero.py:16）：

`id`、`name`、`ability_id`、`created_at`、`updated_at`、`deleted_at`、`is_deleted`

## 资源：Ability

Router 前缀：`/ability`（`api/v1/ability.py:7`）

| 方法 | 路径 | 说明 | 来源 |
|---|---|---|---|
| GET | `/api/v1/ability/all` | 读取全部 Ability | crud_endpoints.py:250-258 |
| GET | `/api/v1/ability/deleted` | 读取全部软删除的 Ability | crud_endpoints.py:269-277 |
| GET | `/api/v1/ability/` | 分页读取 Ability | crud_endpoints.py:326-334 |
| POST | `/api/v1/ability/` | 新建 Ability | crud_endpoints.py:335-343 |
| GET | `/api/v1/ability/{id}` | 按 UUID 读取单个 Ability | crud_endpoints.py:296-304 |
| PATCH | `/api/v1/ability/{id}` | 更新单个 Ability | crud_endpoints.py:305-313 |
| DELETE | `/api/v1/ability/{id}` | 软删除单个 Ability | crud_endpoints.py:314-325 |
| PATCH | `/api/v1/ability/{id}/restore` | 恢复软删除的 Ability | crud_endpoints.py:278-286 |
| DELETE | `/api/v1/ability/{id}/purge` | 彻底删除单个 Ability | crud_endpoints.py:287-295 |
| DELETE | `/api/v1/ability/purge` | 清空全部软删除的 Ability | crud_endpoints.py:260-268 |

### AbilityCreateSchema 请求体（schemas/ability.py）

| 字段 | 类型 | 必填 |
|---|---|---|
| name | str | 是 |
| strength | int | 是 |

## 已知的上游行为（原样保留）

- `GET /api/v1/hero/{hero_id}/ability` 的 `response_model` 声明为 `schemas.HeroSchema`，但函数 `return hero.ability`（hero.py:26），返回的是 Ability 对象。这是上游源码的原样特征。
- 同一端点连续两次调用 `enqueue_job("print_hero", hero.id)`（hero.py:24-25）。fork 版本将其记录为待优化项。
