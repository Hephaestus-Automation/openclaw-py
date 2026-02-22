# Module 1: Foundation (基础设施)

## Module Overview

**Purpose**: 为OpenClaw Python版本提供基础框架和通用工具

**Dependencies**: None (第一个模块)

**Blocks**: Gateway, Agent, Channels, Memory, Extensions, Integration, TUI

**Estimated Effort**: 2-3天

**TypeScript Source**: https://github.com/openclaw/openclaw/tree/main/src

---

## Tasks

### Task 1.1: Project Scaffolding

**What to do**:
- Create `pyproject.toml` with uv
- Add core dependencies: `pi-mono-ai`, `pi-mono-agent`, `pi-mono-tui`, `pi-mono-coding`
- Add dev dependencies: `pytest`, `pytest-asyncio`, `ruff`, `mypy`
- Create `src/openclaw/__init__.py`
- Setup `.gitignore`, `.python-version`

**TypeScript References** (原项目文件):
| 文件 | 用途 | 链接 |
|------|------|------|
| `package.json` | 依赖结构参考 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/package.json) |
| `tsconfig.json` | 编译配置 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/tsconfig.json) |

**Python Dependencies**:
```toml
# pyproject.toml
[project]
name = "openclaw"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "pi-mono-ai>=0.1.0",
    "pi-mono-agent>=0.1.0",
    "pi-mono-tui>=0.1.0",
    "pi-mono-coding>=0.1.0",
    "pydantic>=2.0",
    "pydantic-settings>=2.0",
    "pyyaml>=6.0",
    "websockets>=12.0",
    "typer>=0.9",
    "rich>=13.0",
    "structlog>=24.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-asyncio>=0.24",
    "ruff>=0.8",
    "mypy>=1.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.ruff]
line-length = 100

[tool.mypy]
strict = true

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
```

**uv Commands**:
```bash
# 初始化项目
uv init

# 添加依赖
uv add pi-mono-ai pi-mono-agent pi-mono-tui pi-mono-coding
uv add pydantic pydantic-settings pyyaml websockets typer rich structlog

# 添加开发依赖
uv add --dev pytest pytest-asyncio ruff mypy

# 运行测试
uv run pytest

# 运行类型检查
uv run mypy src/
```

**Acceptance Criteria**:
- [ ] `uv sync` succeeds
- [ ] `uv run python -c "import openclaw"` works
- [ ] `uv run pytest --collect-only` finds test structure

**QA Scenarios**:
```
Scenario: Install and import works
  Tool: Bash
  Steps:
    1. uv sync
    2. uv run python -c "import openclaw; print(openclaw.__version__)"
  Expected: Version printed
  Evidence: .sisyphus/evidence/mod01-task-01.log
```

**Commit**: YES
- Message: `feat(foundation): task 1.1 - project scaffolding`
- Files: pyproject.toml, src/openclaw/__init__.py, .gitignore

---

### Task 1.2: infra/ Environment & Errors

**What to do**:
- Create `src/openclaw/infra/__init__.py`
- `env.py`: Environment variable loading with `pydantic-settings`
- `errors.py`: Custom exception hierarchy (OpenClawError, ConfigError, GatewayError, etc.)
- `ports.py`: Port management utilities
- `constants.py`: Global constants

**TypeScript References** (原项目文件):
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/infra/env.ts` | 环境变量加载逻辑 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/infra/env.ts) |
| `src/infra/errors.ts` | 错误类型层次结构 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/infra/errors.ts) |
| `src/infra/ports.ts` | 端口管理工具 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/infra/ports.ts) |
| `src/globals.ts` | 全局常量定义 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/globals.ts) |

**实现要点**:
```python
# src/openclaw/infra/env.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    debug: bool = False
    log_level: str = "INFO"
    gateway_port: int = 8765
    
    class Config:
        env_prefix = "OPENCLAW_"

