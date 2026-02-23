# Notepad: Learnings, Decisions, Issues

## 2026-02-22 - Plan Review

### Decisions
- Using uv as package manager (confirmed with user)
- Using hatchling as build-backend (works with uv)

### Issues Found
- Plan contained inconsistent Poetry references (fixed)
- All Poetry → uv conversions complete

## 2026-02-23 - Task 8: Gateway WebSocket Server

### Implementation Notes
- Created `src/openclaw/gateway/` module with GatewayServer class
- Used `websockets` library (v12+) for async WebSocket server
- `websockets.serve()` returns a Server object that can be closed gracefully

### Key Patterns
- Dataclass for `ClientConnection` to track connection metadata
- `asyncio.Queue` for message buffering
- Separate heartbeat task with configurable timeout
- Event callback system for external integration

### TDD Approach
- Wrote 21 comprehensive tests first, all failed initially
- Implemented GatewayServer to pass all tests
- Tests cover: init, lifecycle, connections, messaging, heartbeat, shutdown, events

### WebSockets Library Insights
- `websockets.asyncio.server.ServerConnection` for type hints
- Use `async for message in websocket` for message handling
- `websocket.close()` for graceful disconnection
- Handle `websockets.ConnectionClosed` exception

### Files Created
- `src/openclaw/gateway/__init__.py`
- `src/openclaw/gateway/server.py`
- `tests/gateway/__init__.py`
- `tests/gateway/test_server.py`

## 2026-02-23 - Task 8 Quality Review & Fixes

### Critical Security Fix
- **Issue**: Used `eval()` to parse incoming WebSocket messages (line 166)
- **Risk**: Code injection attack - malicious clients could execute arbitrary Python code
- **Fix**: Replaced with `json.loads()` for safe JSON parsing
- **Impact**: Security vulnerability eliminated

### Type Safety Improvements
- Fixed `datetime.utcnow()` deprecation (Python 3.12+) → `datetime.now(UTC)`
- Fixed `_server` type annotation: `websockets.asyncio.server.Server` → `Any`
- Fixed `_handle_message` signature: `message: str` → `message: str | bytes`
- Fixed `on_event` callback type: `Callable[[dict], None]` → `Callable[[dict], Coroutine]`

### Code Quality Fixes
- Removed unused `client` variable in test (ruff F841)
- Added proper bytes-to-str decoding in `_handle_message`
- Added JSON parsing error handling with logging

### Verification Results (Post-Fix)
```
✅ 21/21 tests pass
✅ ruff check: All checks passed
✅ mypy --strict: Success, no issues found
```

### Lessons Learned
1. **Never use `eval()` on untrusted input** - always use safe parsers like `json.loads()`
2. **Check for deprecated APIs** - `datetime.utcnow()` is deprecated in Python 3.12+
3. **Type annotations matter** - mypy catches real bugs before runtime
4. **Linting catches sloppy code** - unused variables indicate incomplete implementations
