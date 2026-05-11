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


| Field                | Value                                                                                                                                                                                                                                                                                                  |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Current Commit**   | ✅**Commit 3 code complete** — schemas + routers + API tests 全绿 / ⏭ 3.e git commit 待打                                                                                                                                                                                                            |
| **Overall Progress** | 🟩🟩🟧⬜⬜⬜⬜⬜**2 / 8 commits done · Commit 3 进度 4/5 sub-tasks(3.e pending)**                                                                                                                                                                                                                     |
| **Blocker**          | none                                                                                                                                                                                                                                                                                                   |
| **Last Activity**    | 2026-05-10 · 🎉**Commit 3 主体完成**。10 个业务 endpoints(cards 7 + tags 3) + Pydantic v2 schemas + API tests 全部就位。用户本地验证三连全绿:`ruff check app tests` All passed / `mypy app tests` Success in 20 source files / `pytest` 19 passed。                                                   |
| **Working Mode**     | **Commit 3 closure**。Hand-write 100% 严格保持:production code + tests 均由 Haichuan 手写,Cowork 只做 review / contract / debug direction。两个关键 lesson 已进入 LEARNINGS:泛型变量名复用导致 mypy 推断冲突;commit 后 expired column 也会在 FastAPI response serialization 时触发 `MissingGreenlet`。 |
| **Next Action**      | **3.e git commit** — 先 `git status --short` 自查 scope,再 `git add app tests pyproject.toml progress.md LEARNINGS.md`,commit message:`Commit 3: card and tag API endpoints with Pydantic schemas and tests`。commit 打完后把 hash 回填到 LEARNINGS 标题。                                            |

---

## 🗺️ Roadmap(8 commit 草案 · 按完成推进,不绑日期 · Haichuan review 后定稿)

> ⚠ **草案** — 从 final_checklist Project 1 的 11 项 acceptance criteria 倒推。Haichuan review 后增删改,定稿前不开 Commit 1。

### Commit 0 — Roadmap 对齐 + 选型决策(pre-coding)

- [X]  0.a 选定项目领域(**RAG-ready knowledge cards · 带"Project 1 不上向量"护栏**)→ 决定 domain models + endpoint 形态 ✅ 2026-04-30
- [X]  0.b 选定 GitHub repo codename = **`mnemo`**(Mnemosyne 词根 · 与 `feedscope` 同款短英文造词风格 · Project 2 起后续项目继承 `mnemo-` 前缀) ✅ 2026-04-30
- [X]  0.c review 8-commit 拆分,确认 / 调整 / 拆合 — **as-is 通过**(8 commit 粒度合理,11 项 acceptance 完整映射,2 处弹性预警写进 Logs:Commit 6 / Commit 8 路上沉了允许拆 6a/6b · 8a/8b) ✅ 2026-04-30
- [X]  0.d 技术栈 lock(默认通过):FastAPI · SQLAlchemy 2.0 async · asyncpg · Alembic · Redis · passlib[argon2] · python-jose · structlog · Docker Compose · Railway · uv · ruff · mypy strict · pytest + httpx AsyncClient + pytest-asyncio ✅ 2026-04-30
- [X]  0.e 关 Commit 0,Dashboard 切到 Commit 1 in-progress ✅ 2026-04-30

### Commit 1 — 项目脚手架 + FastAPI Hello

- [X]  1.a Hand-write 严格度确认:Project 1 起 100% 严格(无 C 路径破例)— 已在 Core Principle #1 + Project Description + Hand-write 规矩表三处反复锁死 ✅ 2026-04-30
- [X]  1.b `pyproject.toml` Haichuan 自己写(app 模式无 `[build-system]` · ruff + lint subnode · mypy strict + python_version 3.14 · pytest asyncio_mode auto + testpaths) · 验证三连全 🟢(ruff All passed / mypy Success / `uv sync --extra dev` 38 packages no error) ✅ 2026-04-30
- [X]  1.c `.gitignore`(uv 默认 + `.env` + `.mypy_cache/` `.ruff_cache/` `.pytest_cache/` `.coverage` + `.DS_Store` + IDE)/ `.python-version`(`3.14`)/ `.env.example`(3 占位注释,Commit 2/4/5 启用时各扩格式) ✅ 2026-04-30
- [X]  1.d FastAPI app skeleton:`app/main.py` 11 行 — imports + `app=FastAPI()` + `HealthResponse(BaseModel) status:str` + `@app.get("/health", response_model=HealthResponse) def health() -> HealthResponse: return HealthResponse(status="OK")` ✅ 2026-04-30
- [X]  1.e 验证四连:uvicorn 启动 ✅ / curl `/health` → `{"status":"OK"}` ✅ / `mypy --strict app/` Success in 2 source files ✅ / `ruff check app/` All passed ✅ ✅ 2026-04-30
- [X]  1.f `git init` + first commit:`db847eb` on `main`(root-commit)· 9 files / 1032 insertions · message "Commit 1: project scaffolding + FastAPI /health endpoint" ✅ 2026-04-30
- [X]  1.g Logs 追加 + Dashboard 同步 ✅ 2026-04-30

### Commit 2 — SQLAlchemy 2.0 async + Alembic + 领域 models

