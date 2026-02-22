# Module 3: Agent (AI代理集成)

## Module Overview

**Purpose**: 集成pi-mono-*包实现Agent运行时、工具调用和路由

**Dependencies**: Module 1 (Foundation), Module 2 (Gateway)

**Blocks**: Channels, Memory, Integration

**Estimated Effort**: 3-4天

**TypeScript Source**: https://github.com/openclaw/openclaw/tree/main/src/agents

---

## Tasks

### Task 3.1: pi-mono-ai Integration Wrapper

**What to do**:
- Create `src/openclaw/llm/__init__.py`
- Wrap `pi-mono-ai` for OpenClaw use
- Model registry configuration (Anthropic, OpenAI, local)
- Cost tracking integration
- Streaming response handler

**TypeScript References** (原项目文件):
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/agents/anthropic-payload-log.ts` | Anthropic日志 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/agents/anthropic-payload-log.ts) |
| `src/agents/auth-health.ts` | 健康检查 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/agents/auth-health.ts) |
| `src/agents/auth-profiles.ts` | 认证配置 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/agents/auth-profiles.ts) |
| `src/providers/` | LLM提供者 | [目录](https://github.com/openclaw/openclaw/tree/main/src/providers) |

**实现要点**:
```python
# src/openclaw/llm/__init__.py
from pi_mono_ai import Model, LLMClient
from typing import Optional
import os

class LLMWrapper:
    def __init__(self):
        self.client = LLMClient()
        self._setup_models()
    
    def _setup_models(self):
        """Configure model registry"""
        # Models are configured via pi-mono-ai
        pass
    
    async def complete(
        self,
        model: str,
        prompt: str,
        stream: bool = False
    ):
        """Complete a prompt using specified model"""
        if stream:
            async for chunk in self.client.stream(model, prompt):
                yield chunk
        else:
            return await self.client.complete(model, prompt)

def get_model(model_id: str) -> Model:
    """Get model by ID"""
    # Use pi-mono-ai's model registry
    pass
```

---

### Task 3.2: pi-mono-agent Integration

**What to do**:
- Create `src/openclaw/agents/__init__.py`
- Wrap `pi-mono-agent` for OpenClaw
- Configure agent with OpenClaw tools
- Agent lifecycle (create, run, stop)
- Agent state persistence hook

**TypeScript References** (原项目文件):
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/agents/session.ts` | Agent会话 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/agents/session.ts) |
| `src/agents/bash-tools.exec-runtime.ts` | Bash工具运行时 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/agents/bash-tools.exec-runtime.ts) |
| `src/runtime.ts` | 运行时核心 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/runtime.ts) |

**实现要点**:
```python
# src/openclaw/agents/__init__.py
from pi_mono_agent import Agent as PiAgent
from typing import Optional, List
from openclaw.tools import Tool

class Agent:
    def __init__(
        self,
        model: str = "claude-3-sonnet",
        tools: Optional[List[Tool]] = None,
        system_prompt: Optional[str] = None
    ):
        self.agent = PiAgent(
            model=model,
            tools=tools or [],
            system_prompt=system_prompt
        )
    
    async def run(self, prompt: str) -> str:
        """Run agent with prompt"""
        return await self.agent.run(prompt)
    
    async def stop(self):
        """Stop agent execution"""
        await self.agent.stop()
```

---

### Task 3.3: Tool Registry + Built-in Tools

**What to do**:
- Create `src/openclaw/tools/__init__.py`
- Tool registry (register, list, get)
- Integrate `pi-mono-coding` tools as base
- Add OpenClaw-specific tools:
  - `channel_send`: Send message to channel
  - `memory_store`: Store to memory
  - `memory_search`: Search memory
- Tool validation and error handling

**TypeScript References** (原项目文件):
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/agents/apply-patch.ts` | 补丁工具 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/agents/apply-patch.ts) |
| `src/plugin-sdk/` | 插件SDK（工具定义） | [目录](https://github.com/openclaw/openclaw/tree/main/src/plugin-sdk) |
| `src/commands/` | 命令/工具实现 | [目录](https://github.com/openclaw/openclaw/tree/main/src/commands) |

**实现要点**:
```python
# src/openclaw/tools/__init__.py
from dataclasses import dataclass
from typing import Callable, Any, Optional
import jsonschema

@dataclass
class Tool:
    name: str
    description: str
    parameters: dict  # JSON Schema
    handler: Callable
    
    async def execute(self, **kwargs) -> Any:
        """Validate and execute tool"""
        jsonschema.validate(kwargs, self.parameters)
        return await self.handler(**kwargs)

