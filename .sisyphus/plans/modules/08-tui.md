# Module 8: TUI (终端界面)

## Module Overview

**Purpose**: 使用pi-mono-tui实现交互式终端用户界面

**Dependencies**: Module 1 (Foundation)

**Blocks**: None (final module)

**Estimated Effort**: 3-4天

**Parallelization**: 所有4个任务可并行执行

**注意**: OpenClaw TypeScript版本主要使用Web UI（Lit组件），TUI部分较少。Python版本使用pi-mono-tui。

---

## Tasks

### Task 8.1: pi-mono-tui Integration - PARALLEL

**参考资源**:
| 来源 | 用途 | 链接 |
|------|------|------|
| pi-mono-tui PyPI | Python TUI库 | [PyPI](https://pypi.org/project/pi-mono-tui/) |
| pi-mono-tui 文档 | 使用文档 | 参考包内文档 |

---

### Task 8.2: TUI Layout Design - PARALLEL

**布局设计**:
```
┌─────────────────────────────────┐
│ Header: Status | Channel        │
├─────────────────────────────────┤
│                                 │
│      Main Chat Area             │
│      (scrollable)               │
│                                 │
├─────────────────────────────────┤
│ Input: [____________________]   │
└─────────────────────────────────┘
```

---

### Task 8.3: TUI Chat Interface - PARALLEL

**功能要点**:
- 消息渲染（用户右对齐，Agent左对齐）
- Markdown支持
- 消息滚动
- 多行输入
- 输入历史

---

### Task 8.4: TUI Channel Switcher - PARALLEL

**功能要点**:
- 渠道列表
- 渠道状态指示
- 快捷键切换（Ctrl+N/P）
- 搜索过滤

**Commit**: YES
- Message: `feat(tui): module 8 complete - terminal UI with pi-mono-tui`
- Pre-commit: `pytest tests/tui -v`

---

## Module Acceptance Criteria

- [ ] All 4 tasks complete
- [ ] TUI can be launched with `openclaw tui`
- [ ] Layout renders correctly
- [ ] Chat messages can be sent and received
- [ ] Channel switching works

## Module Dependencies

```
Foundation (Module 1)
    ↓
TUI (this module)
```

**Note**: TUI only depends on Foundation, can be developed in parallel with other modules.

## Parallel Execution

```
Tasks 8.1-8.4 (all 4) can run IN PARALLEL
- pi-mono-tui Integration
- Layout Design
- Chat Interface
- Channel Switcher
```

## Final Step

After all 8 modules are complete, run the **Final Verification**:

```bash
# Full test suite
pytest tests/ -v --cov=src/openclaw --cov-report=html

# Integration test
python -m openclaw start &
sleep 5
python -m openclaw status --json
python -m openclaw stop
```

---

## Module Summary

All 8 modules complete:

1. ✅ Foundation - Project scaffolding, infra, config, logging, types
2. ✅ Gateway - WebSocket server, RPC protocol
3. ✅ Agent - pi-mono-* integration, tools, routing
4. ✅ Channels - 7 message channels
5. ✅ Memory - Vector store, hybrid search
6. ✅ Extensions - Browser, Canvas, Node, Cron, Plugins
7. ✅ Integration - Daemon, CLI, error handling, security
8. ✅ TUI - Terminal UI

**OpenClaw Python Rewrite Complete!** 🎉