- [X]  2.a `app/config.py`(Pydantic `Settings(BaseSettings)` + `model_config env_file=".env" extra="ignore"` + `# type: ignore[call-arg]`)+ `app/db.py`(`create_async_engine` + `async_sessionmaker(expire_on_commit=False, class_=AsyncSession)` + `class Base(DeclarativeBase)` + `get_session() -> AsyncGenerator[AsyncSession]`)。验证:mypy --strict 4 source files Success / ruff All passed / 真·连接 smoke `SELECT 1 -> 1` ✅ ✅ 2026-04-30
- [X]  2.b `app/models/`:User / Card / Tag / CardTag association 4 个 ORM models 全部完工(里程碑 1-4 全 🟢)。SQLAlchemy 2.0 declarative `Mapped[...]` + `mapped_column(...)` + Pattern 1-6(列声明 / 表名 / FK / relationship / 关联表 / server_default+onupdate)+ `__table_args__ + UniqueConstraint("user_id","name", name="uq_tag_user_name")`(per-user tag unique)。0.a 護栏严守 — embedding 列完全不建,只 `chunked: bool default=False` hook 给 Project 2 / 3 用。schema 核对全对位:users/cards/tags/card_tags = 4/9/4/2 列。ruff per-file-ignore 兜住 UP037 forward ref 引号误报。**学习深度**:用户问了 6 个深度概念题(ORM 模型用途 / Mapped+mapped_column 双层 / 何时用 Mapped / 关联表本质 / TYPE_CHECKING 双面 boolean / __table_args__ + UniqueConstraint / secondary= 中介路径 / __all__ 与字符串清单),全部内化,resume code 讲述钩子已具备。✅ 2026-04-30
- [X]  2.c Alembic 初始化 + 第一个 migration `5f1223e4a2e2_create_users_cards_tags_card_tags_tables`。env.py 改造为 SQLAlchemy 官方 async pattern(`do_run_migrations` sync + `run_async_migrations` async + `connection.run_sync` 桥),DATABASE_URL 从 `app.config.settings` 注入(alembic.ini 留空)。autogenerate 一次过识别 4 张表 + 所有约束(PK/FK CASCADE/ix index/`uq_tag_user_name` 联合 unique),`alembic upgrade head` 真·建表跑通,`\dt` 5 表全在,`\d cards` `\d tags` schema 完整。注:`chunked` 用 client-side `default=False`(无 server_default)— design note 留给 Project 2 raw SQL ingest 时再加 server_default。 ✅ 2026-04-30
- [X]  2.d `tests/conftest.py`(async engine + per-test session + TRUNCATE cleanup)+ `tests/test_models.py` 4 个 round-trip 测:User CRUD / Card+User FK relationship / Card-Tag 多对多 / `UniqueConstraint` 触发 IntegrityError。pytest 4 passed / mypy --strict 3 source files Success / ruff All passed。**学习深度**:用户问了 commit/flush 区别 / db.refresh 用法 / eager-load vs lazy-load N+1 问题。**过程坑(进 retro)**:① fixture `loop_scope="session"` 导致跨 event loop 访问 connection 崩(改 function-scoped 解决)② `card.tags.append(...)` 触发 async lazy load `MissingGreenlet`(改成 Card 构造时 `tags=[tag1, tag2]` 解决)③ 同 `tags=[...]` 后又 append 会重复 + 撞复合 PK,删 append 解决。**Project 1 选 SQLAlchemy 2.0 + async 的实战价值之一**:async 把 lazy load 这种"隐性性能炸弹"在写代码阶段强制显式化。 ✅ 2026-04-30
- [X]  2.e git commit `a35d2c5` on main · message "Commit 2: SQLAlchemy 2.0 async models + Alembic migration baseline" ✅ 2026-04-30

### Commit 3 — 领域 endpoints(≥10)+ Pydantic schemas

- [X]  3.a `app/schemas/`:Pydantic v2 request/response models 全 5 个就位 — CardCreate(5 字段,客户端可决字段过滤)/ CardRead(`from_attributes=True` + 10 字段含 nested `tags: list[TagRead]=[]`)/ CardUpdate(全字段 `T \| None = Field(default=None,...)` + `tag_ids` 三态语义 None/[]/[1,2])/ TagCreate(只 `name`,user_id 来自 auth · IDOR 护栏)/ TagRead(`from_attributes=True` + 4 字段)。`__init__.py` 统一导出。验证三连全 🟢 ✅ 2026-05-02
- [X]  3.b `app/routers/cards.py` + `app/routers/tags.py`:endpoint 至少 10 个 — cards 7 个(POST / GET-list / GET-one / PATCH / DELETE / search / by-tag)+ tags 3 个(POST / GET-list / DELETE)。所有读 card 的 response path 用 `selectinload(Card.tags)` 避免 nested `tags` 序列化时 async lazy load。✅ 2026-05-10
- [X]  3.c 分页统一为 `skip` / `limit`(`Query(default=0, ge=0)` + `Query(default=20, ge=1, le=100)`);错误响应统一使用 FastAPI `HTTPException` 默认 JSON(`{"detail": ...}`),custom RFC7807 handler 暂不引入,避免 Commit 3 为形式增加抽象。✅ 2026-05-10
- [X]  3.d `tests/test_cards_api.py` + `tests/test_tags_api.py`:用 `httpx.AsyncClient(transport=ASGITransport(app=app))` + dependency override in-process 测 API。覆盖 tags 4 tests + cards 11 tests + models 4 tests,本地验证 `pytest` 19 passed / `mypy` 20 source files clean / ruff clean。✅ 2026-05-10
- [X]  3.e Commit message: "Commit 3: ≥10 endpoints (cards + tags + search) with Pydantic schemas + tests"

### Commit 4 — JWT auth(access + refresh)+ argon2id