class ToolRegistry:
    def __init__(self):
        self.tools: dict[str, Tool] = {}
        self._load_builtin_tools()
    
    def _load_builtin_tools(self):
        """Load pi-mono-coding tools"""
        # Import from pi-mono-coding
        pass
    
    def register(self, tool: Tool):
        self.tools[tool.name] = tool
    
    def get(self, name: str) -> Optional[Tool]:
        return self.tools.get(name)
    
    def list(self) -> list[Tool]:
        return list(self.tools.values())

# Global registry
registry = ToolRegistry()
```

---

### Task 3.4: System Prompt Builder

**What to do**:
- Create `src/openclaw/agents/prompts.py`
- Modular prompt builder
- Context injection (channel, user, memory)
- Prompt templates for different scenarios
- Prompt length management

**TypeScript References** (原项目文件):
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/gateway/assistant-identity.ts` | 助手身份 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/gateway/assistant-identity.ts) |

**实现要点**:
```python
# src/openclaw/agents/prompts.py
from typing import Optional
from string import Template

class PromptBuilder:
    BASE_PROMPT = """You are OpenClaw, a personal AI assistant.
Current channel: ${channel}
User: ${user}
"""
    
    def __init__(self, max_length: int = 100000):
        self.max_length = max_length
        self.sections: list[str] = []
    
    def add_section(self, section: str):
        """Add a section to the prompt"""
        self.sections.append(section)
    
    def build(
        self,
        channel: str = "unknown",
        user: str = "user",
        memory_context: Optional[str] = None
    ) -> str:
        """Build the complete system prompt"""
        prompt = Template(self.BASE_PROMPT).substitute(
            channel=channel,
            user=user
        )
        
        for section in self.sections:
            if len(prompt) + len(section) < self.max_length:
                prompt += f"\n\n{section}"
        
        if memory_context:
            prompt += f"\n\nRelevant memories:\n{memory_context}"
        
        return prompt
```

---

### Task 3.5: Agent Router (Multi-Agent)

**What to do**:
- Create `src/openclaw/agents/router.py`
- Agent routing by channel/account/peer
- Agent isolation (separate contexts)
- Agent handoff (transfer conversation)
- Agent pool management

**TypeScript References** (原项目文件):
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/agents/agent-paths.ts` | Agent路径 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/agents/agent-paths.ts) |
| `src/agents/agent-scope.ts` | Agent范围 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/agents/agent-scope.ts) |
| `src/routing/` | 路由逻辑 | [目录](https://github.com/openclaw/openclaw/tree/main/src/routing) |

**实现要点**:
```python
# src/openclaw/agents/router.py
from typing import Optional
from . import Agent

class AgentRouter:
    def __init__(self, max_agents: int = 100):
        self.agents: dict[str, Agent] = {}
        self.max_agents = max_agents
    
    def _make_key(self, channel: str, peer: str) -> str:
        return f"{channel}:{peer}"
    
    def get_agent(
        self,
        channel: str,
        peer: str,
        account: Optional[str] = None
    ) -> Agent:
        """Get or create agent for channel+peer combination"""
        key = self._make_key(channel, peer)
        
        if key not in self.agents:
            if len(self.agents) >= self.max_agents:
                self._evict_oldest()
            
            self.agents[key] = Agent(
                model="claude-3-sonnet"
            )
        
        return self.agents[key]
    
    def _evict_oldest(self):
        """Remove oldest agent when pool is full"""
        if self.agents:
            oldest_key = next(iter(self.agents))
            del self.agents[oldest_key]
    
    def handoff(self, from_key: str, to_key: str):
        """Transfer conversation between agents"""
        if from_key in self.agents:
            # Could implement state transfer here
            pass
```

**Commit**: YES
- Message: `feat(agents): module 3 complete - agent integration and routing`
- Pre-commit: `pytest tests/agents tests/llm tests/tools -v`

---

## Module Acceptance Criteria

- [ ] All 5 tasks complete
- [ ] pi-mono-ai integration works with multiple providers
- [ ] pi-mono-agent integration works with tool calling
- [ ] Tool registry functional with built-in tools
- [ ] Agent router correctly isolates agents

## Module Dependencies

```
Foundation (Module 1) + Gateway (Module 2)
    ↓
Agent (this module)
    ↓
Channels, Memory, Integration
```

## Next Module

After Agent is complete, you can proceed in parallel to:
- **Module 4: Channels** (`.sisyphus/plans/modules/04-channels.md`)
- **Module 5: Memory** (`.sisyphus/plans/modules/05-memory.md`)
