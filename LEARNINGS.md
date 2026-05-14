# Project 1 `mnemo` — Engineering Learnings

> **What this is**: A commit-by-commit log of *concepts internalized*, *gotchas debugged*, and *interview-ready soundbites* gathered during the build of `mnemo` (personal-knowledge-api).
>
> **Why separate from `progress.md`**: `progress.md` records *what was done* and *current state* (operational). This file records *what was learned* — distilled, durable knowledge worth re-reading 6 months later, before interviews, in design discussions.
>
> **Update rule**: After each commit closes (just before `git commit`), append a new commit section using the template below. Past sections are **append-only** — fix typos but never rewrite content. The file should look like a layered timeline of growth.
>
> **Source tracking rule**: Commit 开始前按 roadmap/JIT 清单看的材料,看完即可立刻写进本文件对应 commit 草稿的 `📚 Sources` 小节;commit 过程中因问题/bug 额外查的材料与问答 takeaway,先记在 `progress.md` Logs,commit 关闭时再沉淀到本文件。`📚 Sources` 必须带可点链接。不要把个人学习记录塞进 `learning_resources.md` 或 `TASKS.md`。
>
> **Kickoff gate**: 每次开始新 commit 前,Cowork 必须先问"材料看完了吗?"。确认看完后,先把预读材料写进本文件对应 commit 草稿的 `📚 Sources`,再开始该 commit 的代码/测试 review 流程。
>
> **Close gate**: 每次关闭 commit 前,Cowork 必须主动问"这个 commit 还有什么问题要问/要补进 LEARNINGS 吗?"。用户中途问过的问题也算,关闭时统一整理进本文件对应 commit 的 Concepts/Gotchas/Soundbites/Sources。
>
> **Use cases**:
> - **Before an interview**: scan "Interview soundbites" sections to refresh language
> - **Before a design discussion**: re-read "Concepts internalized" for the right vocabulary
> - **When debugging**: search "Gotchas debugged" for similar past errors
> - **After each commit**: 5-10 min reflective writing, harvest the durable knowledge

---

## Format (per commit section)

```markdown
## Commit N · YYYY-MM-DD · `<short-hash>` — <commit title>

**Pre-condition** (1-2 lines): 这个 commit 开始时 codebase 的状态。

### 🧠 Concepts internalized
"为什么这样工作"层面的知识。每个 bullet:
- **概念 / Pattern 名**: 1 行精髓 + 为什么重要

### ⚠️ Gotchas debugged
真撞过的坑。每个 bullet:
- **Symptom**: 我看到的错误信息(摘要)
- **Root cause**: 实际是什么问题
- **Fix**: 一行解决方案

### 💼 Interview soundbites
面试 / 设计讨论可直接说的整句话。中英混合(技术 term 用英文,语境用中文)。

### 📚 Sources (optional)
阅读过的权威文档 / 博客,留给未来重读用。每条必须用 Markdown link,不要只写标题。
```

---

## Commit 1 · 2026-04-29 · `db847eb` — Project scaffolding + FastAPI /health

**Pre-condition**: 空 repo,只有从 Project 0 拷过来的 progress.md template。

### 🧠 Concepts internalized

- **ASGI vs WSGI · uvicorn 不是 reverse proxy**: uvicorn 本身是 HTTP+ASGI server。FastAPI 没有内置 HTTP server,它是 ASGI app。链路:HTTP 字节流 → uvicorn(ASGI server) → ASGI 三元组(scope/receive/send) → Starlette → FastAPI 路由分发。这就是 Docker 直接 `CMD ["uvicorn", ...]` 不需要 nginx 的原因。
- **`response_model=...` 是输出契约 / 安全护栏**: 函数返回什么 ORM 对象不重要,`response_model` 决定客户端最终看到的 shape。可以掐掉 `password_hash` / `internal_secret` 等敏感字段。**从 Commit 1 第一个 endpoint 就用,养成习惯**,Commit 4 加 auth 后是输出层最后一道安全防线。
- **`async def` + 同步阻塞 = 卡 event loop**: `async def handler(): time.sleep(1)` 直接卡住整个 event loop,所有其他 async 请求都被堵。Sync handler 反而是安全的(FastAPI 把它丢给 thread pool)。这条决定了 `/health` 用 `def` 不是 `async def`(没 await 任何东西)。
- **type hint 是 FastAPI 的契约,不需要写冗余 try/except**: `card_id: int` 这个 type hint 让 FastAPI 自动校验,失败返回 422 + 标准错误 JSON。**不需要**手写 `try: int(card_id) except: raise HTTPException`,框架替你做了且做得更好。
- **mypy --strict 从 Commit 1 开始锁,后续无空隙**: 启动就配 strict,所有 .py 文件被强制完整类型注解;后续加新代码不能"漏一两行没类型"。

### ⚠️ Gotchas debugged

- **TOML 全角逗号 `，` vs ASCII `,`**:
  - **Symptom**: `uv sync` 报 TOML parse error
  - **Root cause**: 中文输入法智能标点把 `,` 自动改成 `，`,粘贴 TOML / Python 都易踩
  - **Fix**: 写配置文件时切英文输入法 / 关掉智能标点;贴回 chat 看清楚每个分隔符
- **TOML section header 只是"分组标签"**:
  - **Symptom**: 写了 `[tool.ruff]` `[tool.mypy]` 等多个空 header,以为这就够,实际 ruff / mypy 没读到任何配置
  - **Root cause**: section 真正的内容(key=value)写在 header **下面**,直到下一个 `[...]` 出现为止
  - **Fix**: 每个 header 后跟具体 key=value 行,**记住** TOML 没有 section 内嵌套语法,父子用 dotted name(`[tool.ruff.lint]`)
- **`uv init` 默认无 `[build-system]` 是对的**:
  - 这是 app 模式而非 library 模式。FastAPI service 不发 PyPI,**不要硬加** `[build-system]`,会引入不必要复杂度。

