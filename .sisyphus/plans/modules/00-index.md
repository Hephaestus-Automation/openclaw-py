# OpenClaw Python Rewrite - Module Plans Index

## 概述

本计划将OpenClaw Python重写拆分为**8个独立模块**，每个模块可独立开发和审查。

## 模块列表

| 模块 | 文件 | 任务数 | 预估时间 | 依赖 |
|------|------|--------|----------|------|
| 1. Foundation | [01-foundation.md](./01-foundation.md) | 7 | 2-3天 | 无 |
| 2. Gateway | [02-gateway.md](./02-gateway.md) | 4 | 3-4天 | Module 1 |
| 3. Agent | [03-agent.md](./03-agent.md) | 5 | 3-4天 | Module 1, 2 |
| 4. Channels | [04-channels.md](./04-channels.md) | 7 | 5-7天 | Module 1, 2, 3 |
| 5. Memory | [05-memory.md](./05-memory.md) | 4 | 3-4天 | Module 1, 3 |
| 6. Extensions | [06-extensions.md](./06-extensions.md) | 5 | 4-5天 | Module 1, 2 |
| 7. Integration | [07-integration.md](./07-integration.md) | 5 | 3-4天 | Module 1-6 (ALL) |
| 8. TUI | [08-tui.md](./08-tui.md) | 4 | 3-4天 | Module 1 |

**总计**: 41任务 | 26-35天

## 依赖关系图

```
                    ┌─────────────┐
                    │  Module 1   │
                    │ Foundation  │
                    └──────┬──────┘
                           │
           ┌───────────────┼───────────────┬───────────────┐
           │               │               │               │
           ▼               ▼               ▼               ▼
    ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
    │  Module 2   │ │  Module 6   │ │  Module 8   │ │             │
    │  Gateway    │ │ Extensions  │ │    TUI      │ │             │
    └──────┬──────┘ └──────┬──────┘ └─────────────┘ └─────────────┘
           │               │
           └───────┬───────┘
                   │
                   ▼
            ┌─────────────┐
            │  Module 3   │
            │   Agent     │
            └──────┬──────┘
                   │
       ┌───────────┼───────────┐
       │           │           │
       ▼           ▼           ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│  Module 4   │ │  Module 5   │ │             │
│  Channels   │ │   Memory    │ │             │
└──────┬──────┘ └──────┬──────┘ └─────────────┘
       │               │
       └───────┬───────┘
               │
               ▼
        ┌─────────────┐
        │  Module 7   │
        │ Integration │
        └─────────────┘
```

## 执行顺序

### Phase 1: Foundation (串行)
```
Module 1: Foundation (必须先完成)
```

### Phase 2: Core (可部分并行)
```
Module 2: Gateway (依赖 Foundation)
Module 6: Extensions (依赖 Foundation + Gateway)
Module 8: TUI (仅依赖 Foundation，可完全并行)
```

### Phase 3: Agent (串行)
```
Module 3: Agent (依赖 Foundation + Gateway)
```

### Phase 4: Data (可并行)
```
Module 4: Channels (依赖 Agent)
Module 5: Memory (依赖 Agent)
```

### Phase 5: Integration (最后)
```
Module 7: Integration (依赖所有模块)
```

## 并行执行建议

### 最大并行度

```
Wave 1: Module 1 (Foundation) - 串行
Wave 2: Module 2 (Gateway) + Module 8 (TUI) - 并行
Wave 3: Module 3 (Agent) + Module 6 (Extensions) - 并行
Wave 4: Module 4 (Channels) + Module 5 (Memory) - 并行
Wave 5: Module 7 (Integration) - 串行
```

### 理论最短时间

- Wave 1: 3天
- Wave 2: 4天 (Gateway较慢)
- Wave 3: 4天 (Agent较慢)
- Wave 4: 7天 (Channels较慢)
- Wave 5: 4天

**最短时间**: ~22天 (完美并行)

## Commit Strategy

- **Per Task**: 每个任务完成后立即commit
- **Message Format**: `feat(module): task N - description`
- **Example**: `feat(foundation): task 1.1 - project scaffolding`

### Commit Guidelines

1. **完成一个任务 → 立即commit**
2. **运行测试 → 确保通过 → commit**
3. **commit message格式**:
   ```
   feat(foundation): task 1.2 - add infra env and errors
   feat(gateway): task 2.1 - implement websocket server
   feat(agents): task 3.5 - add agent router
   ```

### 每个任务的Commit流程

```bash
# 1. 完成任务实现
# 2. 运行测试
pytest tests/infra/test_env.py -v

# 3. 运行QA场景
python -c "from openclaw.infra.env import settings; print(settings.debug)"

# 4. 提交
git add src/openclaw/infra/
git commit -m "feat(foundation): task 1.2 - add infra env and errors"
```

## 开始执行

```bash
# 开始第一个模块
/start-work openclaw-python-foundation

# 或手动执行
# 1. 阅读 .sisyphus/plans/modules/01-foundation.md
# 2. 按任务顺序执行
# 3. 完成后标记任务为完成
# 4. 运行模块验收测试
```

## 模块验收清单

每完成一个模块，确认：

- [ ] 所有任务已完成
- [ ] 所有测试通过
- [ ] QA场景验证通过
- [ ] 代码覆盖率 ≥ 80%
- [ ] mypy --strict 通过
- [ ] ruff check 通过

## 技术栈总结

| 类别 | 选择 |
|------|------|
| 运行时 | Python ≥3.11 |
| 异步 | asyncio + uvloop |
| WebSocket | websockets |
| 配置 | Pydantic v2 + YAML |
| LLM | pi-mono-ai (OpenAI, Anthropic) |
| Agent | pi-mono-agent |
| TUI | pi-mono-tui |
| 测试 | pytest + pytest-asyncio |
| Lint | ruff + mypy |
| 包管理 | uv |

## 联系和更新

- Draft文件: `.sisyphus/drafts/openclaw-python-rewrite.md` (已删除)
- 主计划: `.sisyphus/plans/openclaw-python-rewrite.md` (已拆分为模块)
- 模块计划: `.sisyphus/plans/modules/*.md`

---

**准备好开始了吗？** 从 [Module 1: Foundation](./01-foundation.md) 开始！
