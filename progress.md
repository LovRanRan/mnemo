# Project 1 · `mnemo`(personal-knowledge-api)— Progress Tracker

> 单文件进度板 — Description + Dashboard + Roadmap + Logs + Repo 蓝图 + Hand-write 规矩
> 维护方式:每完成一个 commit,在 Dashboard 更新 Current,在 Logs 追加一行
> Owner: Haichuan · Start: 2026-04-29 · Reference window: Phase 2 收尾(**仅参考,不绑日期**,见 Core Principle #2)

---

## 📌 Project Description

**`mnemo`**(项目类别:personal-knowledge-api)— Phase 2(Backend Engineering Foundation)收官项目。从零搭一个 production-grade 的"个人知识库"后端服务,把 Phase 2 该点亮的 backend 全栈一次过。

**Codename 由来**:`mnemo` 取自 **Mnemosyne**(希腊神话记忆女神,九位 Muse 的母亲),呼应"个人知识库孕育下游产出(Project 2 / 3 / 6 都基于它)"的故事线。与 Project 0 的 `feedscope` 同款"短英文造词"风格,后续项目沿用 `mnemo-` 前缀。

**项目定位**

从 Project 0 `feedscope`(单进程 CLI 异步抓取聚合器)跨到真正的"长跑后端服务" — 多端点 API + 持久化 + 鉴权 + 缓存 + 容器化 + CI/CD + 公网部署。这是简历上"第一个像样的后端项目",也是面试官判断"你能从零搭出一个能上线的 service 吗"的直接证据。

**技术契约**(对应 `final_checklist.md` Project 1 的 11 项 acceptance,全部要拿到)

- **API 层**:FastAPI app + ≥10 endpoints + OpenAPI `/docs`
- **持久化**:PostgreSQL + SQLAlchemy 2.0 async + Alembic 迁移
- **鉴权**:JWT(access + refresh)+ argon2id 密码哈希
- **性能层**:Redis 缓存(≥2 endpoints)+ rate limiting
- **部署层**:Docker Compose(app + PG + Redis)+ Railway 公网可访问
- **工程化**:GitHub Actions CI(ruff + mypy strict + pytest)+ test coverage ≥70%
- **可观测**:`structlog` 结构化日志 + correlation IDs(贯穿 request)
- **文档**:README 带架构图 + 3 条 design decisions

**项目领域**(具体存什么知识)

**RAG-ready knowledge cards**(2026-04-30 锁定 · Commit 0.a)。一个"个人知识卡片"后端 — 用户把读到的论文要点 / 文档片段 / 自己思考凝练成 `KnowledgeCard`(title + body + source_url + source_type + tags),按 tag / 全文 / 来源检索。

**护栏(不可跑题)**:Project 1 **不上向量 / 不上语义搜索**。`KnowledgeCard` 表只存 text + 元数据,**预留** `embedding` 列(nullable,vector(1536) 或 JSONB,二选一在 Commit 2 拍板)+ `chunked: bool` 标记位作为 hooks。Project 1 的 search endpoint 只做 PostgreSQL 全文搜索(`tsvector` + `ts_rank`)或 ILIKE,把 backend 基本功打透。语义搜索 / pgvector / chunking / embedding 计算 — 全部留给 **Project 3 `arxiv-rag`**,届时直接复用这套 schema + 写后台 job。

**贯穿故事(简历讲述)**:Project 1 同步 API → Project 2 事件驱动 ingestion(SQS / Lambda 异步抽 metadata 和 embedding) → Project 3 在同一份 corpus 上做 RAG → Project 6 多 agent 在 corpus 上协作。**同一份知识库,层层加 capability**,不是 4 个孤岛。

**简历差异化**(为什么这个项目不是"又一个 CRUD")

- 用 SQLAlchemy 2.0 async + asyncpg(行业最新写法,不是 1.x sync)
- argon2id 而非 bcrypt(2023+ OWASP 推荐的密码哈希)
- `structlog` + correlation ID(不是裸 `print` / `logging.info`)
- `mypy --strict` 全过(不是没类型 / 选择性类型)
- 100% hand-written production code,面试时能一行行讲为什么这么写

**跨项目衔接**

- ⬅ **Project 0 `feedscope`**:单进程异步 IO + Pydantic + httpx + pytest 已点亮,本项目复用这套基础并扩展到多组件 service。
- ➡ **Project 2 `mnemo-pipeline`**(Phase 2.5,后缀 TBD,可选 `mnemo-pipeline` / `mnemo-events` 等,具体在 Project 2 Commit 0 拍板):**直接在本项目的 API 之上**加 SQS / Lambda / DynamoDB / Terraform,把同步 API 升级成事件驱动管道。命名上承继 **`mnemo-`** 前缀,系列感与上下游关系一目了然。本项目某个 ingestion endpoint(候选:`POST /cards`)会成为 Project 2 的事件入口。

**成功判定**

11 项 acceptance 全勾 + GitHub repo public + Railway 公网 URL live + `final_checklist.md` Project 1 章节全部勾掉。

---

## 🔒 Core Principles(不可让步 · 写在最前面)

1. **Resume-grade ownership — 所有 production code 由 Haichuan 亲手写。**
   Project 1 跟 Project 3-6 一样要进 GitHub / 简历,必须经得起"你这段代码自己写的吗"的追问。覆盖范围:Python(FastAPI 路由 / Pydantic schemas / SQLAlchemy 2.0 async models / Alembic migrations / JWT auth / Redis client / pytest)、`pyproject.toml` / `.env.example` / `.gitignore` / `Dockerfile` / `docker-compose.yml` / `.github/workflows/*.yml`。
   ⚠ **Project 0 的 C 路径破例(Commit 1 配置文件 Claude 越界豁免)在 Project 1 不再适用**。Project 1 起 100% 严格 — 从 Commit 1 第一个文件开始,Claude 默认动作是**给清单 / review**,不是动手写。
   Claude 的角色 = traffic-light review(🟢/🟡/🔴)+ 方向提示 + 概念解释。**只有**在 Haichuan 自己尝试过、能精准描述卡点、且持续超过 15 min 没出口时,才允许 Claude 给最小代码示例(< 10 行)+ 解释为什么这么写。能自己想出来的就**不要**先看答案。
2. **进度按"实际完成"推进,不按日历推进。**
   Roadmap 里的 commit 没有截止线。下一个 commit 的开工条件 = 上一个 commit 真正 done。一个 commit "done" 的判定 = ① 代码/文档落地 ② 跑通验证(`uv run pytest` / `mypy --strict` / `ruff check` / `docker compose up` / 手动 smoke / acceptance 对应最小验证)③ Logs 里有一行记录(含决策点和 lesson)④ `git commit` 已经打。四者缺一不算 done,不进入下一步。

---

## 🚪 New Chat Pickup Protocol(每次开新对话先看这里)

> 目标:新 Claude 实例 3 分钟内恢复全部上下文,**不需要**任何"下一步 checklist 文档"。

按以下顺序读 `progress.md`:

1. **Core Principles**(上一节)— 两条不可让步的规则。
2. **Dashboard**(下一节)— 当前 commit / blocker / next action。**这是"现在状态"的唯一事实源。**
3. **Logs 最近 3–5 行** — 最近发生了什么、做了什么决策、踩了什么坑。
4. **当前 Commit 的 Roadmap 复选框** — 这个 commit 还差什么。

姊妹文档:`README.md`(项目说明,Commit 8 写)、`final_checklist.md`(在 `../../final_checklist.md`,Project 1 acceptance criteria 在那里)、`../project0/progress.md`(Project 0 完结的进度板,可参考结构 + 经验)。

⚠ **不要去找任何"下一步 / pickup checklist"独立小节** — 这类文档一旦不和 Logs 同步就会变成毒源。所有"下一步"信息**只在 Dashboard 的 `Next Action` 字段**。

---

## 🔄 Update Protocol(每次有进度变化必走 · 顺序不可乱)

每次完成一个动作(无论大小),按以下顺序更新本文件。少一步 = 没更新完,下一个 chat 可能误判。

1. **Logs 末尾追加 1 行**(先做 — 历史不可篡改)
   格式:`日期 | commit | ✅/⚠/⏸/📘 内容(含做了什么 + 验证方式 + lesson 或决策点)`。
2. **Dashboard 同步**(再做 — 反映新现在)
   - `Current Commit` 改成新的 in-progress
   - `Overall Progress` 进度块按需重画
   - `Last Activity` 一句话总结刚做完的事(带日期)
   - `Next Action` 写下一个**具体可执行**的动作
   - `Blocker` 如有变化更新
3. **Roadmap** — 关闭的复选框 `[ ]` → `[x]` + 完成日期

> 黄金法则:**Logs append-only · Dashboard 永远是 now 的快照** · 两者必须同一次更新提交。

---

## 📊 Dashboard

| Field                | Value                                                                                                                                                                                                                                                                                                                                                                                  |
| -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Current Commit**   | 🛠 **Commit 1 — 项目脚手架 + FastAPI Hello**(in-progress · pre-coding 全部关闭) |
| **Overall Progress** | ⬜⬜⬜⬜⬜⬜⬜⬜ **0 / 8 commits done**(Commit 0 alignment 完成,不计入 8 个 code commit) |
| **Blocker**          | none |
| **Last Activity**    | 2026-04-30 · 🟢 **1.d + 1.e 双双关闭** — `app/main.py` 11 行 FastAPI hello + Pydantic `HealthResponse` model 写完。验证四连全 🟢:uvicorn 启动、curl `/health` 返回 `{"status":"OK"}`、`mypy --strict app/` Success、`ruff check app/` All passed。Commit 1 还差 1.f git 提交。 |
| **Working Mode**     | **Build · Commit 1 脚手架**。Hand-write 规矩 100% 严格生效 — 从第一个文件起,Claude 默认动作 = 给清单 / 解释 / review,不动手写。配置文件(`pyproject.toml` / `.gitignore` / `.python-version` / `.env.example`)由 Haichuan 自己写,Claude 给结构清单。 |
| **Next Action**      | 1.f — `git init` + first commit:① `git init` ② `git status` 确认 `.venv/` `.mypy_cache/` `.ruff_cache/` `.pytest_cache/` 都不在(`.gitignore` 起作用)③ `git add .` ④ 再 `git status` 看 staging 干净 ⑤ `git commit -m "Commit 1: project scaffolding + FastAPI /health endpoint"`。1.f 完工 → 1.g 由 Claude 同步 progress.md → Commit 1 整个关闭。 |

---

## 🗺️ Roadmap(8 commit 草案 · 按完成推进,不绑日期 · Haichuan review 后定稿)

> ⚠ **草案** — 从 final_checklist Project 1 的 11 项 acceptance criteria 倒推。Haichuan review 后增删改,定稿前不开 Commit 1。

### Commit 0 — Roadmap 对齐 + 选型决策(pre-coding)

- [x] 0.a 选定项目领域(**RAG-ready knowledge cards · 带"Project 1 不上向量"护栏**)→ 决定 domain models + endpoint 形态 ✅ 2026-04-30
- [x] 0.b 选定 GitHub repo codename = **`mnemo`**(Mnemosyne 词根 · 与 `feedscope` 同款短英文造词风格 · Project 2 起后续项目继承 `mnemo-` 前缀) ✅ 2026-04-30
- [x] 0.c review 8-commit 拆分,确认 / 调整 / 拆合 — **as-is 通过**(8 commit 粒度合理,11 项 acceptance 完整映射,2 处弹性预警写进 Logs:Commit 6 / Commit 8 路上沉了允许拆 6a/6b · 8a/8b) ✅ 2026-04-30
- [x] 0.d 技术栈 lock(默认通过):FastAPI · SQLAlchemy 2.0 async · asyncpg · Alembic · Redis · passlib[argon2] · python-jose · structlog · Docker Compose · Railway · uv · ruff · mypy strict · pytest + httpx AsyncClient + pytest-asyncio ✅ 2026-04-30
- [x] 0.e 关 Commit 0,Dashboard 切到 Commit 1 in-progress ✅ 2026-04-30

### Commit 1 — 项目脚手架 + FastAPI Hello

- [x] 1.a Hand-write 严格度确认:Project 1 起 100% 严格(无 C 路径破例)— 已在 Core Principle #1 + Project Description + Hand-write 规矩表三处反复锁死 ✅ 2026-04-30
- [x] 1.b `pyproject.toml` Haichuan 自己写(app 模式无 `[build-system]` · ruff + lint subnode · mypy strict + python_version 3.14 · pytest asyncio_mode auto + testpaths) · 验证三连全 🟢(ruff All passed / mypy Success / `uv sync --extra dev` 38 packages no error) ✅ 2026-04-30
- [x] 1.c `.gitignore`(uv 默认 + `.env` + `.mypy_cache/` `.ruff_cache/` `.pytest_cache/` `.coverage` + `.DS_Store` + IDE)/ `.python-version`(`3.14`)/ `.env.example`(3 占位注释,Commit 2/4/5 启用时各扩格式) ✅ 2026-04-30
- [x] 1.d FastAPI app skeleton:`app/main.py` 11 行 — imports + `app=FastAPI()` + `HealthResponse(BaseModel) status:str` + `@app.get("/health", response_model=HealthResponse) def health() -> HealthResponse: return HealthResponse(status="OK")` ✅ 2026-04-30
- [x] 1.e 验证四连:uvicorn 启动 ✅ / curl `/health` → `{"status":"OK"}` ✅ / `mypy --strict app/` Success in 2 source files ✅ / `ruff check app/` All passed ✅ ✅ 2026-04-30
- [ ] 1.f `git init` + first commit
- [ ] 1.g Logs 追加 + Dashboard 同步

### Commit 2 — SQLAlchemy 2.0 async + Alembic + 领域 models

- [ ] 2.a `app/db.py`:async engine(asyncpg)+ AsyncSession factory + `get_session()` FastAPI dependency
- [ ] 2.b `app/models/`:领域 ORM models(由 Commit 0.a 决定 — 例 User / Note / Tag / NoteTag association)。SQLAlchemy 2.0 declarative 风格 (`Mapped[...]` + `mapped_column(...)`)
- [ ] 2.c Alembic 初始化 + 第一个 migration(create users / notes / tags / note_tags 表)`alembic upgrade head` 跑通
- [ ] 2.d `tests/test_models.py`:基本 CRUD round-trip 测(pytest-asyncio + 临时 SQLite/PG fixture)
- [ ] 2.e Commit message: "Commit 2: SQLAlchemy 2.0 async models + Alembic migration baseline"

### Commit 3 — 领域 endpoints(≥10)+ Pydantic schemas

- [ ] 3.a `app/schemas/`:Pydantic v2 request/response models(NoteCreate / NoteRead / NoteUpdate / TagCreate / TagRead / 等),response_model 严格分离 ORM
- [ ] 3.b `app/routers/notes.py` + `app/routers/tags.py`:endpoint 至少 10 个 — POST/GET-list/GET-one/PATCH/DELETE notes(5)+ POST/GET-list/DELETE tags(3)+ 搜索/分页(2,e.g. `GET /notes?q=&page=&size=` + `GET /notes/by-tag/{tag}`)
- [ ] 3.c 分页统一(skip/limit 或 page/size,选一个)+ 错误响应统一(`HTTPException` + custom handler 返 RFC7807-ish JSON)
- [ ] 3.d `tests/test_notes_api.py` + `tests/test_tags_api.py`:用 `httpx.AsyncClient(transport=ASGITransport(app=app))` in-process 测每条路由(happy + 4xx 分支)
- [ ] 3.e Commit message: "Commit 3: ≥10 endpoints (notes + tags + search) with Pydantic schemas + tests"

### Commit 4 — JWT auth(access + refresh)+ argon2id

- [ ] 4.a `app/security.py`:argon2id 密码哈希(`passlib[argon2]`)+ access token / refresh token 生成与解码(`python-jose`,RS256 或 HS256 可选)
- [ ] 4.b `app/routers/auth.py`:`POST /auth/signup` / `POST /auth/login` / `POST /auth/refresh` / `GET /auth/me`(共 +4,加上 Commit 3 的 ≥10,总 endpoint 数 ≥14)
- [ ] 4.c `get_current_user` FastAPI dependency,protected routes 接入(notes / tags 全部要登录)
- [ ] 4.d 决策点:refresh token 存哪(DB 表 / Redis / opaque token + DB lookup)— 写进 Logs
- [ ] 4.e `tests/test_auth.py`:signup → login → 用 access 调 protected → refresh → 再调。argon2 哈希 round-trip 测
- [ ] 4.f Commit message: "Commit 4: JWT auth (access + refresh) with argon2id"

### Commit 5 — Redis 缓存(≥2 endpoints)+ rate limiting

- [ ] 5.a `app/cache.py`:`redis.asyncio` client + `cache_get` / `cache_set_json` 小封装 + TTL 默认值
- [ ] 5.b 至少 2 个 endpoint 加缓存(候选:`GET /notes`、`GET /notes/{id}`、`GET /tags`)— 缓存键含 user_id 防越权
- [ ] 5.c rate limiting 中间件(`slowapi` 或自写 sliding-window):`/auth/login` 严(防暴力)+ 全局宽
- [ ] 5.d 缓存失效策略:写后失效(POST/PATCH/DELETE 后 invalidate 相关 key)— 决策写进 Logs
- [ ] 5.e `tests/test_cache.py`:第二次 GET 命中缓存(mock Redis 或起 fakeredis)+ rate limit 触发 429
- [ ] 5.f Commit message: "Commit 5: Redis cache on GET endpoints + rate limit middleware"

### Commit 6 — Docker Compose + structlog + 相关 ID

- [ ] 6.a `Dockerfile`:multi-stage(uv install → runtime python:3.14-slim)+ `CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]`
- [ ] 6.b `docker-compose.yml`:`app` + `postgres:16` + `redis:7` + healthchecks + `.env` mount + named volumes
- [ ] 6.c structlog 配置:JSON 输出 + 时间戳 + 服务名 + level
- [ ] 6.d Correlation ID 中间件:从 `X-Request-ID` 读,缺失则生成 uuid4,放进 contextvar,structlog processor 自动注入到每条日志
- [ ] 6.e smoke:`docker compose up` → curl 几条 endpoint 看 JSON 日志带 correlation_id
- [ ] 6.f Commit message: "Commit 6: docker-compose (app + PG + Redis) + structlog + correlation IDs"

### Commit 7 — 测试覆盖率 ≥70% + GitHub Actions CI

- [ ] 7.a `pytest --cov=app --cov-report=term-missing` ≥70%(缺哪补哪)
- [ ] 7.b `.github/workflows/ci.yml`:matrix 跑 ruff + mypy --strict + pytest + coverage,在 PG/Redis service container 上跑
- [ ] 7.c PR / push 触发,失败阻塞合并
- [ ] 7.d README 加 CI badge
- [ ] 7.e Commit message: "Commit 7: pytest coverage ≥70% + GitHub Actions CI"

### Commit 8 — Railway 部署 + README + acceptance 自查

- [ ] 8.a Railway 项目(app + PG plugin + Redis plugin),环境变量配齐,`railway up` 部署
- [ ] 8.b 公网 URL 验证:`/health` 200 / `/docs` Swagger UI 可用 / signup→login→用 token 测一条 protected
- [ ] 8.c README 12 sections(对齐 Project 0):Status / Stack / Architecture(diagram + 3 design decisions)/ Endpoints 表 / Auth flow / Local dev(docker compose)/ Tests + coverage / CI / Deploy(Railway)/ Acceptance checklist 11 项 / Lessons learned / License
- [ ] 8.d `final_checklist.md` Project 1 acceptance 11 项全勾 + 加 GitHub URL + Railway URL
- [ ] 8.e GitHub push + Logs 写 "Project 1 完结"
- [ ] 8.f Commit message: "Commit 8: Railway deploy + README + acceptance self-check (Project 1 done)"

---

## 📁 Repo 目录蓝图(草案)

`/Users/destiny/Desktop/AI_agent_Engineer/Final_checklist/Final_checklist_phase_projects/project1/`(GitHub repo codename TBD,见 Commit 0.b)

```
project1/                                 # local wrapper, GitHub repo 名 TBD
├── pyproject.toml                        # uv + ruff + mypy strict + pytest + pytest-asyncio + pytest-cov
├── .gitignore
├── .python-version                       # 3.14
├── .env.example
├── Dockerfile                            # ★ Commit 6: multi-stage
├── docker-compose.yml                    # ★ Commit 6: app + PG + Redis
├── README.md                             # ★ Commit 8: 12 sections
├── progress.md                           # ← 本文件
├── alembic.ini                           # ★ Commit 2
├── alembic/
│   ├── env.py                            # ★ Commit 2
│   └── versions/                         # ★ Commit 2+: migration files
├── app/
│   ├── __init__.py
│   ├── main.py                           # ★ Commit 1: FastAPI app + middleware wiring
│   ├── config.py                         # ★ Commit 1: Settings (BaseSettings)
│   ├── db.py                             # ★ Commit 2: async engine + session
│   ├── cache.py                          # ★ Commit 5: redis.asyncio client
│   ├── security.py                       # ★ Commit 4: argon2 + JWT
│   ├── logging_config.py                 # ★ Commit 6: structlog + correlation
│   ├── models/                           # ★ Commit 2: SQLAlchemy ORM
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── note.py / tag.py              # 名字按 Commit 0.a 选型定
│   ├── schemas/                          # ★ Commit 3: Pydantic v2
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── note.py
│   └── routers/                          # ★ Commit 3 + 4
│       ├── __init__.py
│       ├── auth.py                       # ★ Commit 4
│       ├── notes.py                      # ★ Commit 3
│       └── tags.py                       # ★ Commit 3
├── tests/
│   ├── __init__.py
│   ├── conftest.py                       # AsyncClient + DB/Redis fixtures
│   ├── test_health.py                    # ★ Commit 1
│   ├── test_models.py                    # ★ Commit 2
│   ├── test_notes_api.py                 # ★ Commit 3
│   ├── test_tags_api.py                  # ★ Commit 3
│   ├── test_auth.py                      # ★ Commit 4
│   └── test_cache.py                     # ★ Commit 5
└── .github/
    └── workflows/
        └── ci.yml                        # ★ Commit 7: ruff + mypy + pytest + coverage
```

---

## ✅ Hand-write 规矩(Project 1 起 **100% 严格** · 与 Core Principle #1 联动)

> Resume-grade reminder:所有"production code"列必须能在面试时一行行讲清楚为什么这么写。Claude 起草的 README 是辅助理解工具,不是最终交付物;关键签名 / model / 算法仍由 Haichuan 亲手写。
>
> ⚠ **Project 0 的 Commit 1 C 路径破例(配置文件 Claude 越界豁免)在 Project 1 不复用**。从 Commit 1 第一个文件起,Claude 默认动作是**给清单 / 解释 / review**,不是"我帮你写"。

| 类型                                                                                          | 谁来写                                                                       |
| --------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| Python 代码(FastAPI 路由 / Pydantic schemas / SQLAlchemy models / Alembic env / JWT / Redis) | **Haichuan**(resume code)                                                    |
| 测试代码(pytest + httpx AsyncClient + pytest-asyncio)                                         | **Haichuan**(resume code)                                                    |
| `pyproject.toml` / `.gitignore` / `.python-version` / `.env.example`                          | **Haichuan**(Claude 给结构清单)                                              |
| `Dockerfile` / `docker-compose.yml`                                                           | **Haichuan**(Claude 给结构清单 + 解释每行)                                  |
| `.github/workflows/ci.yml`                                                                    | **Haichuan**(Claude 给结构清单 + 解释)                                      |
| 目录 mkdir/touch 命令                                                                          | **Haichuan** 执行(Claude 给蓝图)                                            |
| `alembic.ini` / `alembic/env.py`(`alembic init` 生成的样板)                                  | **alembic init 生成 + Haichuan 自己改 async 适配**(Claude 给清单)            |
| `README.md`                                                                                   | **Claude 起草**,Haichuan review + 关键章节(Architecture / Lessons)自己改  |
| `progress.md`(本文件)                                                                        | **Claude 起草**,Haichuan review + maintain                                   |
| `__init__.py`(纯样板,只 `__version__` 或空)                                                 | **Claude 起草**(无业务逻辑,豁免)                                            |

**Code review 三档**:

- 🟢 过 — 一句话 kudos
- 🟡 有问题 — 指问题 + 方向,**不给代码**
- 🔴 卡 > 15 min 且精准描述 — 允许 < 10 行最小修复示例 + 解释

**反 hand-write 的信号**(Claude 会拒绝):

- "帮我写 xxx"
- "给我整个 yyy 的完整代码"
- "我不知道怎么开始,你写个例子"

**触发"给答案"的最小条件**(必须同时满足):

1. Haichuan 已经动手尝试过(贴出错误代码 / 描述思路)
2. 卡点描述精准(不是"不知道怎么写",而是"我想用 X 做 Y,但 Z 报错 / 不通")
3. 持续 > 15 min 真的没出口
   满足后 Claude 给 < 10 行最小修复 + 解释。其他场景一律 traffic-light + 方向。

---

## 📝 Logs

| Timestamp        | Commit | Event                                                                                                                                                                                                                                                                                                                                                                                                          |
| ---------------- | ------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2026-04-29       | 0      | 🟢 **Project 1 启动**。`Final_checklist_phase_projects/project1/` 文件夹建好。Claude 把 Project 0 的 `progress.md` 模板搬过来 + 按 final_checklist Project 1 的 11 项 acceptance 倒推出 8-commit 草案 roadmap。**Hand-write 规矩本次 100% 严格**(Project 0 Commit 1 的 C 路径破例不再复用,从第一个文件起 Claude 不动手写配置)。**Pre-coding alignment 阶段**:等 Haichuan 定 Commit 0.a/b/c 三件事后开 Commit 1。 |
| 2026-04-29       | 0      | 📘 **学习节奏决策 — JIT 现学清单**。**SQLAlchemy 2.0 async + PostgreSQL** 不预热,进 **Commit 2** 边学边写。其他技术栈按"摸过即可 / recipe-style"节奏:FastAPI(Commit 1 前看官方 First Steps + Tutorial 前 6 章)/ JWT + argon2id(Commit 4 前 1.5 小时)/ Redis API(Commit 5 前 1 小时)/ Docker Compose(Commit 6 前 2 小时)/ GitHub Actions YAML + structlog + Railway(各 commit 前 1 小时)。**预期 Commit 2 是 8 个 commit 里节奏最慢的一段** — `Mapped[...]` 新声明式语法、`selectinload` 防 N+1、async session lifetime 都是新坑,典型 typer/asyncio 经验迁移不过来。**Claude 在 Commit 2 切换"concept teacher 加重"模式** — 概念解释 + 踩坑预警可以多展开,代码仍由 Haichuan 自己写,review 三档(🟢/🟡/🔴)不变。 |
| 2026-04-30       | 0      | 🟢 **Commit 0.a 锁定 — 项目领域 = RAG-ready knowledge cards(带护栏)**。决策点:简历讲述贯穿故事(P1 同步 API → P2 事件管道 → P3 RAG → P6 多 agent 在同一份 corpus 上协作)对比 bookmarks 选项强一档。**护栏写进 Project Description**:Project 1 不上向量 / 不上语义搜索,只在 `KnowledgeCard` 表预留 `embedding`(nullable)和 `chunked: bool` hooks,search endpoint 用 PostgreSQL `tsvector` / ILIKE。语义检索留给 Project 3。Roadmap 0.a 已勾。下一步:0.b repo codename。 |
| 2026-04-30       | 0      | 🟢 **Commit 0.b 锁定 — repo codename = `mnemo`**。理由:① 与 `feedscope` 同款"短英文造词"风格,简历放一起成系列;② Mnemosyne(记忆女神 / Muse 之母)有故事可讲,呼应"知识库孕育下游产出"的主线;③ GitHub `LovRanRan/mnemo` 大概率空着。**命名锁系列升级**:原 progress.md 的 "pka = personal-knowledge-api 首字母"被替换为 `mnemo-` 前缀系列,Project 2 暂定 `mnemo-pipeline`(后缀 TBD)。同步更新:本文件标题、Project Description 首段、跨项目衔接段。**TASKS.md Block C Project 2 行同步重命名**。下一步:0.c 8-commit 拆分 review。 |
| 2026-04-30       | 0→1    | 🟢 **Commit 0 关闭 · Commit 1 开启**。0.c review 结论:8-commit 拆分 **as-is 通过**(11 项 acceptance 完整映射,粒度合理)。**2 处弹性预警**(不写进 Roadmap,仅在 Logs 留档):① Commit 6 路上若 Docker / structlog 任一卡 > 1 天,允许拆成 6a(Docker)+ 6b(structlog + RID);② Commit 8 路上若 Railway 配 PG / Redis 卡 > 1 天,允许拆成 8a(部署)+ 8b(README + acceptance)。0.d 技术栈默认 lock 通过。Dashboard 切到 Commit 1 in-progress。下一步 Haichuan:JIT 阅读 FastAPI First Steps + Tutorial 前 6 章(~1h),然后开 1.b 自己写 `pyproject.toml`。 |
| 2026-04-30       | 1      | 📘 **FastAPI JIT 阅读完成**。Claude 出 6 题选择题做 comprehension check,Haichuan 答 3/6。**3 处误解澄清并消化**:① **Q1 ASGI 模型** — uvicorn 不是 reverse proxy,本身就是 HTTP+ASGI server,FastAPI/Starlette 不直接收 HTTP 而是收 ASGI scope/receive/send 三元组(Commit 6 Docker `CMD ["uvicorn",...]` 直接对外、Commit 8 Railway 部署不依赖 nginx 都基于这点);② **Q2 自动校验** — type hint 即契约,失败 422 + 标准错误 JSON,**不需要写冗余 try/except**(Commit 3 endpoint design 直接受影响);③ **Q5 response_model 是输出契约** — `response_model=CardRead` 决定客户端最终看到的 shape,函数 return type hint 不影响序列化,这是**输出层安全护栏**,Commit 4 auth 之后用来掐 password_hash / refresh token 等敏感字段不外泄。1.a 严格度确认 [x]。下一步 1.b:`pyproject.toml`。 |
| 2026-04-30       | 1      | 🟢 **1.b 关闭** — `pyproject.toml` 6 段全到位(无 `[build-system]` app 模式 / 4 core deps / 6 dev deps / `[tool.ruff]` + `[tool.ruff.lint]` 嵌套 / `[tool.mypy] strict=true python_version="3.14"` / `[tool.pytest.ini_options] asyncio_mode="auto" testpaths=["tests"]`)。验证三连全 🟢:`uv run ruff check .` All passed / `uv run mypy --strict .` Success / `uv sync --extra dev` 38 packages resolved 36 checked。**过程教训(写进 retro)**:① 全角逗号 `，` vs ASCII `,` 是中文用户输入法常见坑,贴 TOML / Python 都易踩;② "section header 是分组标签,内容写在下面"这条 TOML 心智模型第一次写要花几次才装上;③ "这次帮我写整个文件,下次我自己写"是骗自己,B 路径破例威慑(写进 Logs 永久承认"自己没写")是有效的 hand-write 守门工具。**1 个待清理**:mypy 检测到 "2 source files",根目录可能还有未删的 .py(`main.py` 必删,第 2 个待 find)。1.c 时一起处理。 |
| 2026-04-30       | 1      | 🟢 **1.c 关闭 + mypy "2 source files" 谜底**。`.gitignore` 加完 5 块分组(Python-generated / venv / Tooling cache / macOS / IDE optional),把 `.mypy_cache/` `.ruff_cache/` `.pytest_cache/` `.coverage` `.DS_Store` 都覆盖。`.python-version` 确认 `3.14`。`.env.example` 创建 — minimal 风格 3 行注释占位(`DATABASE_URL` `REDIS_URL` `JWT_SECRET`),软建议 Commit 2/4/5 启用各 var 时回来补具体格式提示(`postgresql+asyncpg://` 等)。**mypy "2 source files" 谜底**:用户提前建了 `app/__init__.py`(空)+ `app/main.py`(空)跳进 1.d,空 .py 文件让 mypy 通过 strict — 不算 bug,只是顺序乱了点。1.d 还差 `app/main.py` 的 FastAPI app + /health endpoint 实际代码 + 1.e 验证四连。 |

*— end of file · 不要在这之后添加"下一步 checklist"。下一步只写在 Dashboard 的 `Next Action` 字段。*
