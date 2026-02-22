# Module 7: Integration (集成完善)

## Module Overview

**Purpose**: 整合所有模块，实现守护进程、完整CLI、错误处理、热重载和安全功能

**Dependencies**: Module 1-6 (ALL previous modules)

**Blocks**: Module 8 (TUI)

**Estimated Effort**: 3-4天

---

## Tasks

### Task 7.1: Daemon Mode - PARALLEL

**TypeScript References**:
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/daemon/inspect.ts` | 守护进程检查 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/daemon/inspect.ts) |
| `src/daemon/service.ts` | 服务管理 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/daemon/service.ts) |
| `src/daemon/systemd.ts` | SystemD集成 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/daemon/systemd.ts) |
| `src/daemon/launchd.ts` | Launchd集成 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/daemon/launchd.ts) |
| `src/daemon/paths.ts` | 路径管理 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/daemon/paths.ts) |

**参考目录**: https://github.com/openclaw/openclaw/tree/main/src/daemon

---

### Task 7.2: CLI Commands Complete - PARALLEL

**TypeScript References**:
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/cli/argv.ts` | 参数解析 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/cli/argv.ts) |
| `src/cli/banner.ts` | CLI横幅 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/cli/banner.ts) |
| `src/cli/channels-cli.ts` | 渠道CLI | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/cli/channels-cli.ts) |
| `src/cli/cron-cli.ts` | Cron CLI | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/cli/cron-cli.ts) |
| `src/cli/config-cli.ts` | 配置CLI | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/cli/config-cli.ts) |
| `src/commands/` | 命令实现 | [目录](https://github.com/openclaw/openclaw/tree/main/src/commands) |

**参考目录**: https://github.com/openclaw/openclaw/tree/main/src/cli

---

### Task 7.3: Error Handling + Recovery - PARALLEL

**TypeScript References**:
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/infra/errors.ts` | 错误类型 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/infra/errors.ts) |
| `src/infra/backoff.ts` | 退避重试 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/infra/backoff.ts) |

---

### Task 7.4: Configuration Hot-Reload - PARALLEL

**TypeScript References**:
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/config/config.ts` | 配置加载 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/config/config.ts) |

---

### Task 7.5: Security Module (Pairing) - PARALLEL

**TypeScript References**:
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/security/audit.ts` | 安全审计 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/security/audit.ts) |
| `src/security/fix.ts` | 安全修复 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/security/fix.ts) |
| `src/security/skill-scanner.ts` | 关键字扫描 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/security/skill-scanner.ts) |
| `src/pairing/` | 设备配对 | [目录](https://github.com/openclaw/openclaw/tree/main/src/pairing) |

**参考目录**: 
- https://github.com/openclaw/openclaw/tree/main/src/security
- https://github.com/openclaw/openclaw/tree/main/src/pairing

**Commit**: YES
- Message: `feat(integration): module 7 complete - daemon, CLI, error handling, hot-reload, security`
- Pre-commit: `pytest tests/daemon tests/security tests/test_error_handling.py -v`

---

## Module Acceptance Criteria

- [ ] All 5 tasks complete
- [ ] Daemon mode works (start/stop/restart)
- [ ] All CLI commands functional
- [ ] Error handling and recovery works
- [ ] Config hot-reload works
- [ ] Security pairing works

## Module Dependencies

```
ALL Modules (1-6)
    ↓
Integration (this module)
    ↓
TUI
```

## Parallel Execution

```
Tasks 7.1-7.5 (all 5) can run IN PARALLEL
- Daemon Mode
- CLI Commands
- Error Handling
- Hot-Reload
- Security
```

## Next Module

After Integration is complete, proceed to **Module 8: TUI** (`.sisyphus/plans/modules/08-tui.md`)