### 💼 Interview soundbites

- "我从 Commit 1 的第一个 endpoint 就配 `response_model=`,把它当成输出层的安全契约 — 即使 ORM model 里有 `password_hash`,客户端也只看到 `response_model` schema 定义的字段。这避免了"忘记掐敏感字段"导致的信息泄露。"
- "我用 sync `def` 写没 `await` 的 endpoint,async `def` 只用在真正有 awaitable 操作的地方 — 这避免了 SQLAlchemy 2.0 async 教材里所谓"async def + time.sleep 卡 event loop"的经典陷阱。"
- "I locked `mypy --strict` and `ruff` from Commit 1 — type safety isn't an afterthought, it's a non-negotiable gate before any code lands."

### 📚 Sources

- [FastAPI First Steps](https://fastapi.tiangolo.com/tutorial/first-steps/) + [FastAPI Tutorial - User Guide](https://fastapi.tiangolo.com/tutorial/)
- [PEP 8 - Style Guide for Python Code](https://peps.python.org/pep-0008/)(kwargs spacing convention)

---

## Commit 2 · 2026-04-30 · `a35d2c5` — SQLAlchemy 2.0 async models + Alembic migration baseline

**Pre-condition**: FastAPI app + `/health` endpoint 跑通,但 zero DB / zero ORM。本 commit 从零搭出 4 张表 + 跑通 4 个 round-trip 测试。

### 🧠 Concepts internalized

- **`Mapped[T]` + `mapped_column(...)` 是双层关注点分离**: `Mapped[T]` 给 Python 类型系统看(mypy / IDE),`mapped_column(...)` 给 DB schema 看(PRIMARY KEY / NOT NULL / UNIQUE / FK / index / default)。两者描述同一列的两个侧面,不能省任一个;但**当字段没有任何约束时**,可以省 `mapped_column(...)`(默认 NOT NULL VARCHAR / INTEGER 等)。
- **`expire_on_commit=False` 是 async SQLAlchemy 必配项**: 默认 `True` 让 commit 后所有属性"过期",下次访问触发 lazy reload — 而 lazy load 在 async 上下文抛 `MissingGreenlet`。**这是默认值是错的反例,你必须主动改**。
- **`__table_args__ = (UniqueConstraint(...),)` 末尾逗号不能省**: 单元素 tuple 必须 trailing comma,否则 Python 当作括号表达式而不是 tuple,SQLAlchemy 报错 "must be tuple or dict"。
- **多对多两端都是 `Mapped[list[X]]`**: secondary 关联表两侧的关系字段都是 list 类型。`Mapped["Tag"]` 表示一对一 — mypy 可能放过(不知道 SQLAlchemy 语义),但运行时 `for tag in card.tags` 会发现拿到单对象,无法迭代。
- **`TYPE_CHECKING` 是 Python 类型生态的"双面 boolean"**: 运行时永远 `False`,但 mypy / IDE 假装是 `True`。让你写"只给类型检查器看的 import",防循环 + 防启动慢。**所有 SQLAlchemy declarative model 之间互相引用都用这个 idiom**。
- **`secondary=` 是中介路径声明**: 不是"第二重要",是"intermediary"。SQLAlchemy 看到 `secondary=card_tags` 自动 JOIN 到关联表跳到对端;读 `tag.cards` 时透明地 `JOIN card_tags ON ... WHERE tag_id = ?`。
- **Lazy load vs Eager load 的 N+1 problem**: 默认 lazy load 看似省查询,实际 100 个 user × 100 次访问 user.cards = 101 SQL。Eager load(`selectinload`)固定 2 SQL(主表 + IN 子查关系)。**async session 直接禁 lazy load 是好事** — 强制你用 selectinload,N+1 在写代码阶段就显式化。
- **`db.flush()` vs `db.commit()`**: flush 发 SQL 拿 auto-generated PK 但事务还开着;commit 提交事务永久落地。**需要 ID 时 flush**(创建 user 拿 id 给 card 用),工作单元结束时 commit。
- **`db.refresh(obj, attribute_names=[...])` 是显式"重新加载这个属性"**: async 不允许隐式 lazy load,relationship 要么在原始 query 时 eager load(`selectinload`),要么 commit 后显式 refresh。
- **Alembic env.py async pattern 是 sync→async 桥接**: Alembic core 是 sync 写的,但我们 engine 是 async。`connection.run_sync(do_run_migrations)` 让 sync `context.run_migrations()` 跑在 async connection 上 — 这是 SQLAlchemy 官方给的标准 pattern,不是 hack。
- **`__all__` 控制 `from X import *` 行为**: 普通 `from X import Y` 不受影响。`__all__` 列表里的字符串必须精确匹配模块命名空间里的名字。是工业实践 + 文档生成器约定的"公共 API 清单"。
- **autogenerate alembic migration 一次过 4 张表的细节**: `unique=True, index=True` 被合并成 unique index(PG 推荐做法);`__table_args__` 的 UniqueConstraint 显式 `name=` 在 SQL 层保留;FK ondelete CASCADE 透传到 DB 层。

### ⚠️ Gotchas debugged

- **`from __future__ import annotations` 不能用在 SQLAlchemy 2.0 declarative model**:
  - **Symptom**: 启动时 SQLAlchemy 反射 `Mapped[T]` 失败,column type 推不出
  - **Root cause**: PEP 563 把所有注解字符串化,SQLAlchemy 拿到 `"Mapped[int]"` 字符串而不是真类型对象
  - **Fix**: 删掉 future import,用 `if TYPE_CHECKING:` 块解决循环 import,**不影响** SQLAlchemy 运行时反射
- **`.env` 不能从 chat 复制粘贴**:
  - **Symptom**: `Settings()` 实例化看似成功,但 SQLAlchemy URL parser 接受了垃圾 hostname,真发 SQL 时 asyncpg connect refused
  - **Root cause**: chat 把 `destiny@localhost` 看成邮箱,自动加 markdown 链接装饰 `[destiny@localhost](mailto:destiny@localhost)`,粘贴到 `.env` 直接污染
  - **Fix**: 编辑器手动输入,或 `printf 'KEY=value\n' > .env`(单引号 + printf,绕过 shell / chat 任何解释)
- **session-scoped async fixture 跨 event loop 崩**:
  - **Symptom**: 第 1 个 test 通过,第 2+ test 报 `Task ... got Future ... attached to a different loop` + `cannot perform operation: another operation is in progress`
  - **Root cause**: `loop_scope="session"` 让 engine 跨多个 test,但 pytest-asyncio 默认每个 test 自己的 event loop → connection pool 跨 loop → 后续 test 用不了
  - **Fix**: function-scoped engine(每测试新建 engine + dispose),slower 但完全消除跨 loop 问题。4 个测试加起来 ~50ms 开销,可忽略
- **`card.tags.append(tag)` 触发 async lazy load**:
  - **Symptom**: `sqlalchemy.exc.MissingGreenlet: greenlet_spawn has not been called`
  - **Root cause**: 全新对象访问 relationship → SQLAlchemy 想 lazy load("有 0 个 tag 吗?")→ async 拒绝
  - **Fix**: Card 构造时 `tags=[tag1, tag2]` kwarg 直接赋值 in-memory,SQLAlchemy 知道值就不查 DB
- **`tags=[tag1, tag2]` 后又 `card.tags.append(tag1)` 重复**:
  - **Symptom**: commit 时撞 `card_tags` 复合 PK 约束 IntegrityError
  - **Root cause**: tags=[...] 已经 set,append 又添 → list 变 [tag1, tag2, tag1, tag2] → 试图 INSERT 4 行 card_tags 含 2 行重复
  - **Fix**: 删掉 append,`tags=[...]` 已经做了关联,后续 commit 自动 INSERT 2 行
- **`ForeignKey("user.id")` vs `ForeignKey("users.id")`**:
  - **Symptom**: SQLAlchemy autogenerate / 启动时报 "could not find table 'user'"
  - **Root cause**: FK 字符串第一段是**目标表名**(`__tablename__` 的值),不是 class 名。`User` 类的 tablename 是 `users`(复数 SQL 命名约定)
  - **Fix**: 永远写 `ForeignKey("<tablename>.<col>")`,跟 `__tablename__` 字面对应

### 💼 Interview soundbites

- "I used SQLAlchemy 2.0's `Mapped[T]` + `mapped_column(...)` two-layer pattern — Python type system and DB schema each get their own concern, with mypy enforcing column-level type safety alongside SQLAlchemy's runtime reflection."
- "我用 `expire_on_commit=False` 是 async SQLAlchemy 的必配 — 默认值会触发 commit 后 lazy reload,在 async 上下文必抛 `MissingGreenlet`。这是 SQLAlchemy 2.0 async 设计上把 lazy load 显式化的好处,**强制你用 `selectinload` eager load,N+1 问题在写代码阶段就暴露**。"
- "我用 SQLAlchemy 官方推荐的 async Alembic env.py 适配模式 — `connection.run_sync(do_run_migrations)` 桥接,Alembic core 是 sync 写的但我们 engine 是 async,这个桥让 sync `context.run_migrations()` 跑在 async connection 上。"
- "Multi-column UNIQUE 约束我用 `__table_args__ + UniqueConstraint(name='uq_tag_user_name')` 显式命名 — 这样 PG 错误信息直接显示约束名,migration 文件里 drop_constraint 也按这个名字找,比依赖 PG 自动生成的丑名字好维护。命名约定 `uq_<table>_<col1>_<col2>` 是工业标准。"
- "测试用 TRUNCATE + RESTART IDENTITY CASCADE 而不是 SAVEPOINT 嵌套事务 — 4 个测试足够快,SAVEPOINT 模式更工业但复杂,等扩展到 100 个测试再升级。这是"先简单可工作,后优化"的工程权衡。"

### 📚 Sources

- [SQLAlchemy 2.0 ORM Quickstart](https://docs.sqlalchemy.org/en/20/orm/quickstart.html)(10 min,锚定 `Mapped[T]` + `mapped_column` 视觉风格)
- [SQLAlchemy 2.0 — Using asyncio with Alembic](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html#using-asyncio-with-alembic)(env.py async 模板来源)
- [PEP 696 - Type Defaults for Type Parameters](https://peps.python.org/pep-0696/)(为什么 Python 3.13+ `AsyncGenerator[T]` 不需要 `, None`)
- [PEP 563 - Postponed Evaluation of Annotations](https://peps.python.org/pep-0563/)(为什么 SQLAlchemy 2.0 不能用 `from __future__ import annotations`)

---

## Commit 3 · 2026-05-10 · `4636198` — Card and tag API endpoints with Pydantic schemas and tests

**Pre-condition**: SQLAlchemy 2.0 async models + Alembic migration baseline 已完成,但 API 只有 `/health`。本 commit 把 domain schema / router / API tests 补齐,达到 Project 1 acceptance 的 "FastAPI app + >=10 endpoints + OpenAPI docs" 核心要求。

### 🧠 Concepts internalized

- **Request schema 只收客户端可决字段**: `TagCreate` 只有 `name`,因为 `id` 是 DB 自动生成,`user_id` 来自 auth dependency,`created_at` 来自 server default。`CardCreate` 同理只收 title/body/source/tag_ids 等客户端能决定的字段。这样能把 IDOR 风险挡在类型层,不是先接收 `user_id` 再校验。
- **`from_attributes=True` 是 ORM-object 读取模式,不是 input/output 标签**: Request body 来自 dict,不需要;response model 需要从 SQLAlchemy ORM object 读属性,所以 `CardRead` / `TagRead` 需要。心智模型:数据源是 dict 还是 object attribute。
- **PATCH partial update 必须用 `exclude_unset=True`**: `exclude_none=True` 会误杀客户端显式 set null 的字段;`exclude_unset=True` 才能表达"只更新客户端真的传了的字段"。Update schema 里每个字段都要 `default=None`,否则字段虽然类型是 `T | None`,但仍然是 required。
- **`tag_ids` 三态语义**: `None` 表示不改 tags,`[]` 表示清空 tags,`[1,2]` 表示替换成指定 tags。这比单纯 truthy 判断更严谨,否则空数组会被误当成 no-op。
- **Route order matters**: FastAPI path matching 按注册顺序走。`/cards/search` 和 `/cards/by-tag/{tag_id}` 必须放在 `/{card_id}` 前面,否则 `"search"` 会被当成 path parameter。
- **`selectinload(Card.tags)` 是 nested response 的必要前置**: `CardRead` 包含 nested `tags`,所以 list/get/search/by-tag/update 返回 ORM Card 前必须 eager load tags;否则 response serialization 读取 relationship 时会触发 async lazy load。
- **dependency override 是 API tests 的关键接口**: `app.dependency_overrides[get_session] = override_get_session` 让 `httpx.AsyncClient(ASGITransport(app=app))` 的 in-process requests 复用 pytest 的 test DB session,不需要真正启动 uvicorn。
- **Tenant isolation tests 必须在 API 层写**: DB 里同时 seed 当前用户和其他用户的数据,再断言 API 只返回当前用户的数据。这比只测 happy path 更能证明 auth boundary / `current_user_id` filter 没漏。

### ⚠️ Gotchas debugged

- **mypy strict 会记住变量第一次赋值的泛型类型**:
  - **Symptom**: `stmt = select(Card)` 后复用 `stmt = select(Tag)` 报 `Select[tuple[Tag]]` 不能赋给 `Select[tuple[Card]]`;后续 `tags` 也被错推成 `list[Card]`
  - **Root cause**: mypy 对局部变量名做稳定类型推断,同一变量名不能在同一 scope 里从 `Select[tuple[Card]]` 变成 `Select[tuple[Tag]]`
  - **Fix**: 用语义变量名区分查询:`card_stmt` / `tag_stmt`,`card_result` / `tag_result`,`new_tags`;不要为了短复用 `stmt` / `result`
- **commit 后 expired scalar column 也会触发 `MissingGreenlet`**:
  - **Symptom**: PATCH 测试里 FastAPI response serialization 读取 `updated_at` 报 `ResponseValidationError` + `MissingGreenlet`
  - **Root cause**: `await db.commit()` 后 SQLAlchemy 把 server-updated column 标成 expired;`await db.refresh(card, ["tags"])` 只刷新 relationship,没有刷新 scalar columns
  - **Fix**: PATCH 收尾用 `await db.refresh(card)` 刷新 columns,再 `await db.refresh(card, ["tags"])` 刷新 relationship
- **hardcoded `current_user_id=1` 需要 test fixture seed user id 1**:
  - **Symptom**: `POST /tags` 原本期望 201,实际 409
  - **Root cause**: Commit 4 前 auth dependency 临时返回 1,但 test DB 里没有 `users.id=1`;创建 `Tag(user_id=1)` 触发 FK IntegrityError,router 把 IntegrityError catch 成 409
  - **Fix**: `current_user` fixture 统一 seed `User(id=1, ...)`,所有 API tests 显式依赖这个 fixture
- **IntegrityError catch 太宽会掩盖不同 DB 约束原因**:
  - duplicate tag 和 missing FK 都会进 `except IntegrityError`,当前 router 都转成 409 duplicate message。Commit 3 可接受,但 Commit 4+ auth 完成后最好避免 FK 这种路径出现,更细粒度错误可等需要时再做。
- **ruff E501 和 F401 是收尾信号,不是逻辑问题**:
  - API tests 过了以后,最后 ruff 抓到一行 101 chars + test_tags_api 里挪走 fixture 后残留 unused imports。手动清理比 `ruff --fix` 更符合 hand-write 学习目标。

### 💼 Interview soundbites

- "I treat request schemas as an authorization boundary: clients never send `user_id` or server-owned fields. The route derives `user_id` from auth, which makes IDOR bugs harder to write in the first place."
- "For PATCH semantics, I use `exclude_unset=True` rather than `exclude_none=True` because explicit null and omitted fields are different API contracts. I also modeled tag updates as a three-state contract: no-op, clear, replace."
- "In async SQLAlchemy, `MissingGreenlet` is not only a relationship lazy-load problem. Expired scalar columns after commit can trigger it during FastAPI response serialization too, so I explicitly refresh columns and relationships before returning ORM objects."
- "My API tests seed cross-user data and assert tenant isolation at the endpoint boundary, not just the model layer. That catches missing `current_user_id` filters before auth is fully implemented."
- "I keep route ordering explicit: fixed routes like `/search` and `/by-tag/{tag_id}` are registered before `/{card_id}` so path matching doesn't accidentally treat static words as IDs."

### 📚 Sources

- [FastAPI Bigger Applications - Multiple Files](https://fastapi.tiangolo.com/tutorial/bigger-applications/)
- [FastAPI Async Tests](https://fastapi.tiangolo.com/advanced/async-tests/)(HTTPX / ASGITransport pattern)
- [SQLAlchemy 2.0 Relationship Loading Techniques](https://docs.sqlalchemy.org/en/20/orm/queryguide/relationships.html)(`selectinload`)
- [Pydantic v2 ConfigDict](https://docs.pydantic.dev/latest/api/config/) + [Pydantic serialization](https://docs.pydantic.dev/latest/concepts/serialization/)(`model_dump(exclude_unset=True)`)

---

## Commit 4 · 2026-05-11 · `a97f86c` — JWT auth with access/refresh tokens and argon2id

**Pre-condition**: Commit 3 closed. Card/tag API endpoints exist, but auth still uses a hardcoded current user id.

### 🧠 Concepts internalized

- **`config.py` is the environment boundary**: `Settings(BaseSettings)` turns `.env` / deploy env vars into a typed Python object. `db.py` reads `DATABASE_URL`; `security.py` reads JWT secret, algorithm, and token TTLs. Secrets stay outside git, while application code depends on `settings.*`.
- **Input schema, DB model, output schema are different contracts**: `UserCreate` accepts email/password, `User` stores email/password_hash/created_at, and `UserRead` returns only safe fields. `response_model=UserRead` is the output-layer guard that prevents `password_hash` from leaking.
- **`POST /signup` creates a user resource**: signup writes DB state and is not idempotent; duplicate email returns 409. `status.HTTP_201_CREATED` communicates resource creation rather than a generic successful read.
- **`POST /login` returns an auth result, not a user**: login submits credentials in the body, verifies them, then returns `TokenPair`. It should never distinguish "email missing" from "wrong password" because that leaks account existence.
- **Access token and refresh token split risk from UX**: access tokens are short-lived and sent on every protected request, so leaked-token blast radius stays small. Refresh tokens live longer but are restricted to `/auth/refresh`; they cannot access business APIs directly.
- **`OAuth2PasswordBearer` is a token extractor, not a JWT validator**: `token: str = Depends(oauth2_scheme)` extracts the bearer token from `Authorization`; `decode_token()` validates signature/exp/type/sub; `get_current_user()` maps user_id to a DB `User`.
- **`tokenUrl="/auth/login"` is OpenAPI metadata**: it tells Swagger/OpenAPI where clients obtain a token. It does not call `/auth/login`, verify credentials, decode JWTs, refresh tokens, or query the DB.
- **JWT payload is external input**: `payload.get("sub")` can be missing or non-string. `decode_token()` must check `type`, narrow `sub` with `isinstance(subject, str)`, then convert to `int`.
- **Tests need auth headers after real auth lands**: once cards/tags depend on `get_current_user`, seeding a DB user is not enough. API tests must send `Authorization: Bearer <access_token>` or they correctly fail with 401.
- **Refresh-token v1 decision**: Commit 4 uses signed JWT refresh tokens only, with `sub`/`type`/`exp`. No DB/Redis storage, revocation, rotation, or blacklist yet; those are better handled after Redis exists in Commit 5.

### ⚠️ Gotchas debugged

- **Missing `JWT_SECRET` breaks app import**:
  - **Symptom**: `pytest` failed while importing `app.config.Settings()` with `JWT_SECRET Field required`
  - **Root cause**: Commit 4 made `JWT_SECRET` required, but local `.env` still only had `DATABASE_URL`
  - **Fix**: Add JWT placeholders to local `.env` and keep `.env.example` aligned with `config.py`
- **`EmailStr` requires an optional runtime dependency**:
  - **Symptom**: importing `UserCreate` failed with `email-validator is not installed`
  - **Root cause**: Pydantic `EmailStr` depends on `email-validator`, which ruff/mypy did not reveal
  - **Fix**: Add `email-validator` to runtime dependencies and run `uv sync --extra dev`
- **Third-party stubs are necessary but not always sufficient**:
  - **Symptom**: mypy first reported missing stubs for `jose` and `passlib.hash`; after installing stubs, `argon2.hash()` / `verify()` still returned `Any`
  - **Root cause**: `types-passlib` covers imports but passlib handler methods remain untyped under strict mypy
  - **Fix**: Keep strict mode and create a local typed boundary: `str(...)` / `bool(...)` plus precise `# type: ignore[no-untyped-call]` on those passlib calls
- **JWT payload narrowing must be explicit**:
  - **Symptom**: Pylance rejected `int(subject)` because `subject` was `Any | None`
  - **Root cause**: `payload.get("sub")` may return missing/non-string values from an untrusted token payload
  - **Fix**: Check `isinstance(subject, str)` before `int(subject)`
- **Import style must match call style**:
  - **Symptom**: switching to `from app.security import hash_password` while still calling `app.security.hash_password(...)` made the editor complain
  - **Root cause**: named imports do not bind the `app` module name
  - **Fix**: Use named calls consistently, and format long imports with parentheses
- **Old API tests correctly failed with 401 after auth became real**:
  - **Symptom**: cards/tags API tests had 15 failures, all expected 2xx/4xx business responses but received 401
  - **Root cause**: tests seeded `current_user` but did not send bearer tokens after routes switched to `get_current_user`
  - **Fix**: Add `auth_headers` fixture using `create_access_token(current_user.id)` and pass it to protected endpoint calls
- **Passlib emits a third-party deprecation warning**:
  - **Symptom**: auth tests pass but warn that `argon2.__version__` is deprecated
  - **Root cause**: passlib internally reads argon2-cffi package metadata through a deprecated attribute
  - **Fix**: Record as non-blocking third-party warning; do not suppress project warnings yet

### 💼 Interview soundbites

- "I treat authentication as a layered contract: request schemas decide what clients can send, SQLAlchemy models store the secure internal representation, and response models enforce what clients are allowed to see. `password_hash` never leaves the server."
- "My `OAuth2PasswordBearer` dependency only extracts the bearer token. The actual security boundary is `decode_token(token, expected_type)` plus a DB lookup in `get_current_user`, so refresh tokens cannot be used as access tokens."
- "I split access and refresh tokens because access tokens are sent on every business request and need a short blast radius, while refresh tokens have a longer TTL but a much narrower capability: they only mint new tokens."
- "For Commit 4 I intentionally used signed JWT refresh tokens without server-side storage. That gets the auth loop working first; Redis-backed blacklist or rotation belongs in the next commit where Redis is introduced."
- "Strict typing caught the exact boundary between typed application code and untyped third-party crypto/auth libraries. I kept the `Any` contained in `security.py` instead of weakening mypy across the project."
- "After replacing the hardcoded user id with real auth, existing tenant-isolation tests failed with 401 until they sent bearer tokens. That was the correct failure mode and proved the protection was actually active."

### 📚 Sources

- [FastAPI: OAuth2 with Password and JWT tokens](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)
- [FastAPI: Security First Steps / OAuth2PasswordBearer](https://fastapi.tiangolo.com/tutorial/security/first-steps/)
- [Passlib: Argon2 password hash](https://passlib.readthedocs.io/en/stable/lib/passlib.hash.argon2.html)
- [python-jose: JSON Web Token reserved claims](https://python-jose.readthedocs.io/en/latest/jwt/)

---

## Commit 5 · 2026-05-12 · `pending` — Redis cache on GET endpoints + rate limit middleware

**Pre-condition**: Commit 4 closed. Cards/tags endpoints are protected by JWT auth, but GET endpoints have no Redis cache and auth/login has no request-level throttling yet.

### 🧠 Concepts internalized

- **Cache-aside pattern**: GET endpoints first ask Redis by deterministic key; on miss they query DB, serialize the response payload, then write it back with TTL. This keeps DB as source of truth while making hot list reads fast.
- **Tenant-aware cache keys**: Cache keys must include `current_user.id` plus pagination parameters. `cards:list:user:{id}:skip:{skip}:limit:{limit}` and `tags:list:user:{id}:skip:{skip}:limit:{limit}` prevent one user's cached list from leaking into another user's response.
- **Pydantic is the cache serialization boundary**: ORM objects are not cache payloads. Miss path uses `CardRead` / `TagRead` plus `model_dump(mode="json")` so datetimes become JSON-safe; hit path validates cached dicts back into typed response models.
- **Write-after invalidation beats stale list caches**: Because only list endpoints are cached in Commit 5, writes delete per-user list cache prefixes instead of trying to update individual cached pages. This is simpler and safer for paginated lists.
- **`SCAN` over `KEYS` for prefix deletion**: `cache_delete_pattern()` uses Redis `SCAN` iteration, not blocking `KEYS`, so the invalidation pattern is production-compatible even though this app is still small.
- **Fixed-window rate limiting**: `INCR` counts requests per key and first-hit `EXPIRE` defines the window. It is simple, atomic, and testable; the tradeoff is possible burstiness at window boundaries.
- **Pre-auth rate limits are IP-based**: `/auth/login` cannot use `current_user.id` because the user is not authenticated yet. The middleware limits by client IP using `X-Forwarded-For` when present, then falls back to `request.client.host`.
- **Test doubles belong at the infrastructure boundary**: `FakeRedis` patches `app.cache.redis_client` and `app.rate_limit.redis_client`, so API tests exercise real route/middleware code without depending on a local Redis server.

### ⚠️ Gotchas debugged

- **`REDIS_URL` became a required settings field**:
  - **Symptom**: `pytest` failed during import with `REDIS_URL Field required`
  - **Root cause**: `Settings` gained a required Redis URL, but local `.env` had not been updated
  - **Fix**: Add Redis/cache/rate-limit env vars to `.env` and `.env.example`
- **Cached payload returned `Any` under strict mypy**:
  - **Symptom**: `Returning Any from function declared to return "list[Tag]"`
  - **Root cause**: `cache_get_json()` returns `Any | None`; returning `cached` directly weakens the endpoint return type
  - **Fix**: Validate cached dicts with `TagRead.model_validate(...)` / `CardRead.model_validate(...)` and annotate list endpoints as `list[ORM] | list[ReadSchema]`
- **JSON cache writes need `mode="json"`**:
  - **Symptom**: Potential `json.dumps()` failure on `datetime` fields from Pydantic output
  - **Root cause**: default Pydantic dump can keep Python-native datetime objects
  - **Fix**: Use `model_dump(mode="json")` before writing Redis payloads
- **Test-only fake Redis must patch both import sites**:
  - **Symptom**: `tests/test_cache.py` passed, but full `pytest` failed with Redis connection refused on `localhost:6379`
  - **Root cause**: `FakeRedis` was scoped only to `tests/test_cache.py`; old API/auth tests still used real `app.rate_limit.redis_client`
  - **Fix**: Move `FakeRedis` to `tests/fakes.py` and use an autouse fixture in `tests/conftest.py` to patch both `app.cache.redis_client` and `app.rate_limit.redis_client`
- **Patching module-imported settings through the module name confused mypy**:
  - **Symptom**: `Module "app.rate_limit" does not explicitly export attribute "settings"`
  - **Root cause**: The test patched `rate_limit_module.settings` instead of the actual settings object from `app.config`
  - **Fix**: Import `settings` from `app.config` in tests and patch that shared object directly

### 💼 Interview soundbites

- "I implemented Redis caching as cache-aside: the DB remains the source of truth, GET endpoints read Redis first, and misses query Postgres then write a JSON-safe response payload with TTL."
- "I made cache keys tenant-aware by including `current_user.id` and pagination fields. That keeps Redis from becoming a cross-user data leak."
- "I don't cache ORM objects. I use Pydantic response models as the serialization boundary, then `model_dump(mode='json')` before writing to Redis."
- "For invalidation I chose per-user prefix deletion with `SCAN`, because this commit only caches list endpoints. It is less clever than page-specific updates, but much safer and easier to reason about."
- "I used a fixed-window Redis rate limiter with `INCR` and first-hit `EXPIRE`. It is not as smooth as token bucket, but it is atomic, short, and enough for global throttling plus login brute-force protection."
- "My tests patch Redis at the infrastructure boundary with a hand-written `FakeRedis`, so route and middleware behavior is tested without requiring a Redis daemon in local CI."

### 📚 Sources

- [Redis Get Started](https://redis.io/docs/latest/develop/get-started/)
- [Figma Engineering: An alternative approach to rate limiting](https://www.figma.com/blog/an-alternative-approach-to-rate-limiting/)

---

## Commit 6 · 2026-05-14 · `pending` — Docker Compose + structlog + correlation IDs

**Pre-condition**: Commit 5 is committed. Redis cache and rate limiting exist, but local dev still depends on manually managed Postgres/Redis processes and logs are not yet structured or request-correlated.

### 🧠 Concepts internalized

- **Docker image vs Compose topology**: `Dockerfile` defines the app image; `docker-compose.yml` defines the local service graph. The app image should not bake in `.env` or secrets, while Compose injects runtime config.
- **Multi-stage runtime boundary**: The builder stage installs locked runtime dependencies with `uv sync --frozen --no-dev --no-install-project`; the runtime stage copies only `.venv`, `app/`, `alembic/`, and `alembic.ini`.
- **Compose service names are DNS names**: Inside the app container, `localhost` means the app container itself. Postgres and Redis must be reached as `postgres:5432` and `redis:6379` through the Compose network.
- **Healthchecks make dependency startup explicit**: `depends_on: condition: service_healthy` waits for Postgres `pg_isready` and Redis `redis-cli ping`, preventing the app from racing infrastructure startup.
- **Structured logs are event payloads**: `structlog` emits JSON logs with stable fields (`event`, `level`, `timestamp`, `service`) so logs are queryable instead of plain text lines.
- **Correlation IDs are request-scoped context**: The middleware reuses incoming `X-Request-ID` or generates a `uuid4`, binds it through `structlog.contextvars`, adds it to every request log, and returns it as a response header.
- **Contextvars cleanup matters**: Request context must be cleared after the completion/failure log is emitted, otherwise later logs may miss the ID or leak context between requests.

### ⚠️ Gotchas debugged

- **`.dockerignore ` with a trailing space is a different filename**:
  - **Symptom**: Docker build showed `.dockerignore` transfer as `2B`, meaning the ignore rules were not really applied
  - **Root cause**: The file was named `.dockerignore ` with a trailing space
  - **Fix**: Rename it to exact `.dockerignore`; build context dropped to a small expected payload
- **Docker Hub / R2 layer downloads can timeout**:
  - **Symptom**: Pulling `postgres:16` / `redis:7` stalled and later failed with `TLS handshake timeout`
  - **Root cause**: Remote registry layer download was slow/unstable, not a Compose YAML error
  - **Fix**: Use smaller `postgres:16-alpine` / `redis:7-alpine` images and pull dependencies separately
- **Docker/uv cache writes may hit host permission boundaries**:
  - **Symptom**: Docker Compose buildx metadata and uv cache initialization failed under sandboxed execution
  - **Root cause**: Docker and uv write under user-level cache/config directories outside the repo
  - **Fix**: Run those specific commands with approved escalation while keeping source edits in the workspace
- **Log context can be cleared too early**:
  - **Symptom**: A first middleware draft cleared `structlog` contextvars before emitting `request_completed`
  - **Root cause**: Cleanup was in a `finally` block that ran before the success log
  - **Fix**: Clear contextvars after the success log, and after the failure log on exception paths

### 💼 Interview soundbites

- "I split Docker responsibilities cleanly: the Dockerfile builds a reproducible app image, while Compose wires the local service graph for app, Postgres, and Redis."
- "Inside Compose I use service names, not localhost. The app connects to `postgres` and `redis` because each container has its own loopback interface."
- "I keep secrets and deploy-time config out of the image. The image contains code and dependencies; runtime config is injected by the environment."
- "I added healthchecks so the app waits for Postgres and Redis to be ready instead of racing startup."
- "I use structured JSON logs with `structlog`, including service name, timestamp, level, event, and correlation ID fields."
- "For request tracing I accept an incoming `X-Request-ID` or generate one, bind it to request-local contextvars, include it in logs, and return it to the caller."

### 📚 Sources

- [Docker Get Started](https://docs.docker.com/get-started/)
- [Docker Workshop: Containerize an application](https://docs.docker.com/get-started/workshop/02_our_app/)
- [Docker Workshop: Update the application](https://docs.docker.com/get-started/workshop/03_updating_app/)
- [Docker Workshop: Share the application](https://docs.docker.com/get-started/workshop/04_sharing_app/)
- [Docker Docs: What is Docker Compose?](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-docker-compose/)
- [structlog: Getting Started](https://www.structlog.org/en/stable/getting-started.html)
- [structlog: Context Variables](https://www.structlog.org/en/stable/contextvars.html)
- [FastAPI: Middleware](https://fastapi.tiangolo.com/tutorial/middleware/)

---

## Commit 7 · 2026-05-14 · `pending` — pytest coverage + GitHub Actions CI

**Pre-condition**: Commit 6 closed. Local Docker Compose and request logging are working, but the repo still needs a repeatable CI gate and an explicit coverage threshold.

### 🧠 Concepts internalized

- **Coverage is a gate, not vanity output**: `pytest --cov=app --cov-report=term-missing --cov-fail-under=70` turns coverage into a failing check if it drops below the project threshold.
- **CI should mirror real dependencies**: The workflow starts Postgres and Redis service containers, runs Alembic migrations, then executes ruff, mypy, and coverage tests against the same dependency boundary used locally.
- **Runner networking differs from Compose**: In this workflow the job runs directly on the Ubuntu runner, so service containers are reached through mapped `localhost` ports, not Compose DNS names like `postgres`.
- **`uv sync --frozen` protects reproducibility**: CI must install from the committed lockfile; if dependency metadata and `uv.lock` drift, the workflow should fail instead of silently resolving a new environment.
- **PR/push triggers make quality checks visible**: `push` to `main` and `pull_request` both run the same CI job; merge blocking requires the GitHub repo to mark this workflow as a required status check after the remote exists.
- **Action versions are part of the supply chain**: The workflow uses current major versions and pins `astral-sh/setup-uv` to the v8.1.0 commit shown in the official setup-uv docs.

### ⚠️ Gotchas debugged

- **Coverage run can look hung while DB tests execute**:
  - **Symptom**: `pytest --cov` printed no progress for several seconds after collection
  - **Root cause**: The DB-backed async tests wait on real Postgres operations before progress output flushes
  - **Fix**: Let the run finish and inspect final coverage; it completed at 92.76%
- **README badge needs a repo path before the full README exists**:
  - **Symptom**: Commit 7 asks for a CI badge, but Commit 8 owns the full README
  - **Root cause**: The repo has an empty README and no remote configured locally yet
  - **Fix**: Add a minimal `mnemo` heading plus expected `LovRanRan/mnemo` CI badge; Commit 8 will expand the README

### 💼 Interview soundbites

- "I made CI run the same quality gates I use locally: ruff, strict mypy, Alembic migrations, and pytest with a coverage floor."
- "Coverage is enforced with `--cov-fail-under=70`, so the check fails if test coverage regresses below the acceptance threshold."
- "The GitHub Actions job uses Postgres and Redis service containers, which keeps integration tests honest instead of replacing every infrastructure boundary with mocks."
- "Because the GitHub Actions job runs on the host runner rather than inside a job container, it connects to services through `localhost` mapped ports."
- "I use `uv sync --frozen` in CI so dependency drift is caught as a workflow failure."

### 📚 Sources

- [GitHub Docs: Workflow syntax for GitHub Actions](https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions)
- [GitHub Docs: Creating PostgreSQL service containers](https://docs.github.com/en/actions/tutorials/use-containerized-services/create-postgresql-service-containers)
- [uv docs: Using uv in GitHub Actions](https://github.com/astral-sh/uv/blob/main/docs/guides/integration/github.md)
- [astral-sh/setup-uv README](https://github.com/astral-sh/setup-uv)

---

## Commit 8 · 2026-05-14 · `closed` — Railway deploy + README + acceptance self-check

**Pre-condition**: Commit 7 closed. Local quality gates and GitHub Actions CI are in place; the remaining ship work is public deployment, complete README, and final acceptance reconciliation.

### 🧠 Concepts internalized

- **Railway service graph**: the deployed project has three production services: `mnemo-api`, `Postgres`, and `Redis`. The app service consumes database/cache credentials through environment variables, not baked Docker image state.
- **Container port binding on PaaS**: Railway injects `$PORT`, so the Docker command must expand that environment variable at runtime. The image now starts Uvicorn with `${PORT:-8000}` for Railway compatibility while preserving local defaults.
- **Pre-deploy migrations**: `railway.json` runs `alembic upgrade head` before the app release and uses `/health` as the healthcheck. This keeps schema rollout tied to deploy instead of relying on a manual post-deploy step.
- **Cross-service variable references**: the app uses Railway variables from `Postgres` and `Redis`; the Postgres URL is composed with the `postgresql+asyncpg://` scheme so SQLAlchemy async uses the correct driver.
- **Deployment is not done until public smoke passes**: success required `/health` 200, `/docs` 200, and a real signup -> login -> bearer `/auth/me` flow against the Railway URL.

### ⚠️ Gotchas debugged

- **Railway OAuth/token state can look partially valid**:
  - **Symptom**: `railway whoami` and project/service creation worked, but database template creation returned `Unauthorized`
  - **Root cause**: Railway CLI/API auth or plan state was not fully usable for template fetching immediately after subscription/login changes
  - **Fix**: Create PostgreSQL and Redis from the dashboard, then resume CLI-driven variable binding and deployment
- **Project link can disappear after logout/login**:
  - **Symptom**: after refreshing Railway auth, `railway status` returned `No linked project found`
  - **Root cause**: local Railway project linkage was cleared during the auth reset
  - **Fix**: relink directly with project ID and production environment before continuing deploy work
- **Default Postgres URL is not enough for async SQLAlchemy**:
  - **Symptom**: Railway's `DATABASE_URL` starts with `postgresql://`
  - **Root cause**: this app uses SQLAlchemy async with `asyncpg`, which expects the `postgresql+asyncpg://` dialect URL
  - **Fix**: compose `DATABASE_URL` for `mnemo-api` from Postgres variable references with the async dialect prefix
- **Exec-form Docker CMD does not expand `$PORT`**:
  - **Symptom**: the original image always listened on `8000`
  - **Root cause**: JSON exec-form Docker commands do not shell-expand environment variables
  - **Fix**: use `sh -c "uvicorn ... --port ${PORT:-8000}"`

### 💼 Interview soundbites

- "I deployed the same Dockerized FastAPI app to Railway with managed Postgres and Redis, then verified the public API with real auth flow smoke tests."
- "The app's Railway config runs Alembic before release and healthchecks `/health`, so schema migration and liveness are part of the deployment contract."
- "I kept deploy-time secrets out of the repository and image. Railway injects database, Redis, JWT, cache, and rate-limit settings as service variables."
- "Because this app uses SQLAlchemy async, I composed the production database URL with `postgresql+asyncpg://` instead of blindly using the default Postgres URL."
- "I do not call a deployment complete just because the build succeeds; I checked `/health`, `/docs`, and a signup/login/protected endpoint flow against the live URL."

### 📚 Sources

- [Railway Docs: Quick Start](https://docs.railway.com/quick-start)

---

*— end of file. 每个新 commit 关闭时,在这条线之上、上一条 commit 之下追加新 section,append-only。*
