# TypeScript → Python 文件映射参考

本文档将每个Python模块任务映射到OpenClaw TypeScript项目中的具体源文件，供实现时参考。

**原项目地址**: https://github.com/openclaw/openclaw

---

## Module 1: Foundation

### Task 1.1: Project Scaffolding
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `package.json` | 依赖定义 | `pyproject.toml` |
| `tsconfig.json` | TypeScript配置 | 无 (mypy替代) |

### Task 1.2: infra/ Environment & Errors
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/infra/env.ts` | 环境变量加载 | `src/openclaw/infra/env.py` |
| `src/infra/errors.ts` | 错误类型定义 | `src/openclaw/infra/errors.py` |
| `src/infra/ports.ts` | 端口管理 | `src/openclaw/infra/ports.py` |
| `src/globals.ts` | 全局常量 | `src/openclaw/infra/constants.py` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/infra
- https://raw.githubusercontent.com/openclaw/openclaw/main/src/globals.ts

### Task 1.3: config/ Pydantic Configuration
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/config/schema.ts` | Zod配置Schema | `src/openclaw/config/schema.py` |
| `src/config/loader.ts` | 配置加载器 | `src/openclaw/config/loader.py` |
| `src/config/validator.ts` | 配置验证 | `src/openclaw/config/validator.py` |
| `src/config/types.ts` | 配置类型 | 内嵌到schema.py |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/config

### Task 1.4: logging/ Structured Logging
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/logger.ts` | 主日志模块 | `src/openclaw/logging/__init__.py` |
| `src/logging.ts` | 日志配置 | `src/openclaw/logging/config.py` |
| `src/logging/` | 日志子模块 | `src/openclaw/logging/` |

**参考链接**:
- https://raw.githubusercontent.com/openclaw/openclaw/main/src/logger.ts
- https://github.com/openclaw/openclaw/tree/main/src/logging

### Task 1.5: types/ Core Type Definitions
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/globals.ts` | 全局类型和常量 | `src/openclaw/types/__init__.py` |

**参考链接**:
- https://raw.githubusercontent.com/openclaw/openclaw/main/src/globals.ts

### Task 1.7: CLI Skeleton
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/cli/index.ts` | CLI入口点 | `src/openclaw/cli/__init__.py` |
| `src/cli/` | CLI子命令 | `src/openclaw/cli/commands/` |
| `src/entry.ts` | 应用入口 | `src/openclaw/__main__.py` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/cli
- https://raw.githubusercontent.com/openclaw/openclaw/main/src/entry.ts

---

## Module 2: Gateway

### Task 2.1: WebSocket Server
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/gateway/server.ts` | WebSocket服务器 | `src/openclaw/gateway/server.py` |
| `src/gateway/connection.ts` | 连接管理 | `src/openclaw/gateway/connection.py` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/gateway

### Task 2.2: RPC Protocol Definitions
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/gateway/rpc.ts` | RPC协议定义 | `src/openclaw/gateway/rpc.py` |
| `src/gateway/types.ts` | Gateway类型 | `src/openclaw/gateway/types.py` |

### Task 2.3: Session Management
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/gateway/session.ts` | 会话管理 | `src/openclaw/gateway/session.py` |

### Task 2.4: Event System
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/gateway/events.ts` | 事件系统 | `src/openclaw/gateway/events.py` |

---

## Module 3: Agent

### Task 3.1: pi-mono-ai Integration Wrapper
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/agents/llm.ts` | LLM封装 | `src/openclaw/llm/__init__.py` |
| `src/agents/model.ts` | 模型定义 | `src/openclaw/llm/models.py` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/agents

### Task 3.2: pi-mono-agent Integration
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/agents/agent.ts` | Agent运行时 | `src/openclaw/agents/__init__.py` |
| `src/agents/runtime.ts` | Agent运行时 | `src/openclaw/agents/runtime.py` |

### Task 3.3: Tool Registry + Built-in Tools
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/tools/registry.ts` | 工具注册表 | `src/openclaw/tools/__init__.py` |
| `src/tools/*.ts` | 各种工具实现 | `src/openclaw/tools/builtin/` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/tools

