# Module 2: Gateway (核心通信)

## Module Overview

**Purpose**: 实现WebSocket Gateway服务器和RPC协议，作为OpenClaw的核心通信层

**Dependencies**: Module 1 (Foundation)

**Blocks**: Agent, Channels, Memory, Extensions, Integration

**Estimated Effort**: 3-4天

**TypeScript Source**: https://github.com/openclaw/openclaw/tree/main/src/gateway

---

## Tasks

### Task 2.1: WebSocket Server

**What to do**:
- Create `src/openclaw/gateway/__init__.py`
- WebSocket server using `websockets` library
- Support multiple client connections
- Message queue and broadcast
- Heartbeat/ping-pong mechanism
- Graceful shutdown

**TypeScript References** (原项目文件):
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/gateway/boot.ts` | Gateway启动逻辑 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/gateway/boot.ts) |
| `src/gateway/auth.ts` | Gateway认证 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/gateway/auth.ts) |
| `src/gateway/auth-rate-limit.ts` | 速率限制 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/gateway/auth-rate-limit.ts) |
| `src/gateway/client.ts` | Gateway客户端 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/gateway/client.ts) |
| `src/gateway/events.ts` | 事件处理 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/gateway/events.ts) |

**实现要点**:
```python
# src/openclaw/gateway/server.py
import asyncio
import websockets
from websockets.server import serve

class GatewayServer:
    def __init__(self, host: str = "0.0.0.0", port: int = 8765):
        self.host = host
        self.port = port
        self.clients: set[websockets.WebSocketServerProtocol] = set()
    
    async def handler(self, websocket: websockets.WebSocketServerProtocol):
        self.clients.add(websocket)
        try:
            async for message in websocket:
                await self.broadcast(message, exclude=websocket)
        finally:
            self.clients.discard(websocket)
    
    async def broadcast(self, message: str, exclude=None):
        for client in self.clients:
            if client != exclude:
                await client.send(message)
    
    async def start(self):
        async with serve(self.handler, self.host, self.port):
            await asyncio.Future()  # run forever
```

**Acceptance Criteria**:
- [ ] `tests/gateway/test_server.py` passes
- [ ] Server starts and accepts connections
- [ ] Multiple clients can connect
- [ ] Heartbeat works

**QA Scenarios**:
```
Scenario: WebSocket server accepts connections
  Tool: Bash
  Steps:
    1. python -m openclaw gateway start --port 8765 &
    2. sleep 2
    3. python -c "import asyncio, websockets; async def test(): async with websockets.connect('ws://localhost:8765') as ws: await ws.send('test'); print(await ws.recv()); asyncio.run(test())"
    4. pkill -f "openclaw gateway"
  Expected: Connection established, echo received
  Evidence: .sisyphus/evidence/mod02-task-01.log

Scenario: Multiple clients can connect
  Tool: Bash
  Steps:
    1. Start gateway
    2. Connect 3 clients simultaneously
    3. Broadcast from client 1
    4. Verify clients 2,3 receive
  Expected: All clients receive broadcast
  Evidence: .sisyphus/evidence/mod02-task-01-multi.log
```

**Commit**: NO (groups with module)

---

### Task 2.2: RPC Protocol Definitions

**What to do**:
- Create `src/openclaw/gateway/rpc.py`
- Define RPC message types: `RPCRequest`, `RPCResponse`, `RPCNotification`
- JSON serialization/deserialization
- Message validation with Pydantic
- Protocol version negotiation
- Document TypeScript compatibility

**TypeScript References** (原项目文件):
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/gateway/call.ts` | RPC调用处理 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/gateway/call.ts) |
| `src/gateway/registry.ts` | RPC注册表 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/gateway/registry.ts) |

**实现要点**:
```python
# src/openclaw/gateway/rpc.py
from pydantic import BaseModel
from typing import Optional, Any
from enum import Enum

class RPCMessageType(str, Enum):
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"

class RPCRequest(BaseModel):
    jsonrpc: str = "2.0"
    method: str
    params: dict[str, Any] = {}
    id: Optional[str] = None

class RPCResponse(BaseModel):
    jsonrpc: str = "2.0"
    result: Optional[Any] = None
    error: Optional[dict] = None
    id: str

class RPCNotification(BaseModel):
    jsonrpc: str = "2.0"
    method: str
    params: dict[str, Any] = {}
```

