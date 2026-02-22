# OpenClaw Python Rewrite - Work Plan

## TL;DR

> **Quick Summary**: 将OpenClaw（TypeScript个人AI助手）完整重写为Python版本，采用混用策略：核心Agent/LLM使用pi-mono-*包，Gateway/消息渠道/扩展功能自研。TDD开发，Phase 1专注CLI/TUI，后续考虑Web UI。
> 
> **Deliverables**:
> - 完整的Python版OpenClaw CLI应用
> - Gateway WebSocket服务器（部分协议兼容TypeScript版本）
> - 多消息渠道支持（Telegram, Discord, Slack, WhatsApp, Signal等）
> - 记忆系统（向量索引、语义搜索）
> - 浏览器控制、Canvas主机、Node主机
> - 插件系统和Cron任务
> - 完整的测试套件（TDD）
> 
> **Estimated Effort**: XL (6-12个月)
> **Parallel Execution**: YES - 多波次并行
> **Critical Path**: 基础设施 → Gateway → Agent集成 → 渠道 → 扩展功能

---

## Context

### Original Request
用户希望用Python重写开源项目OpenClaw (https://github.com/openclaw/openclaw)，完整重写所有功能，跨平台CLI，协议部分兼容TypeScript版本。

### Interview Summary
**Key Discussions**:
- **依赖策略**: 混用模式 - pi-mono-ai/agent/tui/coding直接使用，Gateway/渠道/扩展自研
- **协议兼容**: 部分兼容 - 核心WebSocket RPC协议兼容，允许Python特定扩展
- **Web UI**: 渐进式 - Phase 1不做，Phase 2考虑
- **测试策略**: TDD - 测试驱动开发

**Research Findings**:
- pi-mono-*包已在PyPI发布（v0.1.0, 2026-02-21, owner: pengzhen）
- 消息渠道Python库：Telegram(aiogram), Discord(nextcord), Slack(slack-sdk), WhatsApp(whatsapp-api-python), Signal(pysignal-cli), Matrix(matrix-nio)

### Gap Analysis (Self-Performed)
**Identified Gaps** (addressed):
- **协议细节**: 需要研究TypeScript版本的RPC协议定义
- **pi-mono-* API边界**: 需要明确哪些功能由pi-mono-*提供，哪些需要扩展
- **消息渠道优先级**: 需要确定先实现哪些渠道
- **部署方式**: CLI作为守护进程运行的方式

---

## Work Objectives

### Core Objective
用Python完整重写OpenClaw个人AI助手，实现：
1. 本地优先的Gateway控制平面
2. 多渠道消息收发
3. Agent路由和工具调用
4. 记忆系统
5. 扩展功能（浏览器、Canvas、Node、Cron、插件）

### Concrete Deliverables
- `src/infra/` - 基础设施模块
- `src/config/` - Pydantic配置系统
- `src/gateway/` - WebSocket服务器 + RPC协议
- `src/channels/` - 渠道抽象层 + 各渠道实现
- `src/memory/` - 向量索引 + 语义搜索
- `src/tools/` - 工具注册表 + 自定义工具
- `src/browser/` - Playwright浏览器控制
- `src/canvas/` - Canvas主机
- `src/node/` - Node主机
- `src/cron/` - 定时任务
- `src/plugins/` - 插件系统
- `src/cli/` - Typer CLI入口
- `tests/` - 完整测试套件

### Definition of Done
- [ ] 所有模块有单元测试，覆盖率≥80%
- [ ] Gateway能与TypeScript版本的核心协议互操作
- [ ] 至少3个消息渠道可用（Telegram, Discord, Slack）
- [ ] CLI可启动并处理基本对话
- [ ] 记忆系统支持语义搜索
- [ ] 浏览器控制可用
- [ ] 所有测试通过：`pytest tests/`

### Must Have
- pi-mono-*作为核心依赖
- TDD开发流程
- Pydantic配置验证
- WebSocket Gateway
- 至少3个消息渠道
- 记忆系统
- CLI入口点

### Must NOT Have (Guardrails)
- **不要**在Phase 1实现Web UI
- **不要**完全重写pi-mono-*已有的功能（使用而非重造）
- **不要**偏离OpenClaw的核心架构设计
- **不要**跳过测试（TDD强制）
- **不要**引入不必要的抽象层
- **不要**在协议兼容性上妥协核心功能

---

## Verification Strategy (MANDATORY)

> **ZERO HUMAN INTERVENTION** — ALL verification is agent-executed. No exceptions.

### Test Decision
- **Infrastructure exists**: NO (需要创建)
- **Automated tests**: TDD (测试驱动开发)
- **Framework**: pytest + pytest-asyncio
- **TDD Workflow**: 每个任务遵循 RED (failing test) → GREEN (minimal impl) → REFACTOR

### QA Policy
Every task MUST include agent-executed QA scenarios.
Evidence saved to `.sisyphus/evidence/task-{N}-{scenario-slug}.{ext}`.

- **CLI/TUI**: Use interactive_bash (tmux) — Run command, send keystrokes, validate output
- **API/Backend**: Use Bash (curl) — Send requests, assert status + response fields
- **Library/Module**: Use Bash (pytest) — Run tests, verify coverage
- **Integration**: Use Bash — Run full system, test end-to-end flows

---

## Execution Strategy

### Parallel Execution Waves

```
Wave 1 (Foundation - 最大并行):
├── Task 1: Project scaffolding + pyproject.toml [quick]
├── Task 2: infra/ 基础设施模块 [quick]
├── Task 3: config/ Pydantic配置系统 [quick]
├── Task 4: logging/ 结构化日志 [quick]
├── Task 5: Type definitions + constants [quick]
├── Task 6: Test infrastructure setup [quick]
└── Task 7: CLI skeleton (Typer) [quick]

Wave 2 (Gateway Core):
├── Task 8: Gateway WebSocket server [deep]
├── Task 9: RPC protocol definitions [deep]
├── Task 10: Session management [quick]
└── Task 11: Event system [quick]

Wave 3 (Agent Integration):
├── Task 12: pi-mono-ai integration wrapper [quick]
├── Task 13: pi-mono-agent integration [quick]
├── Task 14: Tool registry + built-in tools [unspecified-high]
├── Task 15: System prompt builder [quick]
└── Task 16: Agent router (multi-agent) [deep]

Wave 4 (Channels - 最大并行):
├── Task 17: Channel abstraction layer [deep]
├── Task 18: Telegram channel (aiogram) [unspecified-high]
├── Task 19: Discord channel (nextcord) [unspecified-high]
├── Task 20: Slack channel (slack-sdk) [unspecified-high]
├── Task 21: WhatsApp channel [unspecified-high]
├── Task 22: Signal channel [unspecified-high]
└── Task 23: Matrix channel (matrix-nio) [unspecified-high]

Wave 5 (Memory System):
├── Task 24: Memory index interface [quick]
├── Task 25: Embedding provider (OpenAI/sentence-transformers) [quick]
├── Task 26: Vector store (sqlite-vss/ChromaDB) [unspecified-high]
└── Task 27: Hybrid search (keyword + semantic) [deep]

Wave 6 (Extension Features):
├── Task 28: Browser control (Playwright) [unspecified-high]
├── Task 29: Canvas host [unspecified-high]
├── Task 30: Node host [unspecified-high]
├── Task 31: Cron jobs (APScheduler) [quick]
└── Task 32: Plugin system [deep]

Wave 7 (Integration & Polish):
├── Task 33: Daemon mode [quick]
├── Task 34: CLI commands complete [quick]
├── Task 35: Error handling + recovery [unspecified-high]
├── Task 36: Configuration hot-reload [quick]
└── Task 37: Security module (pairing) [unspecified-high]

Wave 8 (TUI):
├── Task 38: pi-mono-tui integration [visual-engineering]
├── Task 39: TUI layout design [visual-engineering]
├── Task 40: TUI chat interface [visual-engineering]
└── Task 41: TUI channel switcher [visual-engineering]

Wave FINAL (Verification):
├── Task F1: Protocol compatibility test [oracle]
├── Task F2: Code quality review [unspecified-high]
├── Task F3: Integration tests [deep]
└── Task F4: Documentation [writing]

Critical Path: T1-T7 → T8-T11 → T12-T16 → T17 → T18-T23 → T24-T27 → T28-T32 → T33-T37 → T38-T41 → F1-F4
Parallel Speedup: ~60% faster than sequential
Max Concurrent: 7 (Waves 1 & 4)
```

### Dependency Matrix (Key Tasks)

| Task | Depends On | Blocks |
|------|------------|--------|
| 1-7 | — | 8-41 |
| 8-11 | 1-7 | 12-23, 33-37 |
| 12-16 | 8-11 | 17-23 |
| 17 | 12-16 | 18-23 |
| 18-23 | 17 | F1-F4 |
| 24-27 | 12-16 | F1-F4 |
| 28-32 | 8-11 | F1-F4 |
| 33-37 | 8-11, 17 | F1-F4 |
| 38-41 | 1-7 | F1-F4 |
| F1-F4 | ALL | — |

### Agent Dispatch Summary

- **Wave 1**: **7 quick** — All foundation tasks are quick/trivial
- **Wave 2**: **2 deep + 2 quick** — Gateway core needs deep thinking
- **Wave 3**: **1 deep + 4 quick** — Agent integration is mostly wrapper work
- **Wave 4**: **1 deep + 6 unspecified-high** — Channels are parallel, each is substantial
- **Wave 5**: **1 deep + 2 quick + 1 unspecified-high** — Memory system
- **Wave 6**: **1 deep + 1 quick + 3 unspecified-high** — Extensions
- **Wave 7**: **1 quick + 1 unspecified-high** — Integration
- **Wave 8**: **4 visual-engineering** — TUI
- **FINAL**: **1 oracle + 1 unspecified-high + 1 deep + 1 writing** — Verification

---

## TODOs

> Implementation + Test = ONE Task. Never separate.
> EVERY task MUST have: Recommended Agent Profile + Parallelization info + QA Scenarios.

---

### Wave 1: Foundation (7 tasks, ALL parallel)

- [ ] 1. Project Scaffolding + pyproject.toml

  **What to do**:
  - Create project structure following OpenClaw TypeScript layout
  - Setup `pyproject.toml` with uv
  - Add dependencies: pi-mono-ai, pi-mono-agent, pi-mono-tui, pi-mono-coding
  - Add dev dependencies: pytest, pytest-asyncio, ruff, mypy
  - Create `src/openclaw/__init__.py`
  - Setup `.gitignore`, `.python-version`

  **Must NOT do**:
  - Don't add unnecessary dependencies
  - Don't create complex build scripts

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: None needed (standard Python project setup)

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1 (with Tasks 2-7)
  - **Blocks**: All subsequent tasks
  - **Blocked By**: None

  **References**:
  - TypeScript version: `openclaw/package.json` - dependency structure
  - pi-mono-*: PyPI packages documentation

  **Acceptance Criteria**:
  - [ ] `pyproject.toml` exists with all dependencies
  - [ ] `src/openclaw/__init__.py` exists
  - [ ] `uv sync` succeeds
  - [ ] `pytest --collect-only` finds test infrastructure

  **QA Scenarios**:
  ```
  Scenario: Install and verify project structure
    Tool: Bash
    Steps:
      1. uv sync
      2. uv run python -c "import openclaw; print(openclaw.__version__)"
    Expected Result: Version printed without error
    Evidence: .sisyphus/evidence/task-01-install.log
  ```

  **Commit**: YES
  - Message: `feat(foundation): project scaffolding`
  - Files: pyproject.toml, src/openclaw/__init__.py, .gitignore

- [ ] 2. infra/ 基础设施模块

  **What to do**:
  - Create `src/openclaw/infra/__init__.py`
  - Implement `env.py`: environment variable loading (pydantic-settings)
  - Implement `errors.py`: custom exception hierarchy
  - Implement `ports.py`: port management utilities
  - Implement `constants.py`: global constants

  **Must NOT do**:
  - Don't add business logic to infra
  - Don't create circular imports

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1
  - **Blocks**: Wave 2+ tasks
  - **Blocked By**: Task 1

  **References**:
  - TypeScript: `openclaw/src/infra/` - structure reference
  - pydantic-settings docs: https://docs.pydantic.dev/latest/concepts/pydantic_settings/

  **Acceptance Criteria**:
  - [ ] `tests/infra/test_env.py` passes
  - [ ] `tests/infra/test_errors.py` passes
  - [ ] Custom exceptions can be raised and caught
  - [ ] Environment variables loaded correctly

  **QA Scenarios**:
  ```
  Scenario: Environment loading works
    Tool: Bash
    Steps:
      1. export OPENCLAW_DEBUG=true
      2. python -c "from openclaw.infra.env import settings; print(settings.debug)"
    Expected Result: "true" printed
    Evidence: .sisyphus/evidence/task-02-env.log
  ```

  **Commit**: NO (groups with Wave 1)

- [ ] 3. config/ Pydantic配置系统

  **What to do**:
  - Create `src/openclaw/config/__init__.py`
  - Implement `schema.py`: Pydantic models for all config sections
  - Implement `loader.py`: config file loading (YAML + env override)
  - Implement `validator.py`: cross-field validation
  - Support hot-reload capability (file watcher)

  **Must NOT do**:
  - Don't use JSON5 (use YAML instead, more Pythonic)
  - Don't hardcode defaults in multiple places

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1
  - **Blocks**: Gateway, CLI
  - **Blocked By**: Task 1

  **References**:
  - TypeScript: `openclaw/src/config/` - Zod schema structure
  - Pydantic v2 docs: https://docs.pydantic.dev/latest/

  **Acceptance Criteria**:
  - [ ] `tests/config/test_schema.py` passes
  - [ ] `tests/config/test_loader.py` passes
  - [ ] Config can be loaded from YAML file
  - [ ] Env variables override file config

  **QA Scenarios**:
  ```
  Scenario: Config loading from YAML
    Tool: Bash
    Steps:
      1. Create test config.yaml
      2. python -c "from openclaw.config import load_config; c = load_config('test.yaml'); print(c.gateway.port)"
    Expected Result: Port value printed
    Evidence: .sisyphus/evidence/task-03-config.log
  ```

  **Commit**: NO (groups with Wave 1)

- [ ] 4. logging/ 结构化日志

  **What to do**:
  - Create `src/openclaw/logging/__init__.py`
  - Implement structured logging with JSON output option
  - Add context fields (session_id, channel, agent)
  - Support log level configuration
  - Add file rotation support

  **Must NOT do**:
  - Don't use print() for logging
  - Don't log sensitive data (API keys, tokens)

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1
  - **Blocks**: All modules that need logging
  - **Blocked By**: Task 1

  **References**:
  - TypeScript: `openclaw/src/logging/` - tslog patterns
  - Python structlog: https://www.structlog.org/

  **Acceptance Criteria**:
  - [ ] `tests/logging/test_logger.py` passes
  - [ ] JSON format output works
  - [ ] Context fields are preserved

  **QA Scenarios**:
  ```
  Scenario: Structured logging output
    Tool: Bash
    Steps:
      1. python -c "from openclaw.logging import get_logger; log = get_logger('test'); log.info('hello', extra={'key': 'value'})"
    Expected Result: JSON formatted log with key=value
    Evidence: .sisyphus/evidence/task-04-logging.log
  ```

  **Commit**: NO (groups with Wave 1)

- [ ] 5. Type Definitions + Constants

  **What to do**:
  - Create `src/openclaw/types/__init__.py`
  - Define core types: Message, Event, Tool, Channel, Session
  - Create `src/openclaw/constants.py`: version, defaults
  - Add Protocol/TypedDict for RPC messages

  **Must NOT do**:
  - Don't duplicate types from pi-mono-*
  - Don't use `Any` without justification

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1
  - **Blocks**: All typed modules
  - **Blocked By**: Task 1

  **References**:
  - TypeScript: `openclaw/src/globals.ts` - type definitions
  - pi-mono-ai: Check what types it exports

  **Acceptance Criteria**:
  - [ ] `tests/types/test_types.py` passes
  - [ ] mypy --strict passes for types module

  **QA Scenarios**:
  ```
  Scenario: Type checking passes
    Tool: Bash
    Steps:
      1. mypy src/openclaw/types --strict
    Expected Result: Success: no issues found
    Evidence: .sisyphus/evidence/task-05-types.log
  ```

  **Commit**: NO (groups with Wave 1)

- [ ] 6. Test Infrastructure Setup

  **What to do**:
  - Create `tests/conftest.py`: shared fixtures
  - Create `tests/fixtures/`: mock data, test configs
  - Setup pytest-asyncio for async tests
  - Create test utilities: mock_gateway, mock_channel, mock_agent
  - Configure pytest in pyproject.toml

  **Must NOT do**:
  - Don't create production code in tests/
  - Don't skip fixture cleanup

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1
  - **Blocks**: All test-dependent tasks
  - **Blocked By**: Task 1

  **References**:
  - pytest docs: https://docs.pytest.org/
  - pytest-asyncio: https://pytest-asyncio.readthedocs.io/

  **Acceptance Criteria**:
  - [ ] `pytest --collect-only` shows test infrastructure
  - [ ] Async test fixture works
  - [ ] Mock utilities are importable

  **QA Scenarios**:
  ```
  Scenario: Test infrastructure works
    Tool: Bash
    Steps:
      1. pytest tests/conftest.py -v
      2. pytest --fixtures | grep mock_gateway
    Expected Result: Fixtures listed
    Evidence: .sisyphus/evidence/task-06-tests.log
  ```

  **Commit**: NO (groups with Wave 1)

- [ ] 7. CLI Skeleton (Typer)

  **What to do**:
  - Create `src/openclaw/cli/__init__.py`
  - Implement main CLI entry point with Typer
  - Add subcommands: `gateway`, `channel`, `agent`, `config`
  - Implement `--version`, `--help`, `--debug` flags
  - Create `__main__.py` for `python -m openclaw`

  **Must NOT do**:
  - Don't implement command logic yet (just skeleton)
  - Don't add interactive prompts yet

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1
  - **Blocks**: Wave 7 CLI completion
  - **Blocked By**: Task 1

  **References**:
  - Typer docs: https://typer.tiangolo.com/
  - TypeScript: `openclaw/src/cli/` - command structure

  **Acceptance Criteria**:
  - [ ] `python -m openclaw --help` shows help
  - [ ] `python -m openclaw --version` shows version
  - [ ] Subcommands are registered

  **QA Scenarios**:
  ```
  Scenario: CLI help works
    Tool: Bash
    Steps:
      1. python -m openclaw --help
      2. python -m openclaw gateway --help
    Expected Result: Help text displayed
    Evidence: .sisyphus/evidence/task-07-cli.log
  ```

  **Commit**: YES
  - Message: `feat(foundation): wave 1 complete - project scaffolding and infrastructure`
  - Files: All Wave 1 files
  - Pre-commit: `pytest tests/ tests/infra tests/config tests/logging tests/types -v`

---

### Wave 2: Gateway Core (4 tasks)

- [ ] 8. Gateway WebSocket Server

  **What to do**:
  - Create `src/openclaw/gateway/__init__.py`
  - Implement WebSocket server using `websockets` library
  - Support multiple client connections
  - Implement message queue and broadcast
  - Add heartbeat/ping-pong mechanism
  - Implement graceful shutdown

  **Must NOT do**:
  - Don't use aiohttp (use pure websockets for simplicity)
  - Don't block the event loop

  **Recommended Agent Profile**:
  - **Category**: `deep`
  - **Skills**: None needed (async WebSocket is standard)

  **Parallelization**:
  - **Can Run In Parallel**: NO (deep task, needs focus)
  - **Parallel Group**: Sequential after Wave 1
  - **Blocks**: Tasks 9-11, Wave 3-8
  - **Blocked By**: Tasks 1-7

  **References**:
  - TypeScript: `openclaw/src/gateway/` - server implementation
  - websockets docs: https://websockets.readthedocs.io/

  **Acceptance Criteria**:
  - [ ] `tests/gateway/test_server.py` passes
  - [ ] WebSocket server starts and accepts connections
  - [ ] Multiple clients can connect simultaneously
  - [ ] Heartbeat works correctly

  **QA Scenarios**:
  ```
  Scenario: WebSocket server starts and accepts connections
    Tool: Bash
    Steps:
      1. python -m openclaw gateway start --port 8765 &
      2. sleep 2
      3. python -c "import asyncio; import websockets; async def test(): async with websockets.connect('ws://localhost:8765') as ws: await ws.send('test'); print(await ws.recv()); asyncio.run(test())"
      4. pkill -f "openclaw gateway"
    Expected Result: Connection established, echo received
    Evidence: .sisyphus/evidence/task-08-gateway.log

  Scenario: Multiple clients can connect
    Tool: Bash
    Steps:
      1. Start gateway server
      2. Connect 3 clients simultaneously
      3. Broadcast message from client 1
      4. Verify client 2 and 3 receive it
    Expected Result: All clients receive broadcast
    Evidence: .sisyphus/evidence/task-08-gateway-multi.log
  ```

  **Commit**: NO (groups with Wave 2)

- [ ] 9. RPC Protocol Definitions

  **What to do**:
  - Create `src/openclaw/gateway/rpc.py`
  - Define RPC message types (Request, Response, Notification)
  - Implement message serialization (JSON)
  - Implement message validation
  - Document protocol compatibility with TypeScript version
  - Create protocol version negotiation

  **Must NOT do**:
  - Don't deviate from TypeScript protocol for core messages
  - Don't use pickle (security risk)

  **Recommended Agent Profile**:
  - **Category**: `deep`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Parallel Group**: Sequential after Task 8
  - **Blocks**: All RPC-using modules
  - **Blocked By**: Task 8

  **References**:
  - TypeScript: `openclaw/src/gateway/rpc.ts` - protocol definition
  - JSON-RPC 2.0 spec: https://www.jsonrpc.org/specification

  **Acceptance Criteria**:
  - [ ] `tests/gateway/test_rpc.py` passes
  - [ ] Messages serialize/deserialize correctly
  - [ ] Protocol version negotiation works

  **QA Scenarios**:
  ```
  Scenario: RPC message serialization
    Tool: Bash
    Steps:
      1. python -c "from openclaw.gateway.rpc import RPCRequest; r = RPCRequest(method='test', params={'a': 1}); print(r.model_dump_json())"
    Expected Result: Valid JSON output
    Evidence: .sisyphus/evidence/task-09-rpc.log
  ```

  **Commit**: NO (groups with Wave 2)

- [ ] 10. Session Management

  **What to do**:
  - Create `src/openclaw/gateway/session.py`
  - Implement session creation and tracking
  - Store session metadata (client info, channel, agent)
  - Implement session timeout and cleanup
  - Support session persistence (optional)

  **Must NOT do**:
  - Don't store sensitive data in plaintext
  - Don't leak sessions between clients

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Task 11)
  - **Parallel Group**: Wave 2
  - **Blocks**: Agent router
  - **Blocked By**: Tasks 8-9

  **References**:
  - TypeScript: `openclaw/src/gateway/session.ts` - session structure

  **Acceptance Criteria**:
  - [ ] `tests/gateway/test_session.py` passes
  - [ ] Sessions are created on connect
  - [ ] Sessions are cleaned up on disconnect

  **QA Scenarios**:
  ```
  Scenario: Session lifecycle
    Tool: Bash
    Steps:
      1. Start gateway
      2. Connect client
      3. Check session exists
      4. Disconnect client
      5. Verify session cleaned up
    Expected Result: Session created and destroyed correctly
    Evidence: .sisyphus/evidence/task-10-session.log
  ```

  **Commit**: NO (groups with Wave 2)