# src/openclaw/infra/errors.py
class OpenClawError(Exception):
    """Base error for OpenClaw"""
    pass

class ConfigError(OpenClawError):
    """Configuration related errors"""
    pass

class GatewayError(OpenClawError):
    """Gateway related errors"""
    pass
```

**Acceptance Criteria**:
- [ ] `tests/infra/test_env.py` passes
- [ ] `tests/infra/test_errors.py` passes
- [ ] Environment variables loaded correctly

**QA Scenarios**:
```
Scenario: Environment loading
  Tool: Bash
  Steps:
    1. export OPENCLAW_DEBUG=true
    2. python -c "from openclaw.infra.env import settings; print(settings.debug)"
  Expected: "true" printed
  Evidence: .sisyphus/evidence/mod01-task-02.log
```

**Commit**: NO (groups with module)

---

### Task 1.3: config/ Pydantic Configuration

**What to do**:
- Create `src/openclaw/config/__init__.py`
- `schema.py`: Pydantic models for config sections
  - GatewayConfig (port, host, ssl)
  - AgentConfig (model, provider, tools)
  - ChannelConfig (enabled channels, credentials)
  - MemoryConfig (provider, embeddings)
- `loader.py`: YAML config loading with env override
- `validator.py`: Cross-field validation

**TypeScript References** (原项目文件):
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/config/config.ts` | 核心配置加载 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/config/config.ts) |
| `src/config/defaults.ts` | 默认配置值 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/config/defaults.ts) |
| `src/config/agent-dirs.ts` | Agent目录映射 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/config/agent-dirs.ts) |
| `src/config/channel-capabilities.ts` | 渠道能力矩阵 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/config/channel-capabilities.ts) |
| `src/config/commands.ts` | 命令配置 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/config/commands.ts) |
| `src/config/config-paths.ts` | 配置路径 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/config/config-paths.ts) |

**参考链接**: https://github.com/openclaw/openclaw/tree/main/src/config

**实现要点**:
```python
# src/openclaw/config/schema.py
from pydantic import BaseModel

class GatewayConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8765
    ssl: bool = False

class AgentConfig(BaseModel):
    model: str = "claude-3-sonnet"
    provider: str = "anthropic"
    tools: list[str] = []

class Config(BaseModel):
    gateway: GatewayConfig = GatewayConfig()
    agent: AgentConfig = AgentConfig()
```

**Acceptance Criteria**:
- [ ] `tests/config/test_schema.py` passes
- [ ] `tests/config/test_loader.py` passes
- [ ] Config loads from YAML + env override works

**QA Scenarios**:
```
Scenario: Config loading from YAML
  Tool: Bash
  Steps:
    1. Create test config.yaml
    2. python -c "from openclaw.config import load_config; c = load_config('test.yaml'); print(c.gateway.port)"
  Expected: Port value printed
  Evidence: .sisyphus/evidence/mod01-task-03.log
```

**Commit**: NO (groups with module)

---

### Task 1.4: logging/ Structured Logging

**What to do**:
- Create `src/openclaw/logging/__init__.py`
- Structured logging with JSON output option
- Context fields: session_id, channel, agent
- Log level configuration
- File rotation support

**TypeScript References** (原项目文件):
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/logger.ts` | 主日志模块 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/logger.ts) |
| `src/logging.ts` | 日志配置 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/logging.ts) |

**参考链接**: https://github.com/openclaw/openclaw/tree/main/src/logging

**实现要点**:
```python
# src/openclaw/logging/__init__.py
import structlog

def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    return structlog.get_logger(name)

# 配置示例
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.JSONRenderer()
    ]
)
```

---

### Task 1.5: types/ Core Type Definitions

**What to do**:
- Create `src/openclaw/types/__init__.py`
- Core types: `Message`, `Event`, `Tool`, `Channel`, `Session`
- `constants.py`: Version, defaults
- Protocol/TypedDict for RPC messages

**TypeScript References** (原项目文件):
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/globals.ts` | 全局类型和常量 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/globals.ts) |
| `src/extensionAPI.ts` | 扩展API类型 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/extensionAPI.ts) |