- [ ]  4.a `app/security.py`:argon2id 密码哈希(`passlib[argon2]`)+ access token / refresh token 生成与解码(`python-jose`,RS256 或 HS256 可选)
- [ ]  4.b `app/routers/auth.py`:`POST /auth/signup` / `POST /auth/login` / `POST /auth/refresh` / `GET /auth/me`(共 +4,加上 Commit 3 的 ≥10,总 endpoint 数 ≥14)
- [ ]  4.c `get_current_user` FastAPI dependency,protected routes 接入(cards / tags 全部要登录)
- [ ]  4.d 决策点:refresh token 存哪(DB 表 / Redis / opaque token + DB lookup)— 写进 Logs
- [ ]  4.e `tests/test_auth.py`:signup → login → 用 access 调 protected → refresh → 再调。argon2 哈希 round-trip 测
- [ ]  4.f Commit message: "Commit 4: JWT auth (access + refresh) with argon2id"

### Commit 5 — Redis 缓存(≥2 endpoints)+ rate limiting

- [ ]  5.a `app/cache.py`:`redis.asyncio` client + `cache_get` / `cache_set_json` 小封装 + TTL 默认值
- [ ]  5.b 至少 2 个 endpoint 加缓存(候选:`GET /cards`、`GET /cards/{id}`、`GET /tags`)— 缓存键含 user_id 防越权
- [ ]  5.c rate limiting 中间件(`slowapi` 或自写 sliding-window):`/auth/login` 严(防暴力)+ 全局宽
- [ ]  5.d 缓存失效策略:写后失效(POST/PATCH/DELETE 后 invalidate 相关 key)— 决策写进 Logs
- [ ]  5.e `tests/test_cache.py`:第二次 GET 命中缓存(mock Redis 或起 fakeredis)+ rate limit 触发 429
- [ ]  5.f Commit message: "Commit 5: Redis cache on GET endpoints + rate limit middleware"

### Commit 6 — Docker Compose + structlog + 相关 ID

- [ ]  6.a `Dockerfile`:multi-stage(uv install → runtime python:3.14-slim)+ `CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]`
- [ ]  6.b `docker-compose.yml`:`app` + `postgres:16` + `redis:7` + healthchecks + `.env` mount + named volumes
- [ ]  6.c structlog 配置:JSON 输出 + 时间戳 + 服务名 + level
- [ ]  6.d Correlation ID 中间件:从 `X-Request-ID` 读,缺失则生成 uuid4,放进 contextvar,structlog processor 自动注入到每条日志
- [ ]  6.e smoke:`docker compose up` → curl 几条 endpoint 看 JSON 日志带 correlation_id
- [ ]  6.f Commit message: "Commit 6: docker-compose (app + PG + Redis) + structlog + correlation IDs"

### Commit 7 — 测试覆盖率 ≥70% + GitHub Actions CI

- [ ]  7.a `pytest --cov=app --cov-report=term-missing` ≥70%(缺哪补哪)
- [ ]  7.b `.github/workflows/ci.yml`:matrix 跑 ruff + mypy --strict + pytest + coverage,在 PG/Redis service container 上跑
- [ ]  7.c PR / push 触发,失败阻塞合并
- [ ]  7.d README 加 CI badge
- [ ]  7.e Commit message: "Commit 7: pytest coverage ≥70% + GitHub Actions CI"

### Commit 8 — Railway 部署 + README + acceptance 自查

- [ ]  8.a Railway 项目(app + PG plugin + Redis plugin),环境变量配齐,`railway up` 部署
- [ ]  8.b 公网 URL 验证:`/health` 200 / `/docs` Swagger UI 可用 / signup→login→用 token 测一条 protected
- [ ]  8.c README 12 sections(对齐 Project 0):Status / Stack / Architecture(diagram + 3 design decisions)/ Endpoints 表 / Auth flow / Local dev(docker compose)/ Tests + coverage / CI / Deploy(Railway)/ Acceptance checklist 11 项 / Lessons learned / License
- [ ]  8.d `final_checklist.md` Project 1 acceptance 11 项全勾 + 加 GitHub URL + Railway URL
- [ ]  8.e GitHub push + Logs 写 "Project 1 完结"
- [ ]  8.f Commit message: "Commit 8: Railway deploy + README + acceptance self-check (Project 1 done)"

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
│   ├── models/                           # ★ Commit 2: SQLAlchemy ORM (knowledge cards · 0.a 锁定)
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── card.py                       # Card + CardTag association
│   │   └── tag.py
│   ├── schemas/                          # ★ Commit 3: Pydantic v2
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── card.py
│   │   └── tag.py
│   └── routers/                          # ★ Commit 3 + 4
│       ├── __init__.py
│       ├── auth.py                       # ★ Commit 4
│       ├── cards.py                      # ★ Commit 3
│       └── tags.py                       # ★ Commit 3
├── tests/
│   ├── __init__.py
│   ├── conftest.py                       # AsyncClient + DB/Redis fixtures
│   ├── test_health.py                    # ★ Commit 1
│   ├── test_models.py                    # ★ Commit 2
│   ├── test_cards_api.py                 # ★ Commit 3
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


| 类型                                                                                         | 谁来写                                                                   |
| -------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| Python 代码(FastAPI 路由 / Pydantic schemas / SQLAlchemy models / Alembic env / JWT / Redis) | **Haichuan**(resume code)                                                |
| 测试代码(pytest + httpx AsyncClient + pytest-asyncio)                                        | **Haichuan**(resume code)                                                |
| `pyproject.toml` / `.gitignore` / `.python-version` / `.env.example`                         | **Haichuan**(Claude 给结构清单)                                          |
| `Dockerfile` / `docker-compose.yml`                                                          | **Haichuan**(Claude 给结构清单 + 解释每行)                               |
| `.github/workflows/ci.yml`                                                                   | **Haichuan**(Claude 给结构清单 + 解释)                                   |
| 目录 mkdir/touch 命令                                                                        | **Haichuan** 执行(Claude 给蓝图)                                         |
| `alembic.ini` / `alembic/env.py`(`alembic init` 生成的样板)                                  | **alembic init 生成 + Haichuan 自己改 async 适配**(Claude 给清单)        |
| `README.md`                                                                                  | **Claude 起草**,Haichuan review + 关键章节(Architecture / Lessons)自己改 |
| `progress.md`(本文件)                                                                        | **Claude 起草**,Haichuan review + maintain                               |
| `__init__.py`(纯样板,只 `__version__` 或空)                                                  | **Claude 起草**(无业务逻辑,豁免)                                         |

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