---

### Task 2.3: Session Management

**What to do**:
- Create `src/openclaw/gateway/session.py`
- Session creation and tracking
- Store session metadata (client info, channel, agent)
- Session timeout and cleanup
- Session persistence hook (optional)

**TypeScript References** (原项目文件):
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/agents/session.ts` | Agent会话管理 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/agents/session.ts) |
| `src/acp/session.ts` | ACP会话 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/acp/session.ts) |

**实现要点**:
```python
# src/openclaw/gateway/session.py
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
import uuid

@dataclass
class Session:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    client_id: Optional[str] = None
    channel: Optional[str] = None
    agent_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    last_active: datetime = field(default_factory=datetime.now)
    metadata: dict = field(default_factory=dict)

class SessionManager:
    def __init__(self, timeout_seconds: int = 3600):
        self.sessions: dict[str, Session] = {}
        self.timeout = timeout_seconds
    
    def create(self, **kwargs) -> Session:
        session = Session(**kwargs)
        self.sessions[session.id] = session
        return session
    
    def get(self, session_id: str) -> Optional[Session]:
        return self.sessions.get(session_id)
    
    def remove(self, session_id: str) -> bool:
        return self.sessions.pop(session_id, None) is not None
    
    async def cleanup_expired(self):
        now = datetime.now()
        expired = [
            sid for sid, s in self.sessions.items()
            if (now - s.last_active).seconds > self.timeout
        ]
        for sid in expired:
            self.remove(sid)
```

---

### Task 2.4: Event System

**What to do**:
- Create `src/openclaw/gateway/events.py`
- Define event types: message, tool_call, status, error
- Event emitter and listener pattern
- Event filtering and routing
- Event persistence hook

**TypeScript References** (原项目文件):
| 文件 | 用途 | 链接 |
|------|------|------|
| `src/gateway/events.ts` | 事件系统 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/gateway/events.ts) |
| `src/gateway/agent-event-assistant-text.ts` | Agent事件 | [查看](https://raw.githubusercontent.com/openclaw/openclaw/main/src/gateway/agent-event-assistant-text.ts) |

**实现要点**:
```python
# src/openclaw/gateway/events.py
from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable, Any
from enum import Enum
import asyncio

class EventType(str, Enum):
    MESSAGE = "message"
    TOOL_CALL = "tool_call"
    STATUS = "status"
    ERROR = "error"

@dataclass
class Event:
    type: EventType
    data: dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)
    source: str = ""

class EventEmitter:
    def __init__(self):
        self.listeners: dict[EventType, list[Callable]] = {}
    
    def on(self, event_type: EventType, handler: Callable):
        if event_type not in self.listeners:
            self.listeners[event_type] = []
        self.listeners[event_type].append(handler)
    
    def off(self, event_type: EventType, handler: Callable):
        if event_type in self.listeners:
            self.listeners[event_type].remove(handler)
    
    async def emit(self, event: Event):
        handlers = self.listeners.get(event.type, [])
        for handler in handlers:
            if asyncio.iscoroutinefunction(handler):
                await handler(event)
            else:
                handler(event)
```

**Commit**: YES
- Message: `feat(gateway): module 2 complete - WebSocket server and RPC protocol`
- Pre-commit: `pytest tests/gateway -v`

---

## Module Acceptance Criteria

- [ ] All 4 tasks complete
- [ ] Gateway server starts and accepts WebSocket connections
- [ ] RPC protocol compatible with TypeScript version (core messages)
- [ ] Sessions managed correctly
- [ ] Event system works

## Module Dependencies

```
Foundation (Module 1)
    ↓
Gateway (this module)
    ↓
Agent, Channels, Memory, Extensions, Integration
```

## Next Module

After Gateway is complete, proceed to **Module 3: Agent** (`.sisyphus/plans/modules/03-agent.md`)
