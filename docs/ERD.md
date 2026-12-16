# 数据库 ER 图

## 来源说明

本图依据上游项目 `waza-ari/fastapi-template`（MIT，Copyright © 2024 Daniel Herrmann）的以下真实源码文件绘制：

- `src/app/models/hero.py`
- `src/app/models/ability.py`
- `src/app/models/mixins.py`
- `src/app/schemas/hero.py`（确认 `ability_id` 为可选 UUID）

 fork 来源：https://github.com/waza-ari/fastapi-template

## 实体与字段（全部来自源码）

### heroes 表（`Hero`，`__tablename__ = "heroes"`）

| 字段 | 类型（源码声明） | 约束 | 来源 |
|---|---|---|---|
| id | UUID | 主键 | UUIDMixin |
| name | str | NOT NULL | hero.py:16 |
| ability_id | int（源码如此） | 外键 → abilities.id | hero.py:17 |
| ability | relationship | 多对一 → Ability | hero.py:18 |
| created_at | TIMESTAMP(timezone=True) | 由 TimestampMixin 定义 | mixins.py:27 |
| updated_at | TIMESTAMP(timezone=True) | 可空 | mixins.py:32 |
| deleted_at | TIMESTAMP(timezone=True) | 可空，软删除 | mixins.py:45 |
| is_deleted | bool | 默认 False | mixins.py:46 |

### abilities 表（`Ability`，`__tablename__ = "abilities"`）

| 字段 | 类型（源码声明） | 约束 | 来源 |
|---|---|---|---|
| id | UUID | 主键 | UUIDMixin |
| name | str | NOT NULL | ability.py:15 |
| strength | int | NOT NULL | ability.py:16 |
| heroes | relationship | 一对多 → Hero | ability.py:17 |
| created_at | TIMESTAMP(timezone=True) | 由 TimestampMixin 定义 | mixins.py:27 |
| updated_at | TIMESTAMP(timezone=True) | 可空 | mixins.py:32 |
| deleted_at | TIMESTAMP(timezone=True) | 可空，软删除 | mixins.py:45 |
| is_deleted | bool | 默认 False | mixins.py:46 |

## 关系

- `abilities.id` 1 ──── * `heroes.ability_id`
- 上游模型声明为一对多：`Ability.heroes` ↔ `Hero.ability`
- 上游代码中 `Hero.ability_id` 的类型注解为 `Mapped[int]`，外键指向 `abilities.id`；而 `Ability.id` 来自 `UUIDMixin`，注解为 `Mapped[uuid.UUID]`。这一处类型不一致属于上游源码原样特征，fork 版本予以保留并在 README 中标注。

## Mermaid 图

```mermaid
erDiagram
    ABILITIES {
        uuid id PK
        string name
        int strength
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
        boolean is_deleted
    }
    HEROES {
        uuid id PK
        string name
        int ability_id FK
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
        boolean is_deleted
    }
    ABILITIES ||--o{ HEROES : "has"
```