**实现要点**:
```python
# src/openclaw/types/__init__.py
from typing import TypedDict, Optional
from datetime import datetime
from enum import Enum

class MessageType(Enum):
    TEXT = "text"
    IMAGE = "image"
    FILE = "file"

class Message(TypedDict):
    id: str
    type: MessageType
    content: str
    channel: str
    user_id: str
    timestamp: datetime

class Event(TypedDict):
    type: str
    data: dict
    timestamp: datetime
```

---

### Task 1.6: Test Infrastructure

**What to do**:
- Create `tests/conftest.py`: Shared fixtures
- Create `tests/fixtures/`: Mock data, test configs
- Setup pytest-asyncio
- Test utilities: `mock_gateway`, `mock_channel`, `mock_agent`
- Configure pytest in pyproject.toml

**TypeScript References** (原项目文件):
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/*.test.ts` | 测试文件示例 | 多个测试文件可参考 |

**实现要点**:
```python
# tests/conftest.py
import pytest
from unittest.mock import AsyncMock, MagicMock

@pytest.fixture
def mock_gateway():
    """Mock gateway for testing"""
    gateway = MagicMock()
    gateway.send = AsyncMock()
    gateway.broadcast = AsyncMock()
    return gateway

@pytest.fixture
def mock_channel():
    """Mock channel for testing"""
    channel = MagicMock()
    channel.connect = AsyncMock()
    channel.send = AsyncMock()
    channel.receive = AsyncMock()
    return channel

@pytest.fixture
def mock_agent():
    """Mock agent for testing"""
    agent = MagicMock()
    agent.run = AsyncMock(return_value="Test response")
    return agent
```

---

### Task 1.7: CLI Skeleton

**What to do**:
- Create `src/openclaw/cli/__init__.py`
- Main CLI entry point with Typer
- Subcommands: `gateway`, `channel`, `agent`, `config`
- Flags: `--version`, `--help`, `--debug`
- `__main__.py` for `python -m openclaw`

**TypeScript References** (原项目文件):
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/entry.ts` | 应用入口 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/entry.ts) |
| `src/index.ts` | 主导出 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/index.ts) |
| `src/cli/argv.ts` | 参数解析 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/cli/argv.ts) |
| `src/cli/banner.ts` | CLI横幅 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/cli/banner.ts) |

**参考链接**: https://github.com/openclaw/openclaw/tree/main/src/cli

**实现要点**:
```python
# src/openclaw/cli/__init__.py
import typer

app = typer.Typer(name="openclaw", help="OpenClaw - Personal AI Assistant")

@app.command()
def gateway():
    """Start the gateway server"""
    pass

@app.command()
def channel():
    """Manage channels"""
    pass

@app.command()
def agent():
    """Manage agents"""
    pass

@app.command()
def config():
    """Manage configuration"""
    pass

# src/openclaw/__main__.py
from openclaw.cli import app

if __name__ == "__main__":
    app()
```

**Commit**: YES
- Message: `feat(foundation): module 1 complete - project scaffolding and infrastructure`
- Pre-commit: `pytest tests/infra tests/config tests/logging tests/types -v`

---

## Module Acceptance Criteria

- [ ] All 7 tasks complete
- [ ] `pytest tests/` passes with ≥80% coverage for infra/config/logging/types
- [ ] `python -m openclaw --version` outputs version
- [ ] Config can be loaded from YAML file
- [ ] Structured logging works

## Module Dependencies

```
Foundation (this module)
    ↓
Gateway, Agent, Channels, Memory, Extensions, TUI
```

## Next Module

After Foundation is complete, proceed to **Module 2: Gateway** (`.sisyphus/plans/modules/02-gateway.md`)