- [ ] 11. Event System

  **What to do**:
  - Create `src/openclaw/gateway/events.py`
  - Define event types (message, tool_call, status, etc.)
  - Implement event emitter and listener pattern
  - Support event filtering and routing
  - Add event persistence hook

  **Must NOT do**:
  - Don't block on event handlers
  - Don't create event loops

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Task 10)
  - **Parallel Group**: Wave 2
  - **Blocks**: Channels, Tools
  - **Blocked By**: Tasks 8-9

  **References**:
  - TypeScript: `openclaw/src/gateway/events.ts` - event types

  **Acceptance Criteria**:
  - [ ] `tests/gateway/test_events.py` passes
  - [ ] Events can be emitted and received
  - [ ] Event filtering works

  **QA Scenarios**:
  ```
  Scenario: Event emission and handling
    Tool: Bash
    Steps:
      1. python -c "from openclaw.gateway.events import EventEmitter, Event; e = EventEmitter(); e.on('test', lambda x: print(x)); e.emit(Event(type='test', data='hello'))"
    Expected Result: 'hello' printed
    Evidence: .sisyphus/evidence/task-11-events.log
  ```

  **Commit**: YES
  - Message: `feat(gateway): wave 2 complete - WebSocket server and RPC protocol`
  - Files: src/openclaw/gateway/*
  - Pre-commit: `pytest tests/gateway -v`

---

### Wave 3: Agent Integration (5 tasks)

- [ ] 12. pi-mono-ai Integration Wrapper

  **What to do**:
  - Create `src/openclaw/llm/__init__.py`
  - Wrap pi-mono-ai for OpenClaw use
  - Configure model registry (Anthropic, OpenAI, local)
  - Add cost tracking integration
  - Implement streaming response handler

  **Must NOT do**:
  - Don't re-implement pi-mono-ai features
  - Don't break pi-mono-ai API compatibility

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: None needed (wrapper task)

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Tasks 13-14)
  - **Parallel Group**: Wave 3
  - **Blocks**: Tool registry, Agent router
  - **Blocked By**: Tasks 8-11

  **References**:
  - pi-mono-ai: PyPI package docs
  - TypeScript: `openclaw/src/agents/` - LLM integration patterns

  **Acceptance Criteria**:
  - [ ] `tests/llm/test_wrapper.py` passes
  - [ ] Can call Anthropic and OpenAI models
  - [ ] Streaming works correctly

  **QA Scenarios**:
  ```
  Scenario: LLM wrapper can call models
    Tool: Bash
    Steps:
      1. Set ANTHROPIC_API_KEY
      2. python -c "from openclaw.llm import get_model; m = get_model('claude-3-sonnet'); print(m.complete('Say hello'))"
    Expected Result: Model response received
    Evidence: .sisyphus/evidence/task-12-llm.log
  ```

  **Commit**: NO (groups with Wave 3)

- [ ] 13. pi-mono-agent Integration

  **What to do**:
  - Create `src/openclaw/agents/__init__.py`
  - Wrap pi-mono-agent for OpenClaw
  - Configure agent with OpenClaw tools
  - Implement agent lifecycle (create, run, stop)
  - Add agent state persistence hook

  **Must NOT do**:
  - Don't duplicate agent core logic
  - Don't create tight coupling to pi-mono-agent internals

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Tasks 12, 14)
  - **Parallel Group**: Wave 3
  - **Blocks**: Tool registry, Agent router
  - **Blocked By**: Tasks 8-11

  **References**:
  - pi-mono-agent: PyPI package docs
  - TypeScript: `openclaw/src/agents/` - agent patterns

  **Acceptance Criteria**:
  - [ ] `tests/agents/test_agent.py` passes
  - [ ] Agent can be created and run
  - [ ] Tool calling works

  **QA Scenarios**:
  ```
  Scenario: Agent integration works
    Tool: Bash
    Steps:
      1. python -c "from openclaw.agents import Agent; a = Agent(); print(a.run('What is 2+2?'))"
    Expected Result: Agent response with correct answer
    Evidence: .sisyphus/evidence/task-13-agent.log
  ```

  **Commit**: NO (groups with Wave 3)

- [ ] 14. Tool Registry + Built-in Tools

  **What to do**:
  - Create `src/openclaw/tools/__init__.py`
  - Implement tool registry (register, list, get)
  - Integrate pi-mono-coding tools as base
  - Add OpenClaw-specific tools:
    - `channel_send`: Send message to channel
    - `memory_store`: Store to memory
    - `memory_search`: Search memory
  - Implement tool validation and error handling

  **Must NOT do**:
  - Don't duplicate pi-mono-coding tools
  - Don't allow arbitrary code execution without sandbox

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Tasks 12-13)
  - **Parallel Group**: Wave 3
  - **Blocks**: Agent router
  - **Blocked By**: Tasks 8-11

  **References**:
  - pi-mono-coding: Tool implementations
  - TypeScript: `openclaw/src/tools/` - tool patterns

  **Acceptance Criteria**:
  - [ ] `tests/tools/test_registry.py` passes
  - [ ] `tests/tools/test_builtin.py` passes
  - [ ] Tools can be registered and called
  - [ ] Error handling works

  **QA Scenarios**:
  ```
  Scenario: Tool registry works
    Tool: Bash
    Steps:
      1. python -c "from openclaw.tools import registry; print([t.name for t in registry.list()])"
    Expected Result: List of tool names including pi-mono-coding tools
    Evidence: .sisyphus/evidence/task-14-tools.log
  ```

  **Commit**: NO (groups with Wave 3)

- [ ] 15. System Prompt Builder

  **What to do**:
  - Create `src/openclaw/agents/prompts.py`
  - Implement modular prompt builder
  - Support context injection (channel, user, memory)
  - Add prompt templates for different scenarios
  - Implement prompt length management

  **Must NOT do**:
  - Don't hardcode all prompts (use templates)
  - Don't exceed context window limits

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Tasks 12-14, 16)
  - **Parallel Group**: Wave 3
  - **Blocks**: Agent router
  - **Blocked By**: Tasks 12-14

  **References**:
  - TypeScript: `openclaw/src/agents/prompts.ts` - prompt structure

  **Acceptance Criteria**:
  - [ ] `tests/agents/test_prompts.py` passes
  - [ ] Prompts can be built with context
  - [ ] Prompt length is managed

  **QA Scenarios**:
  ```
  Scenario: System prompt builder works
    Tool: Bash
    Steps:
      1. python -c "from openclaw.agents.prompts import build_system_prompt; p = build_system_prompt(channel='telegram', user='test'); print(len(p))"
    Expected Result: Prompt length printed
    Evidence: .sisyphus/evidence/task-15-prompts.log
  ```

  **Commit**: NO (groups with Wave 3)

- [ ] 16. Agent Router (Multi-Agent)

  **What to do**:
  - Create `src/openclaw/agents/router.py`
  - Implement agent routing by channel/account/peer
  - Support agent isolation (separate contexts)
  - Implement agent handoff (transfer conversation)
  - Add agent pool management

  **Must NOT do**:
  - Don't create shared state between isolated agents
  - Don't block on agent selection

  **Recommended Agent Profile**:
  - **Category**: `deep`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: NO (deep task)
  - **Parallel Group**: Sequential after Tasks 12-15
  - **Blocks**: Wave 4 (Channels)
  - **Blocked By**: Tasks 12-15

  **References**:
  - TypeScript: `openclaw/src/agents/router.ts` - routing logic

  **Acceptance Criteria**:
  - [ ] `tests/agents/test_router.py` passes
  - [ ] Agents are routed correctly
  - [ ] Agent isolation works

  **QA Scenarios**:
  ```
  Scenario: Agent routing works
    Tool: Bash
    Steps:
      1. python -c "from openclaw.agents.router import AgentRouter; r = AgentRouter(); a1 = r.get_agent('telegram', 'user1'); a2 = r.get_agent('discord', 'user1'); print(a1.id != a2.id)"
    Expected Result: True (different agents)
    Evidence: .sisyphus/evidence/task-16-router.log
  ```

  **Commit**: YES
  - Message: `feat(agents): wave 3 complete - agent integration and routing`
  - Files: src/openclaw/agents/*, src/openclaw/llm/*, src/openclaw/tools/*
  - Pre-commit: `pytest tests/agents tests/llm tests/tools -v`

---

### Wave 4: Channels (7 tasks, MAX PARALLEL)

### Wave 4: Channels (7 tasks, MAX PARALLEL)

---

### Wave 4: Channels (7 tasks, MAX PARALLEL)

- [ ] 17. Channel Abstraction Layer

  **What to do**:
  - Create `src/openclaw/channels/__init__.py`
  - Define `Channel` abstract base class
  - Define common interface:
    - `connect()`, `disconnect()`
    - `send(message)`, `receive()` (async iterator)
    - `get_me()`, `get_chat()`
  - Define `Message` type (unified across channels)
  - Define `Event` types (message, edit, delete, reaction, etc.)
  - Implement channel registry

  **Must NOT do**:
  - Don't leak channel-specific types through the interface
  - Don't create blocking methods

  **Recommended Agent Profile**:
  - **Category**: `deep`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: NO (foundation for all channels)
  - **Parallel Group**: Must complete before Tasks 18-23
  - **Blocks**: Tasks 18-23
  - **Blocked By**: Tasks 12-16

  **References**:
  - TypeScript: `openclaw/src/channels/` - channel interface
  - pi-mono-agent: Check for any channel-related types

  **Acceptance Criteria**:
  - [ ] `tests/channels/test_base.py` passes
  - [ ] Channel abstract class is well-defined
  - [ ] Message type is comprehensive

  **QA Scenarios**:
  ```
  Scenario: Channel base class is importable
    Tool: Bash
    Steps:
      1. python -c "from openclaw.channels import Channel, Message; print(Channel.__abstractmethods__)"
    Expected Result: Set of abstract methods
    Evidence: .sisyphus/evidence/task-17-channel-base.log
  ```

  **Commit**: NO (blocks Wave 4)

- [ ] 18. Telegram Channel (aiogram)

  **What to do**:
  - Create `src/openclaw/channels/telegram.py`
  - Implement `TelegramChannel` using aiogram
  - Support: text, photo, video, document, inline buttons
  - Implement webhook and polling modes
  - Map Telegram types to OpenClaw Message

  **Must NOT do**:
  - Don't use deprecated telegram-bot-api methods
  - Don't block on long polling

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 4 (with Tasks 19-23)
  - **Blocks**: Final verification
  - **Blocked By**: Task 17

  **References**:
  - aiogram docs: https://docs.aiogram.dev/
  - TypeScript: `openclaw/src/telegram/` - implementation

  **Acceptance Criteria**:
  - [ ] `tests/channels/test_telegram.py` passes
  - [ ] Can connect to Telegram (with test bot token)
  - [ ] Messages are sent and received correctly

  **QA Scenarios**:
  ```
  Scenario: Telegram channel can be created
    Tool: Bash
    Steps:
      1. python -c "from openclaw.channels.telegram import TelegramChannel; c = TelegramChannel(token='test_token'); print(type(c))"
    Expected Result: TelegramChannel type
    Evidence: .sisyphus/evidence/task-18-telegram.log
  ```

  **Commit**: NO (groups with Wave 4)

- [ ] 19. Discord Channel (nextcord)

  **What to do**:
  - Create `src/openclaw/channels/discord.py`
  - Implement `DiscordChannel` using nextcord
  - Support: text messages, embeds, reactions, slash commands
  - Map Discord types to OpenClaw Message

  **Must NOT do**:
  - Don't use discord.py (use nextcord for better async)
  - Don't respond to bot messages (prevent loops)

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 4
  - **Blocks**: Final verification
  - **Blocked By**: Task 17

  **References**:
  - nextcord docs: https://docs.nextcord.dev/
  - TypeScript: `openclaw/src/discord/` - implementation

  **Acceptance Criteria**:
  - [ ] `tests/channels/test_discord.py` passes
  - [ ] Can connect to Discord (with test bot token)
  - [ ] Messages are sent and received correctly

  **QA Scenarios**:
  ```
  Scenario: Discord channel can be created
    Tool: Bash
    Steps:
      1. python -c "from openclaw.channels.discord import DiscordChannel; c = DiscordChannel(token='test_token'); print(type(c))"
    Expected Result: DiscordChannel type
    Evidence: .sisyphus/evidence/task-19-discord.log
  ```

  **Commit**: NO (groups with Wave 4)

- [ ] 20. Slack Channel (slack-sdk)

  **What to do**:
  - Create `src/openclaw/channels/slack.py`
  - Implement `SlackChannel` using slack-sdk
  - Support: messages, threads, reactions, blocks
  - Use Socket Mode for real-time events
  - Map Slack types to OpenClaw Message

  **Must NOT do**:
  - Don't use RTM API (deprecated, use Socket Mode)
  - Don't post to channels without permission

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 4
  - **Blocks**: Final verification
  - **Blocked By**: Task 17

  **References**:
  - slack-sdk docs: https://slack.dev/python-slack-sdk/
  - TypeScript: `openclaw/src/slack/` - implementation

  **Acceptance Criteria**:
  - [ ] `tests/channels/test_slack.py` passes
  - [ ] Can connect to Slack (with test bot token)
  - [ ] Messages are sent and received correctly

  **QA Scenarios**:
  ```
  Scenario: Slack channel can be created
    Tool: Bash
    Steps:
      1. python -c "from openclaw.channels.slack import SlackChannel; c = SlackChannel(token='test_token'); print(type(c))"
    Expected Result: SlackChannel type
    Evidence: .sisyphus/evidence/task-20-slack.log
  ```

  **Commit**: NO (groups with Wave 4)

- [ ] 21. WhatsApp Channel

  **What to do**:
  - Create `src/openclaw/channels/whatsapp.py`
  - Research best Python library (whatsapp-api-python or Twilio)
  - Implement `WhatsAppChannel`
  - Support: text, media, location
  - Map WhatsApp types to OpenClaw Message

  **Must NOT do**:
  - Don't use personal WhatsApp scraping (violates ToS)
  - Use official Business API only

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 4
  - **Blocks**: Final verification
  - **Blocked By**: Task 17

  **References**:
  - TypeScript: `openclaw/src/whatsapp/` - implementation
  - WhatsApp Business API docs

  **Acceptance Criteria**:
  - [ ] `tests/channels/test_whatsapp.py` passes
  - [ ] Channel stub works correctly

  **QA Scenarios**:
  ```
  Scenario: WhatsApp channel stub works
    Tool: Bash
    Steps:
      1. python -c "from openclaw.channels.whatsapp import WhatsAppChannel; print('OK')"
    Expected Result: OK
    Evidence: .sisyphus/evidence/task-21-whatsapp.log
  ```

  **Commit**: NO (groups with Wave 4)

- [ ] 22. Signal Channel

  **What to do**:
  - Create `src/openclaw/channels/signal.py`
  - Research pysignal-cli or signal-cli wrapper
  - Implement `SignalChannel`
  - Support: text, attachments
  - Map Signal types to OpenClaw Message

  **Must NOT do**:
  - Don't store Signal encryption keys insecurely
  - Don't bypass signal-cli security

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 4
  - **Blocks**: Final verification
  - **Blocked By**: Task 17

  **References**:
  - TypeScript: `openclaw/src/signal/` - implementation
  - signal-cli docs: https://github.com/AsamK/signal-cli

  **Acceptance Criteria**:
  - [ ] `tests/channels/test_signal.py` passes
  - [ ] Channel stub works correctly

  **QA Scenarios**:
  ```
  Scenario: Signal channel stub works
    Tool: Bash
    Steps:
      1. python -c "from openclaw.channels.signal import SignalChannel; print('OK')"
    Expected Result: OK
    Evidence: .sisyphus/evidence/task-22-signal.log
  ```

  **Commit**: NO (groups with Wave 4)

- [ ] 23. Matrix Channel (matrix-nio)

  **What to do**:
  - Create `src/openclaw/channels/matrix.py`
  - Implement `MatrixChannel` using matrix-nio
  - Support: text, media, reactions
  - Support E2EE (optional)
  - Map Matrix types to OpenClaw Message

  **Must NOT do**:
  - Don't store Matrix access tokens in plaintext
  - Don't sync all rooms on startup (too slow)

  **Recommended Agent Profile**:
  - **Category**: `unspecified-high`
  - **Skills**: None needed

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 4
  - **Blocks**: Final verification
  - **Blocked By**: Task 17

  **References**:
  - matrix-nio docs: https://matrix-nio.readthedocs.io/
  - TypeScript: `openclaw/extensions/matrix/` - implementation

  **Acceptance Criteria**:
  - [ ] `tests/channels/test_matrix.py` passes
  - [ ] Can connect to Matrix homeserver
  - [ ] Messages are sent and received correctly

  **QA Scenarios**:
  ```
  Scenario: Matrix channel can be created
    Tool: Bash
    Steps:
      1. python -c "from openclaw.channels.matrix import MatrixChannel; c = MatrixChannel(homeserver='https://matrix.org', user='test', password='test'); print(type(c))"
    Expected Result: MatrixChannel type
    Evidence: .sisyphus/evidence/task-23-matrix.log
  ```

  **Commit**: YES
  - Message: `feat(channels): wave 4 complete - channel abstraction and implementations`
  - Files: src/openclaw/channels/*
  - Pre-commit: `pytest tests/channels -v`

---

### Wave 5: Memory System (4 tasks)

- [ ] 24. Memory Index Interface
  - Create `src/openclaw/memory/__init__.py` with `MemoryStore` abstract interface
  - Define types: `Memory`, `MemoryQuery`, `MemoryResult`
  - Implement in-memory store for testing
  - **Agent**: quick | **Parallel**: YES (with T25) | **Commit**: NO

- [ ] 25. Embedding Provider
  - Create `src/openclaw/memory/embeddings.py`
  - Support OpenAI text-embedding-3 and sentence-transformers (local)
  - Implement batch embedding with caching
  - **Agent**: quick | **Parallel**: YES (with T24) | **Commit**: NO

- [ ] 26. Vector Store (sqlite-vss/ChromaDB)
  - Create `src/openclaw/memory/vectorstore.py`
  - Choose: sqlite-vss or ChromaDB, implement `VectorMemoryStore`
  - Support CRUD and similarity search
  - **Agent**: unspecified-high | **Parallel**: NO | **Commit**: NO

- [ ] 27. Hybrid Search (Keyword + Semantic)
  - Create `src/openclaw/memory/search.py`
  - Combine BM25 keyword + vector similarity
  - Implement result ranking, fusion, and filters
  - **Agent**: deep | **Parallel**: NO | **Commit**: YES
  - Pre-commit: `pytest tests/memory -v`

### Wave 6: Extension Features (5 tasks)

- [ ] 28. Browser Control (Playwright)
  - Create `src/openclaw/browser/__init__.py`
  - Use Playwright for navigate, click, type, screenshot
  - Expose as agent tools with optional sandbox
  - **Agent**: unspecified-high | **Parallel**: YES | **Commit**: NO

- [ ] 29. Canvas Host
  - Create `src/openclaw/canvas/__init__.py`
  - Implement Canvas protocol for real-time visualization via WebSocket
  - Define Canvas tools for agent
  - **Agent**: unspecified-high | **Parallel**: YES | **Commit**: NO

- [ ] 30. Node Host
  - Create `src/openclaw/node/__init__.py`
  - Implement Node protocol for device nodes
  - Support registration, discovery, node-to-gateway communication
  - **Agent**: unspecified-high | **Parallel**: YES | **Commit**: NO

- [ ] 31. Cron Jobs (APScheduler)
  - Create `src/openclaw/cron/__init__.py`
  - Use APScheduler with cron expressions
  - Integrate with Gateway events, add CLI commands
  - **Agent**: quick | **Parallel**: YES | **Commit**: NO

- [ ] 32. Plugin System
  - Create `src/openclaw/plugins/__init__.py`
  - Use entry points for discovery, define plugin interface/hooks
  - Support configuration and isolation
  - **Agent**: deep | **Parallel**: YES | **Commit**: YES
  - Pre-commit: `pytest tests/browser tests/canvas tests/node tests/cron tests/plugins -v`

---

### Wave 7: Integration & Polish (5 tasks)

- [ ] 33. Daemon Mode
  - Create `src/openclaw/daemon/__init__.py`
  - Implement start/stop/restart, PID file management, log rotation
  - Add optional systemd service file
  - **Agent**: quick | **Parallel**: YES | **Commit**: NO

- [ ] 34. CLI Commands Complete
  - Complete: `start`, `stop`, `channel list/add/remove`, `agent list/switch`, `config edit/show`, `logs`
  - Ensure machine-readable output options
  - **Agent**: quick | **Parallel**: YES | **Commit**: NO

- [ ] 35. Error Handling + Recovery
  - Global error handling, graceful degradation for channel failures
  - Auto-reconnection, circuit breaker for external APIs
  - Context-rich error logging
  - **Agent**: unspecified-high | **Parallel**: YES | **Commit**: NO

- [ ] 36. Configuration Hot-Reload
  - Use watchdog for config file watching
  - Validate before applying, notify components
  - **Agent**: quick | **Parallel**: YES | **Commit**: NO

- [ ] 37. Security Module (Pairing)
  - Create `src/openclaw/security/__init__.py`
  - Device pairing protocol, key management
  - Optional message encryption, audit logging
  - **Agent**: unspecified-high | **Parallel**: YES | **Commit**: YES
  - Pre-commit: `pytest tests/daemon tests/security tests/test_error_handling.py -v`

---

### Wave 8: TUI (4 tasks)

- [ ] 38. pi-mono-tui Integration
  - Create `src/openclaw/tui/__init__.py`
  - Integrate pi-mono-tui, set up app structure and theme
  - **Agent**: visual-engineering | **Parallel**: YES | **Commit**: NO

- [ ] 39. TUI Layout Design
  - Design: Header (status/channel), Main chat, Input box, Sidebar
  - Responsive layout for terminal sizes
  - **Agent**: visual-engineering | **Parallel**: YES | **Commit**: NO

- [ ] 40. TUI Chat Interface
  - Message rendering (markdown), scrolling, multiline input
  - Send/receive animations (minimal)
  - **Agent**: visual-engineering | **Parallel**: YES | **Commit**: NO

- [ ] 41. TUI Channel Switcher
  - Channel selection UI with status indicators
  - Keyboard shortcuts, search/filter
  - **Agent**: visual-engineering | **Parallel**: YES | **Commit**: YES
  - Pre-commit: `pytest tests/tui -v`

---

## Final Verification Wave (MANDATORY)

- [ ] F1. **Protocol Compatibility Test** — `oracle`
  Verify Gateway RPC protocol compatibility with TypeScript version. Test message formats, event types, session handling. Run cross-version integration test.
  Output: `Protocol [N/N pass] | Session [N/N] | Events [N/N] | VERDICT: APPROVE/REJECT`

- [ ] F2. **Code Quality Review** — `unspecified-high`
  Run `ruff check` + `mypy --strict` + `pytest --cov`. Review all modules for: `# type: ignore`, bare `except`, print in prod, dead code. Check AI slop patterns.
  Output: `Lint [PASS/FAIL] | Type [PASS/FAIL] | Tests [N pass/N fail] | Coverage [X%] | VERDICT`

- [ ] F3. **Integration Tests** — `deep`
  End-to-end tests for: CLI start → Gateway up → Channel connect → Agent respond → Memory store → Tool execute. Test all implemented channels.
  Output: `E2E [N/N pass] | Channels [N/N working] | VERDICT`

- [ ] F4. **Documentation** — `writing`
  Generate README.md with: Installation, Quick Start, Configuration, Channel Setup, Plugin Development, API Reference.
  Output: `README [complete] | API docs [complete] | VERDICT`

---

## Commit Strategy

- **Per Wave**: One commit per completed wave with all tasks
- **Message Format**: `feat(phase-N): wave M - description`
- **Example**: `feat(phase-1): wave 1 - project scaffolding and infrastructure`

---

## Success Criteria

### Phase 1 Complete (Foundation)
```bash
pytest tests/infra tests/config tests/logging  # Expected: all pass
python -m openclaw --version                   # Expected: version output
```

### Phase 2 Complete (Gateway + Agent)
```bash
pytest tests/gateway tests/agents             # Expected: all pass
python -m openclaw gateway start --test       # Expected: Gateway starts, RPC works
```

### Phase 3 Complete (Channels)
```bash
pytest tests/channels                         # Expected: all pass
python -m openclaw channel test telegram      # Expected: channel connects (mock)
```

### Final Checklist
- [ ] All "Must Have" present
- [ ] All "Must NOT Have" absent
- [ ] All tests pass
- [ ] Coverage ≥ 80%
- [ ] Gateway protocol compatible with TypeScript version
- [ ] At least 3 channels working
- [ ] Memory system functional
- [ ] CLI fully operational