### Task 3.4: System Prompt Builder
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/agents/prompts.ts` | 系统提示构建 | `src/openclaw/agents/prompts.py` |
| `src/agents/system-prompt.ts` | 系统提示模板 | `src/openclaw/agents/system_prompt.py` |

### Task 3.5: Agent Router (Multi-Agent)
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/agents/router.ts` | Agent路由 | `src/openclaw/agents/router.py` |
| `src/routing/` | 路由逻辑 | `src/openclaw/agents/routing/` |

---

## Module 4: Channels

### Task 4.1: Channel Abstraction Layer
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/channels/base.ts` | 渠道基类 | `src/openclaw/channels/base.py` |
| `src/channels/types.ts` | 渠道类型 | `src/openclaw/channels/types.py` |
| `src/channels/registry.ts` | 渠道注册 | `src/openclaw/channels/registry.py` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/channels

### Task 4.2: Telegram Channel
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/telegram/index.ts` | Telegram主模块 | `src/openclaw/channels/telegram.py` |
| `src/telegram/types.ts` | Telegram类型 | 同上 |
| `src/telegram/handlers.ts` | 消息处理器 | 同上 |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/telegram

### Task 4.3: Discord Channel
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/discord/index.ts` | Discord主模块 | `src/openclaw/channels/discord.py` |
| `src/discord/types.ts` | Discord类型 | 同上 |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/discord

### Task 4.4: Slack Channel
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/slack/index.ts` | Slack主模块 | `src/openclaw/channels/slack.py` |
| `src/slack/types.ts` | Slack类型 | 同上 |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/slack

### Task 4.5: WhatsApp Channel
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/whatsapp/index.ts` | WhatsApp主模块 | `src/openclaw/channels/whatsapp.py` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/whatsapp

### Task 4.6: Signal Channel
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/signal/index.ts` | Signal主模块 | `src/openclaw/channels/signal.py` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/signal

### Task 4.7: Matrix Channel
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `extensions/matrix/` | Matrix扩展 | `src/openclaw/channels/matrix.py` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/extensions/matrix

---

## Module 5: Memory

### Task 5.1: Memory Index Interface
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/memory/index.ts` | 记忆索引 | `src/openclaw/memory/__init__.py` |
| `src/memory/types.ts` | 记忆类型 | `src/openclaw/memory/types.py` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/memory

### Task 5.2: Embedding Provider
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/memory/embeddings.ts` | 嵌入提供者 | `src/openclaw/memory/embeddings.py` |

### Task 5.3: Vector Store
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/memory/store.ts` | 向量存储 | `src/openclaw/memory/vectorstore.py` |
| `src/memory/sqlite-vec.ts` | SQLite向量 | 同上 |

### Task 5.4: Hybrid Search
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/memory/search.ts` | 搜索逻辑 | `src/openclaw/memory/search.py` |
| `src/memory/hybrid.ts` | 混合搜索 | 同上 |

---

## Module 6: Extensions

### Task 6.1: Browser Control
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/browser/index.ts` | 浏览器控制入口 | `src/openclaw/browser/__init__.py` |
| `src/browser/controller.ts` | 控制器 | `src/openclaw/browser/controller.py` |
| `src/browser/tools.ts` | 浏览器工具 | `src/openclaw/browser/tools.py` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/browser

### Task 6.2: Canvas Host
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/canvas-host/index.ts` | Canvas主机入口 | `src/openclaw/canvas/__init__.py` |
| `src/canvas-host/protocol.ts` | Canvas协议 | `src/openclaw/canvas/protocol.py` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/canvas-host

### Task 6.3: Node Host
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/node-host/index.ts` | Node主机入口 | `src/openclaw/node/__init__.py` |
| `src/node-host/protocol.ts` | Node协议 | `src/openclaw/node/protocol.py` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/node-host

### Task 6.4: Cron Jobs
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/cron/index.ts` | Cron入口 | `src/openclaw/cron/__init__.py` |
| `src/cron/scheduler.ts` | 调度器 | `src/openclaw/cron/scheduler.py` |
| `src/cron/jobs.ts` | 任务定义 | `src/openclaw/cron/jobs.py` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/cron

