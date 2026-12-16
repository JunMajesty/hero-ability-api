# Hero Ability API（fork + 工程化改造）

这是一个基于真实开源项目改造的本地仓库，用于展示后端工程能力。本项目**不发布到 GitHub**，仅作本地学习与能力证明材料。

## 来源与许可证

- 上游项目：https://github.com/waza-ari/fastapi-template
- 上游作者：Daniel Herrmann
- 上游许可证：MIT（见 `LICENSE` 文件，版权声明为 Copyright (c) 2024 Daniel Herrmann）
- 获取方式：通过 `https://codeload.github.com/waza-ari/fastapi-template/tar.gz/refs/heads/main` 下载源码包（2026-12-16 获取）
- 本仓库保留上游 MIT 许可证原文与版权声明

本仓库是在上游代码基础上做的 fork 改造，不是原创项目。所有继承自上游的设计（模型结构、路由形态、CRUD 基类思路）均归功于原作者。

## 本地改造清单

| 项目 | 上游 | fork 版本 | 原因 |
|---|---|---|---|
| 数据库 | PostgreSQL + asyncpg | SQLite + aiosqlite | 本地无需外部服务即可运行 |
| 任务队列 | ARQ + Redis | 移除（保留说明） | 消除外部依赖 |
| 配置 | copier `.jinja` 模板 | 直接可执行代码 | 开箱可运行 |
| 端点生成 | makefun 动态生成 | 显式定义 | 便于阅读与测试 |
| `count()` | 取全表后 Python count | SQL `count(*)` | 实测 23.48x 提速 |
| 重复任务调用 | `enqueue_job` 连续两次 | 保留一次 | 消除重复副作用 |
| `Hero.ability_id` 类型 | `Mapped[int]`（与 UUID 外键矛盾） | `Mapped[uuid.UUID]` | 修正类型不一致 |
| 测试 | 无 | 9 个测试，92% 覆盖率 | 工程化证明 |

## 目录结构

```
hero-ability-api/
├── LICENSE                     # 上游 MIT 许可证
├── app/
│   ├── main.py                 # FastAPI 应用
│   ├── db.py                   # SQLite 会话
│   ├── models/                 # Hero / Ability 及 mixins
│   ├── schemas/                # Pydantic 模型
│   ├── crud/                   # 泛型 CRUD 基类
│   └── api/v1/                 # REST 端点
├── tests/                      # pytest 测试
├── scripts/benchmark.py        # 可复现压测
└── docs/
    ├── ERD.md                  # 数据库 ER 图
    ├── ARCHITECTURE.md         # 系统架构简图
    ├── API.md                  # 接口文档
    ├── PERFORMANCE.md          # 性能对比报告
    ├── benchmark_raw.txt       # 压测原始输出
    ├── coverage_report.txt     # 覆盖率原始输出
    └── coverage_html/          # HTML 覆盖率报告
```

## 运行方式

```bash
# 安装依赖（国内镜像）
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple fastapi "sqlalchemy[asyncio]" aiosqlite \
  pytest pytest-cov httpx pydantic-settings uvicorn

# 运行测试并生成覆盖率
python -m pytest tests/ --cov=app --cov-report=term-missing

# 运行压测
python scripts/benchmark.py

# 启动服务
uvicorn app.main:app --reload
```

## 已验证结果

- 9 个测试全部通过
- 覆盖率 92%（291 语句，23 未覆盖），详见 `docs/coverage_report.txt`
- `count()` 优化实测 23.48x，详见 `docs/benchmark_raw.txt`
- 索引优化在当前数据规模下**未证实有效**，如实记录于 `docs/PERFORMANCE.md`

## 能力证明边界说明

本仓库能证明的是：在已有开源项目基础上，能读懂源码、定位问题、做出可验证的改进、编写测试、生成文档与压测数据。

本仓库不能证明的是：从零设计系统的能力。上游的架构设计归功于原作者。如需证明从零设计能力，需要另做原创项目。