| Timestamp  | Commit      | Event                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| ---------- | ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 2026-04-29 | 0           | 🟢**Project 1 启动**。`Final_checklist_phase_projects/project1/` 文件夹建好。Claude 把 Project 0 的 `progress.md` 模板搬过来 + 按 final_checklist Project 1 的 11 项 acceptance 倒推出 8-commit 草案 roadmap。**Hand-write 规矩本次 100% 严格**(Project 0 Commit 1 的 C 路径破例不再复用,从第一个文件起 Claude 不动手写配置)。**Pre-coding alignment 阶段**:等 Haichuan 定 Commit 0.a/b/c 三件事后开 Commit 1。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| 2026-04-29 | 0           | 📘**学习节奏决策 — JIT 现学清单**。**SQLAlchemy 2.0 async + PostgreSQL** 不预热,进 **Commit 2** 边学边写。其他技术栈按"摸过即可 / recipe-style"节奏:FastAPI(Commit 1 前看官方 First Steps + Tutorial 前 6 章)/ JWT + argon2id(Commit 4 前 1.5 小时)/ Redis API(Commit 5 前 1 小时)/ Docker Compose(Commit 6 前 2 小时)/ GitHub Actions YAML + structlog + Railway(各 commit 前 1 小时)。**预期 Commit 2 是 8 个 commit 里节奏最慢的一段** — `Mapped[...]` 新声明式语法、`selectinload` 防 N+1、async session lifetime 都是新坑,典型 typer/asyncio 经验迁移不过来。**Claude 在 Commit 2 切换"concept teacher 加重"模式** — 概念解释 + 踩坑预警可以多展开,代码仍由 Haichuan 自己写,review 三档(🟢/🟡/🔴)不变。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| 2026-04-30 | 0           | 🟢**Commit 0.a 锁定 — 项目领域 = RAG-ready knowledge cards(带护栏)**。决策点:简历讲述贯穿故事(P1 同步 API → P2 事件管道 → P3 RAG → P6 多 agent 在同一份 corpus 上协作)对比 bookmarks 选项强一档。**护栏写进 Project Description**:Project 1 不上向量 / 不上语义搜索,只在 `KnowledgeCard` 表预留 `embedding`(nullable)和 `chunked: bool` hooks,search endpoint 用 PostgreSQL `tsvector` / ILIKE。语义检索留给 Project 3。Roadmap 0.a 已勾。下一步:0.b repo codename。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| 2026-04-30 | 0           | 🟢**Commit 0.b 锁定 — repo codename = `mnemo`**。理由:① 与 `feedscope` 同款"短英文造词"风格,简历放一起成系列;② Mnemosyne(记忆女神 / Muse 之母)有故事可讲,呼应"知识库孕育下游产出"的主线;③ GitHub `LovRanRan/mnemo` 大概率空着。**命名锁系列升级**:原 progress.md 的 "pka = personal-knowledge-api 首字母"被替换为 `mnemo-` 前缀系列,Project 2 暂定 `mnemo-pipeline`(后缀 TBD)。同步更新:本文件标题、Project Description 首段、跨项目衔接段。**TASKS.md Block C Project 2 行同步重命名**。下一步:0.c 8-commit 拆分 review。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| 2026-04-30 | 0→1        | 🟢**Commit 0 关闭 · Commit 1 开启**。0.c review 结论:8-commit 拆分 **as-is 通过**(11 项 acceptance 完整映射,粒度合理)。**2 处弹性预警**(不写进 Roadmap,仅在 Logs 留档):① Commit 6 路上若 Docker / structlog 任一卡 > 1 天,允许拆成 6a(Docker)+ 6b(structlog + RID);② Commit 8 路上若 Railway 配 PG / Redis 卡 > 1 天,允许拆成 8a(部署)+ 8b(README + acceptance)。0.d 技术栈默认 lock 通过。Dashboard 切到 Commit 1 in-progress。下一步 Haichuan:JIT 阅读 FastAPI First Steps + Tutorial 前 6 章(~1h),然后开 1.b 自己写 `pyproject.toml`。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| 2026-04-30 | 1           | 📘**FastAPI JIT 阅读完成**。Claude 出 6 题选择题做 comprehension check,Haichuan 答 3/6。**3 处误解澄清并消化**:① **Q1 ASGI 模型** — uvicorn 不是 reverse proxy,本身就是 HTTP+ASGI server,FastAPI/Starlette 不直接收 HTTP 而是收 ASGI scope/receive/send 三元组(Commit 6 Docker `CMD ["uvicorn",...]` 直接对外、Commit 8 Railway 部署不依赖 nginx 都基于这点);② **Q2 自动校验** — type hint 即契约,失败 422 + 标准错误 JSON,**不需要写冗余 try/except**(Commit 3 endpoint design 直接受影响);③ **Q5 response_model 是输出契约** — `response_model=CardRead` 决定客户端最终看到的 shape,函数 return type hint 不影响序列化,这是**输出层安全护栏**,Commit 4 auth 之后用来掐 password_hash / refresh token 等敏感字段不外泄。1.a 严格度确认 [x]。下一步 1.b:`pyproject.toml`。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| 2026-04-30 | 1           | 🟢**1.b 关闭** — `pyproject.toml` 6 段全到位(无 `[build-system]` app 模式 / 4 core deps / 6 dev deps / `[tool.ruff]` + `[tool.ruff.lint]` 嵌套 / `[tool.mypy] strict=true python_version="3.14"` / `[tool.pytest.ini_options] asyncio_mode="auto" testpaths=["tests"]`)。验证三连全 🟢:`uv run ruff check .` All passed / `uv run mypy --strict .` Success / `uv sync --extra dev` 38 packages resolved 36 checked。**过程教训(写进 retro)**:① 全角逗号 `，` vs ASCII `,` 是中文用户输入法常见坑,贴 TOML / Python 都易踩;② "section header 是分组标签,内容写在下面"这条 TOML 心智模型第一次写要花几次才装上;③ "这次帮我写整个文件,下次我自己写"是骗自己,B 路径破例威慑(写进 Logs 永久承认"自己没写")是有效的 hand-write 守门工具。**1 个待清理**:mypy 检测到 "2 source files",根目录可能还有未删的 .py(`main.py` 必删,第 2 个待 find)。1.c 时一起处理。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| 2026-04-30 | 1           | 🟢**1.c 关闭 + mypy "2 source files" 谜底**。`.gitignore` 加完 5 块分组(Python-generated / venv / Tooling cache / macOS / IDE optional),把 `.mypy_cache/` `.ruff_cache/` `.pytest_cache/` `.coverage` `.DS_Store` 都覆盖。`.python-version` 确认 `3.14`。`.env.example` 创建 — minimal 风格 3 行注释占位(`DATABASE_URL` `REDIS_URL` `JWT_SECRET`),软建议 Commit 2/4/5 启用各 var 时回来补具体格式提示(`postgresql+asyncpg://` 等)。**mypy "2 source files" 谜底**:用户提前建了 `app/__init__.py`(空)+ `app/main.py`(空)跳进 1.d,空 .py 文件让 mypy 通过 strict — 不算 bug,只是顺序乱了点。1.d 还差 `app/main.py` 的 FastAPI app + /health endpoint 实际代码 + 1.e 验证四连。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| 2026-04-30 | 1           | 🎉**Commit 1 整个关闭** — 1.d 写 `app/main.py`(11 行:imports + `app=FastAPI()` + `HealthResponse(BaseModel)` + `@app.get("/health", response_model=HealthResponse)` 同步 def + 返回 `HealthResponse(status="OK")`)。1.e 验证四连全 🟢(uvicorn 启动 / curl `/health` → `{"status":"OK"}` / `mypy --strict app/` Success in 2 source files / `ruff check app/` All passed)。1.f `git init` + first commit:**hash `db847eb` on `main`(root-commit),9 files / 1032 insertions**,`.gitignore` 工作如预期,`.venv/` `.mypy_cache/` `.ruff_cache/` `.pytest_cache/` 全被挡住。**两个 hand-write 微注**(均未阻塞):① `FastAPI()` 没传 `title=` `version=` kwargs,`/docs` 显示默认 "FastAPI"(以后 README 截图前可以补);② `status="OK"` 大写 vs 小写 `"ok"` 是风格问题,HTTP 200 OK 风格也 OK。**housekeeping sweep**:Roadmap §Commit 2/3/4/5 + Repo 蓝图把 "notes" 占位术语统一改成 "cards"(对齐 0.a knowledge cards 决策),class 用 `Card`,URL 用 `/cards`,table 用 `cards`。下一步:Commit 2 kickoff(SQLAlchemy 2.0 async + Alembic + 领域 models)。                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| 2026-04-30 | 2           | 🟢**2.a 关闭** — `app/config.py`(Pydantic `Settings(BaseSettings)` + `model_config env_file=".env" extra="ignore"` + `# type: ignore[call-arg]` 兜 Pylance/mypy 对 BaseSettings 构造的误报)+ `app/db.py`(`create_async_engine` + `async_sessionmaker(expire_on_commit=False, class_=AsyncSession)` + `Base(DeclarativeBase)` + `get_session() -> AsyncGenerator[AsyncSession]`)。Pre-flight:`brew install postgresql@16` + `createdb mnemo` + `pyproject.toml` 加 sqlalchemy[asyncio]/asyncpg/alembic 3 个 deps。验证三连:mypy --strict 4 source files Success / ruff All passed / **真·连接 smoke**(`asyncio.run` + `engine.connect()` + `SELECT 1`)→ `connected, SELECT 1 -> 1`。**3 个过程坑(进 retro)**:① 用户把 `.env.example` 内容复制进 `.env`,所有 DATABASE_URL 行还 `#` 注释着;② 行内 `DATABASE_URL=` 写了两遍;③ 从 chat 复制 `destiny@localhost` 时被 markdown 自动加了 `[X](mailto:X)` 装饰,粘贴进 `.env` 直接污染 URL。**永久教训**:`.env` 文件**绝不能从 chat 复制粘贴**,必须在编辑器里手动输入或用 `printf 'KEY=value\n' > .env`(单引号 + printf 绕过 shell / chat 任何解释)。SQLAlchemy URL parser 比较宽松,接受了垃圾 hostname,**engine 创建假阳性,只有真发 SQL 才暴露** — 也就是必须用真·连接 smoke 而不是 import-only smoke 才能抓到这种 bug。                                                                                                                                                                                                                                                 |
| 2026-04-30 | 2           | 🟢**2.b 整段关闭** — User / Card / Tag / CardTag association 4 个 ORM models 全部完工(里程碑 1-4 全 🟢)。SQLAlchemy 2.0 declarative `Mapped[...]` + `mapped_column(...)` + Pattern 1-6(列声明 / `__tablename__` / FK + ondelete CASCADE / relationship + back_populates + cascade=all,delete-orphan / 关联表 Table 对象 / server_default+onupdate)+ `__table_args__ + UniqueConstraint("user_id","name", name="uq_tag_user_name")`(per-user tag unique)。0.a 護栏严守 — embedding 列完全不建,只 `chunked: bool default=False` hook 给 Project 2 / 3 用。schema 核对全对位:users/cards/tags/card_tags = 4/9/4/2 列。ruff `[tool.ruff.lint.per-file-ignores] "app/models/*.py" = ["UP037"]` 兜住 ruff 对 TYPE_CHECKING-only forward ref 引号的误报(SQLAlchemy 2.0 declarative + TYPE_CHECKING 已知缝隙)。**学习深度**:用户问了 6 个深度概念题(ORM 模型用途 / Mapped+mapped_column 双层设计 / 何时用 Mapped vs 普通 annotation / 关联表 Table 对象本质 / TYPE_CHECKING 双面 boolean / `__table_args__` + UniqueConstraint / `secondary=` 中介路径 / `__all__` 与字符串清单),全部内化,resume code 讲述钩子已具备。**过程教训**:用户跳过"一次一个文件"指令,在写完 user.py 之前就建了 card.py / tag.py / __init__.py 空文件 — 导致一波 ruff F401 噪音 + mypy attr-defined,需要清空文件再回头逐个写。**未来约束**:严格"先 review 一个文件,过了再开下一个",不批量跳跃。                                                                                                                                                       |
| 2026-04-30 | 2           | 🎉**2.c 整段关闭** — Alembic 全链路通。`alembic init alembic` + env.py 改造为 SQLAlchemy 官方 async pattern(3 函数 sandwich:`do_run_migrations` sync + `run_async_migrations` async + `run_migrations_online` sync 入口 + `connection.run_sync` 桥)+ DATABASE_URL 从 `app.config.settings` 注入(alembic.ini `sqlalchemy.url=` 留空,**不进 git**)。第一个 migration `5f1223e4a2e2_create_users_cards_tags_card_tags_tables` autogenerate **一次过**(识别 4 张表 + 所有约束:`unique=True, index=True` 合并成 unique index、`__table_args__` 的 UniqueConstraint 显式 name 保留、FK ondelete CASCADE 透传到 DB 层)。ruff `--fix` 自动改 migration 文件的旧式 typing(`Union[X,Y]` → `X                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| 2026-04-30 | 2           | 🟢**2.d 整段关闭** — `tests/conftest.py`(async engine + per-test session + TRUNCATE RESTART IDENTITY CASCADE cleanup)+ `tests/test_models.py` 4 个 round-trip 测:User CRUD / Card+User FK relationship / Card-Tag 多对多(`tags=[tag1, tag2]` 构造时赋值)/ `UniqueConstraint` 触发 IntegrityError。pytest 4 passed / mypy --strict 3 source files Success(每个 test 加 `-> None`)/ ruff All passed。`createdb mnemo_test` + `DATABASE_URL=postgresql+asyncpg://...mnemo_test uv run alembic upgrade head` 把生产 schema 复制到测试库。**学习深度**:用户问了 commit/flush 区别 / db.refresh 用法 / eager-load vs lazy-load N+1 问题 / `MappedAsDataclass` 的 IDE 提示话题(Project 1 不引入,后续可选)。**3 个真坑(进 retro)**:① fixture `loop_scope="session"` 导致跨 event loop 访问 connection 崩(`Task got Future attached to a different loop` + `cannot perform operation: another operation is in progress`)— Fix:删 `loop_scope/scope` kwargs,改 function-scoped engine(每测试新建 + dispose,~50ms 开销可忽略);② `card.tags.append(tag)` 在新 Card 对象上触发 async lazy load `MissingGreenlet`(SQLAlchemy 想"先查这张 card 有几个 tag"才 append)— Fix:Card 构造时 `tags=[tag1, tag2]` kwarg 直接赋值 in-memory;③ 同 `tags=[...]` 后又 append 会重复 + 撞 card_tags 复合 PK IntegrityError — Fix:删掉 append 行。**Project 1 选 SQLAlchemy 2.0 + async 的实战价值之一**:async 把 lazy load 这种"隐性性能炸弹"在写代码阶段就强制显式化(MissingGreenlet 抛在脸上),逼你用 selectinload eager load,N+1 永久消失。 |
| 2026-04-30 | 2           | 🎉**Commit 2 整段关闭** — git commit `a35d2c5` on main · message `"Commit 2: SQLAlchemy 2.0 async models + Alembic migration baseline"` · 8 commit 中**最重的一段**完工。Project 1 进度 2 / 8(25%)。**总学习闭环**:用户问了 ~10 个深度概念题(Mapped 双层设计 / TYPE_CHECKING / `__table_args__` / secondary / commit vs flush / refresh / lazy vs eager load / N+1 / `__all__` / config.py 用途)全部内化,resume soundbites 全部就位。**永久肌肉记忆**(进未来面试故事):TOML 心智模型 / `.env` 不能 chat 复制 / async lazy load 禁忌 / `tags=[...]` vs append / event loop scope / FK target 字符串拼写。下一步 Commit 3 kickoff(领域 endpoints ≥10 + Pydantic schemas)— 中等重量,休整后开。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| 2026-04-30 | 2→3        | 📘**LEARNINGS.md 协议引入 + Logs 历史补全**。新建 `LEARNINGS.md`(append-only,每 commit 关闭时追加 4 节固定结构:🧠 Concepts internalized / ⚠️ Gotchas debugged / 💼 Interview soundbites / 📚 Sources optional),retroactive 填入 Commit 1(5 concepts + 3 gotchas + 3 soundbites)+ Commit 2(12 concepts + 6 gotchas + 5 soundbites + 4 sources)。CLAUDE.md 4 处更新落锁协议:§1.5 目录结构、§2 单项目文件路由、§3 触发词加"关 Commit N"行、§4 硬规则第 9 条"每个 commit 关闭必须更新 LEARNINGS.md,跳一次就会跳第二次"。git commit `c266f33` on main: `"docs: introduce LEARNINGS.md per-commit reflection log"`。**用户抓到一个真错**:Commit 2 期间 Dashboard 一直在更新但 **Logs 表 5 个关键节点没追加**(2.a/b/c/d/e + Commit 2 closure)— 违反 progress.md `🔄 Update Protocol` 第一条"先做 Logs append-only"。原因:concept teacher 加重模式下回复信息密度高,Logs append 这步被 Dashboard sync 取代了视觉占用。**永久教训**:Update Protocol 顺序铁律 — Logs 总在 Dashboard **之前**,跨多步骤 commit 也要每个 sub-task 关闭时立刻 append Logs,不能延迟批处理。本次 6 条 entry 一并补全。                                                                                                                                                                                                                                                                                                                                                                                                                          |
| 2026-05-02 | 3           | 🟢**Commit 3 kickoff**。Dashboard 切到 Commit 3 in-progress,TASKS.md Block C Project 1 行同步。本 commit 范围:`app/schemas/`(Pydantic v2 CardCreate/CardRead/CardUpdate + TagCreate/TagRead)+ `app/routers/cards.py` + `app/routers/tags.py` ≥10 endpoints + 分页统一 + 错误响应 + tests。**预估难度**:中等(比 Commit 2 轻一档,无 async lazy-load 这类隐性炸弹)。**JIT refresh 清单**(~30min,不要超):① Pydantic v2 `model_config` + `Field(...)` + `from_attributes=True` ORM mode 5min;② FastAPI Bigger Applications(`APIRouter` + `prefix` + `tags` + `dependencies`)10min,你 Commit 1 前的 tutorial 应该看过,只 refresh router 模式;③ httpx `AsyncClient(transport=ASGITransport(app=app))` in-process 测套路 5min;④ FastAPI `HTTPException` + `Query(...)` 默认值 + `Path(...)` 校验 10min。**护栏**:① 严格"先 review 一个文件,过了再开下一个"(Commit 2 跳跃建空文件被 ruff F401 噪音咬过)② Hand-write 100% 严格 — Claude 给字段清单 / endpoint contract / 测试场景表,不写 Python ③ 0.a 护栏继续 — 不上向量,search endpoint 用 PostgreSQL `tsvector` 或 ILIKE。**第一个微步骤**:3.a 的 `app/schemas/card.py`(3 个 model),review 通过后开 `tag.py`。                                                                                                                                                                                                                                                                                                                                                        |
| 2026-05-02 | 3           | 📘**JIT refresh 完成 + 8 题 comprehension check 6/8**。Pydantic v2 全对(4/4) — `model_validate_json` 走 FastAPI 内部 / `field: T | None` vs `field: T | None = None` required 区别 / `default_factory=list` 是唯一安全写法 / **`exclude_unset=True` 才是 PATCH 唯一正确写法**(`exclude_none=True` 会误杀客户端显式 set null 的字段,这条进 LEARNINGS soundbite)。错的 2 题:Q6 router prefix 拼接而非冲突(`include_router(prefix="/api/v1")` + `APIRouter(prefix="/cards")` = `/api/v1/cards`,API 版本化标准模式) + Q7 `Query(...)` 只在需要约束时用(类型 hint + 默认值就够,FastAPI 自动判定 query 参数)。两条都内化。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| 2026-05-02 | 3           | 🟡**3.a-1 `card.py` 第一稿 2 个真 bug**(ruff/mypy 都抓不到,runtime 才炸):① `tags_id` typo 应为 `tag_ids`(复数 list → ids 复数,语义一致性);② `CardUpdate.title` 和 `body` 漏 `default=None` → 实际 required,违反 PATCH partial update 语义。**Q2 内化的实战兑现**:`Field(min_length=1, max_length=200)` 不带 `default=` 等于 required,Pydantic 类型系统对 `Field()` 内部默认是不透明的,**只能 runtime 验证**。**永久教训**:写 Update schema 后必须 `model_validate({})` 或 `Model()` 自测能否全省略,否则 PATCH 端点会全员 422。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| 2026-05-02 | 3           | 🟢**3.a-1 `card.py` 二稿 PASS**。3 个 model 全对位:`CardCreate(title='t', body='b')` ✅ 默认值正常(`tag_ids=[]` 从 `default_factory`)/ `CardUpdate()` ✅ 真 partial update / `CardUpdate(title='only title')` ✅ 单字段更新其他保持 None。Q4 `exclude_unset=True` + Q2 `default=None` 双内化在 Update schema 上完整兑现。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| 2026-05-02 | 3           | 🟢**3.a-2 `tag.py` zero feedback PASS**。模式跟 card.py 一致(TagCreate 1 字段 / TagRead `from_attributes=True` + 4 字段 含 created_at)。**学习深度**:用户问"为什么 Create/Update 不用 `from_attributes=True` 但 Read 需要" → 内化心智模型 = "from_attributes 不是关于 input/output,是关于 Pydantic 构造时数据从 dict 还是 ORM object 来"。Request schema 来自 dict ❌,Response schema 来自 ORM object ✅。简历 soundbite:**"response_model 当输出层安全护栏 — 不声明 `password_hash` 字段就永远不会泄露"**。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| 2026-05-02 | 3           | 🟢**3.a-3 学习深度题**:用户问"为什么 TagCreate 只有 1 个 attribute" → 内化"Request body 只放客户端可决字段"原则。Tag 4 列分布:id(DB 自动) / user_id(JWT 派生) / name(客户端) / created_at(server_default)= 1 客户端可决 → 1 字段。**3 类绝不进 Create schema 的字段**:① DB 自动生成(id / created_at / updated_at)② 认证派生(user_id / tenant_id —— 这是 IDOR 护栏!)③ 服务器内部状态(chunked / status)。**进 LEARNINGS soundbite**:`"secure by construction, not by validation"` —— 类型系统层面让攻击者根本传不了 user_id,而非"先收下再校验"。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| 2026-05-02 | 3           | 🟢**3.a-4 `id` 自动生成机制问题**:用户问"我有写代码让 DB 生成 id 吗" → 答案是 `id: Mapped[int] = mapped_column(primary_key=True)` 这一行触发三层默认 chain:Mapped[int] → INTEGER 列 / primary_key=True → autoincrement="auto" 默认开 / SQLAlchemy 决定让 DB 生成 → PostgreSQL 自动建 sequence + IDENTITY 绑定。convention over configuration 的典型。**Trade-off soundbite**:integer PK(8 bytes,小快但 enumerable) vs UUIDv7(16 bytes,sortable 不漏 ordering,公网多租户首选)。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| 2026-05-02 | 3→3.a 收尾 | 🎉**3.a 整段关闭**。`card.py` 加 nested `tags: list[TagRead] = []`(直接 import,无 forward ref 因 tag.py 不依赖 card.py)+ `__init__.py` 统一导出 5 schema + `__all__`。验证四连全 🟢:ruff / mypy --strict 3 source files / `from app.schemas import *` 5 个全通 / `CardRead.model_fields.keys()` 末尾有 `tags`。**预警留档**:CardRead 的 `tags` nested 字段在 router 真查 card 时若不用 `selectinload(Card.tags)` eager load 会触发 `MissingGreenlet`(Commit 2 已经撞过一次)— 现在不修,Commit 3.b 写 router 时第一次撞应能立刻识别。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| 2026-05-10 | 3           | 🟢**3.b routers 完成**。`app/routers/tags.py` 3 endpoints(POST / GET-list / DELETE),`app/routers/cards.py` 7 endpoints(POST / GET-list / GET-one / PATCH / DELETE / search / by-tag),业务 endpoint 总数达到 10。Commit 4 前 `get_current_user_id()` 临时 hardcode `1`,所有 endpoint 都按 `current_user_id` 过滤,确保当前用户只能读写自己的 cards / tags。固定路径(`/search`,`/by-tag/{tag_id}`)放在 `/{card_id}` 前,避免 FastAPI 把固定词误当 path param。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| 2026-05-10 | 3           | 🟢**3.c pagination + error contract 收口**。分页统一为 `skip` / `limit`,所有 list/search/by-tag endpoint 都用 `Query(default=0, ge=0)` + `Query(default=20, ge=1, le=100)`。错误响应统一走 `HTTPException` 默认 JSON(`{"detail": ...}`):not found → 404,invalid foreign tag → 400,duplicate tag → 409。原 roadmap 里的 custom RFC7807-ish handler 本 commit 暂不做,理由:现阶段默认 FastAPI contract 已够测试和面试讲述,提前加 custom handler 会把 Commit 3 变成无必要 framework abstraction。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| 2026-05-10 | 3           | 🟡**3.b/3.d 两个关键 debug lesson**。① mypy strict 会记住变量第一次赋值的泛型类型:`stmt = select(Card)` 后复用 `stmt = select(Tag)` 报 `Select[tuple[Tag]]` 不能赋给 `Select[tuple[Card]]`,后续 `tags` 也被错推成 `list[Card]`;fix 是用语义变量名 `tag_stmt` / `tag_result` / `new_tags`。② PATCH 后 `await db.commit()` 使 `updated_at` column expired,FastAPI `response_model=CardRead` 序列化读取 `updated_at` 时触发隐式 IO → `MissingGreenlet`;fix 是 `await db.refresh(card)` 刷新 columns,再 `await db.refresh(card, ["tags"])` 刷 relationship。**永久教训**:async SQLAlchemy 的 MissingGreenlet 不只来自 relationship lazy load,expired scalar column 也会触发。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| 2026-05-10 | 3→3.d 收尾 | 🎉**Commit 3 主体验证全绿**。API tests 采用 `httpx.AsyncClient(transport=ASGITransport(app=app))` + `app.dependency_overrides[get_session]` 复用 test DB session;`current_user` fixture 固定 seed `id=1`,匹配 Commit 4 前 hardcoded auth dependency。测试覆盖:tags 4 tests(create / list tenant isolation / duplicate 409 / delete),cards 11 tests(create no tags / create with tags / reject other user's tag / list tenant isolation / get with tags / get other user's card 404 / update fields+tags / clear tags / delete / search / by-tag),models 4 tests。用户本地验证三连:ruff All passed / mypy Success in 20 source files / pytest 19 passed。下一步只剩 3.e git commit。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |

*— end of file · 不要在这之后添加"下一步 checklist"。下一步只写在 Dashboard 的 `Next Action` 字段。*