### Task 6.5: Plugin System
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/plugins/index.ts` | 插件系统入口 | `src/openclaw/plugins/__init__.py` |
| `src/plugins/loader.ts` | 插件加载器 | `src/openclaw/plugins/loader.py` |
| `src/plugins/manager.ts` | 插件管理器 | `src/openclaw/plugins/manager.py` |
| `src/plugin-sdk/` | 插件SDK | `src/openclaw/plugins/sdk/` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/plugins
- https://github.com/openclaw/openclaw/tree/main/src/plugin-sdk

---

## Module 7: Integration

### Task 7.1: Daemon Mode
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/daemon/index.ts` | 守护进程入口 | `src/openclaw/daemon/__init__.py` |
| `src/daemon/process.ts` | 进程管理 | `src/openclaw/daemon/process.py` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/daemon

### Task 7.2: CLI Commands Complete
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/cli/commands/` | CLI命令 | `src/openclaw/cli/commands/` |
| `src/commands/` | 命令实现 | `src/openclaw/commands/` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/cli
- https://github.com/openclaw/openclaw/tree/main/src/commands

### Task 7.3: Error Handling + Recovery
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/infra/errors.ts` | 错误处理 | `src/openclaw/infra/errors.py` |
| `src/infra/retry.ts` | 重试逻辑 | `src/openclaw/infra/retry.py` |

### Task 7.4: Configuration Hot-Reload
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/config/watcher.ts` | 配置监视 | `src/openclaw/config/watcher.py` |
| `src/config/reload.ts` | 热重载 | `src/openclaw/config/reload.py` |

### Task 7.5: Security Module (Pairing)
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/pairing/index.ts` | 配对入口 | `src/openclaw/security/__init__.py` |
| `src/pairing/protocol.ts` | 配对协议 | `src/openclaw/security/pairing.py` |
| `src/security/` | 安全模块 | `src/openclaw/security/` |

**参考链接**:
- https://github.com/openclaw/openclaw/tree/main/src/pairing
- https://github.com/openclaw/openclaw/tree/main/src/security

---

## Module 8: TUI

### Task 8.1-8.4: TUI Implementation
| TypeScript 文件 | 说明 | Python 对应 |
|----------------|------|-------------|
| `src/tui/` (如存在) | TUI实现 | `src/openclaw/tui/` |

**注意**: OpenClaw TypeScript版本主要使用Web UI（Lit组件），TUI部分较少。Python版本使用pi-mono-tui，需参考pi-mono-tui文档。

**pi-mono-tui参考**:
- PyPI: https://pypi.org/project/pi-mono-tui/

---

## 快速访问链接

### 按模块
- **src/infra**: https://github.com/openclaw/openclaw/tree/main/src/infra
- **src/config**: https://github.com/openclaw/openclaw/tree/main/src/config
- **src/gateway**: https://github.com/openclaw/openclaw/tree/main/src/gateway
- **src/agents**: https://github.com/openclaw/openclaw/tree/main/src/agents
- **src/channels**: https://github.com/openclaw/openclaw/tree/main/src/channels
- **src/tools**: https://github.com/openclaw/openclaw/tree/main/src/tools
- **src/memory**: https://github.com/openclaw/openclaw/tree/main/src/memory
- **src/browser**: https://github.com/openclaw/openclaw/tree/main/src/browser
- **src/canvas-host**: https://github.com/openclaw/openclaw/tree/main/src/canvas-host
- **src/node-host**: https://github.com/openclaw/openclaw/tree/main/src/node-host
- **src/cron**: https://github.com/openclaw/openclaw/tree/main/src/cron
- **src/plugins**: https://github.com/openclaw/openclaw/tree/main/src/plugins
- **src/daemon**: https://github.com/openclaw/openclaw/tree/main/src/daemon
- **src/security**: https://github.com/openclaw/openclaw/tree/main/src/security
- **src/pairing**: https://github.com/openclaw/openclaw/tree/main/src/pairing
- **src/cli**: https://github.com/openclaw/openclaw/tree/main/src/cli

### 关键入口文件
- **src/index.ts**: https://raw.githubusercontent.com/openclaw/openclaw/main/src/index.ts
- **src/entry.ts**: https://raw.githubusercontent.com/openclaw/openclaw/main/src/entry.ts
- **src/globals.ts**: https://raw.githubusercontent.com/openclaw/openclaw/main/src/globals.ts
- **package.json**: https://raw.githubusercontent.com/openclaw/openclaw/main/package.json
