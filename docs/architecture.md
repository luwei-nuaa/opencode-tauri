# 系统架构设计文档

## 1. 系统总览

OpenCode Tauri 客户端采用**分层架构**设计，将系统分为三个主要层次：

1. **展示层 (Presentation Layer)** - Vue 3 前端 UI
2. **桥接层 (Bridge Layer)** - Tauri IPC + 原生 API
3. **服务层 (Service Layer)** - OpenCode Server + Rust 原生能力

这种分层设计的核心优势在于：各层之间通过明确的接口通信，任意层的变化不会影响其他层的稳定性。

## 2. 架构图

### 2.1 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                      Presentation Layer                      │
│  ┌─────────┐ ┌──────────┐ ┌──────────┐ ┌────────────────┐  │
│  │ Session │ │  Agent   │ │ Settings │ │   Workspace    │  │
│  │  View   │ │  Chat UI │ │   View   │ │     View       │  │
│  └────┬────┘ └────┬─────┘ └────┬─────┘ └───────┬────────┘  │
│       │           │            │                │           │
│  ┌────▼───────────▼────────────▼────────────────▼────────┐  │
│  │              Pinia State Management                    │  │
│  │  ┌────────┐ ┌────────┐ ┌─────────┐ ┌──────────────┐  │  │
│  │  │Session │ │ Agent  │ │Settings │ │  Workspace   │  │  │
│  │  │ Store  │ │ Store  │ │ Store   │ │    Store     │  │  │
│  │  └────────┘ └────────┘ └─────────┘ └──────────────┘  │  │
│  └───────────────────────┬───────────────────────────────┘  │
│                          │                                   │
│  ┌───────────────────────▼───────────────────────────────┐  │
│  │              API Client + Composables                  │  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐              │  │
│  │  │HTTP/REST │ │   SSE    │ │  Native  │              │  │
│  │  │  Client  │ │  Stream  │ │  Bridge  │              │  │
│  │  └──────────┘ └──────────┘ └──────────┘              │  │
│  └───────────────────────┬───────────────────────────────┘  │
└──────────────────────────┼──────────────────────────────────┘
                           │ Tauri IPC
┌──────────────────────────▼──────────────────────────────────┐
│                       Bridge Layer                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                  Tauri Commands                       │   │
│  │  start_server | stop_server | restart_server         │   │
│  │  open_project_directory | get_recent_projects        │   │
│  │  export_session | check_port_available               │   │
│  └──────────────────────┬───────────────────────────────┘   │
│                         │                                    │
│  ┌──────────────────────▼───────────────────────────────┐   │
│  │               Tauri Plugins                          │   │
│  │  fs | dialog | notification | global-shortcut        │   │
│  │  deep-link | shell | process | updater               │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                       Service Layer                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              Server Manager                          │   │
│  │  ┌────────────┐ ┌────────────┐ ┌─────────────────┐  │   │
│  │  │  Process   │ │  Watchdog  │ │   Port Manager  │  │   │
│  │  │  Lifecycle │ │  Recovery  │ │   Detection     │  │   │
│  │  └────────────┘ └────────────┘ └─────────────────┘  │   │
│  └──────────────────────┬───────────────────────────────┘   │
│                         │ Child Process                      │
│  ┌──────────────────────▼───────────────────────────────┐   │
│  │           OpenCode Server (Sidecar)                  │   │
│  │  Bun/Node.js + Hono + SQLite + LSP + MCP            │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 服务端集成分层

```
┌───────────────────────────────────────────┐
│           Tauri Application               │
│                                           │
│  ┌─────────────────────────────────────┐  │
│  │     ServerManager (Rust)            │  │
│  │                                     │  │
│  │  ┌───────────┐  ┌───────────────┐  │  │
│  │  │  start()  │  │  stop()       │  │  │
│  │  │  restart()│  │  health_check │  │  │
│  │  └─────┬─────┘  └───────┬───────┘  │  │
│  │        │                │           │  │
│  │  ┌─────▼────────────────▼───────┐  │  │
│  │  │     tokio::process::Command  │  │  │
│  │  │     (Async Process Control)  │  │  │
│  │  └─────────────┬───────────────┘  │  │
│  └────────────────┼──────────────────┘  │
│                   │                      │
│  ┌────────────────▼──────────────────┐  │
│  │   OpenCode Sidecar Binary        │  │
│  │   opencode serve --port {port}   │  │
│  │                                   │  │
│  │   ┌─────┐ ┌─────┐ ┌───────────┐ │  │
│  │   │ API │ │ SSE │ │ WebSocket │ │  │
│  │   │/api │ │/eve │ │  /ws      │ │  │
│  │   └──┬──┘ └──┬──┘ └─────┬─────┘ │  │
│  └──────┼───────┼──────────┼───────┘  │
│         │       │          │           │
│  ┌──────▼───────▼──────────▼───────┐  │
│  │   WebView (Vue 3 Frontend)     │  │
│  │   HTTP Client + SSE Consumer   │  │
│  └────────────────────────────────┘  │
└───────────────────────────────────────┘
```

## 3. 核心时序图

### 3.1 服务器启动时序

```
User          Frontend         Tauri IPC        ServerManager       OpenCode Server
 │               │                │                  │                    │
 │──Start App───►│                │                  │                    │
 │               │──start_server─►│                  │                    │
 │               │                │──start(config)──►│                    │
 │               │                │                  │──find_port────────►│
 │               │                │                  │◄──available_port───│
 │               │                │                  │                    │
 │               │                │                  │──spawn("opencode   │
 │               │                │                  │   serve --port N") │
 │               │                │                  │───────────────────►│
 │               │                │                  │                    │──init...
 │               │                │                  │                    │
 │               │                │                  │──try_wait()───────►│
 │               │                │                  │◄──Still Running────│
 │               │                │                  │                    │
 │               │                │◄──Ok(port)───────│                    │
 │               │◄──port─────────│                  │                    │
 │               │                │                  │                    │
 │               │──connect SSE──►│──HTTP───────────►│──HTTP─────────────►│
 │               │                │                  │                    │
 │               │◄──SSE stream───│◄────────────────│◄──SSE stream───────│
```

### 3.2 Agent 交互时序

```
User         ChatInterface     SessionStore     APIClient      OpenCode Server
 │               │                │                │                │
 │──type msg───►│                │                │                │
 │               │──sendMessage──►│                │                │
 │               │                │──POST /msg────►│                │
 │               │                │                │──POST /msg────►│
 │               │                │                │                │──LLM call
 │               │                │                │                │
 │               │                │                │◄──SSE chunk────│
 │               │                │◄──onChunk──────│                │
 │               │◄──update UI───│                │                │
 │               │                │                │                │
 │               │                │                │◄──tool_call────│
 │               │                │◄──onToolCall───│                │
 │               │──show confirm─│                │                │
 │               │                │                │                │
 │──approve────►│                │                │                │
 │               │──confirmTool──►│──POST /confirm►│──POST /confirm►│
 │               │                │                │                │──execute
 │               │                │                │◄──result───────│
 │               │                │◄──onComplete───│                │
 │               │◄──final msg───│                │                │
```

### 3.3 崩溃恢复时序

```
Watchdog      ServerManager     OpenCode Server     Frontend
   │               │                │                  │
   │──health_check─►│                │                  │
   │               │──try_wait()───►│                  │
   │               │◄──Exited───────│                  │
   │               │                │                  │
   │◄──can_retry?──│                │                  │
   │──yes──────────►│                │                  │
   │               │──restart()─────│──spawn new───────►│
   │               │                │                  │
   │               │──notify───────│──────────────────►│
   │               │                │                  │──show notification
   │               │                │                  │
```

## 4. 数据流设计

### 4.1 会话数据流

```
┌──────────┐    ┌──────────────┐    ┌──────────────────┐    ┌─────────────┐
│  User    │───►│ ChatInput    │───►│ SessionStore     │───►│ API Client  │
│  Input   │    │ Component    │    │ sendMessage()    │    │ POST /msg   │
└──────────┘    └──────────────┘    └────────┬─────────┘    └──────┬──────┘
                                            │                     │
                                            │                     │ SSE
                                            │                     ▼
                                    ┌───────▼─────────┐    ┌─────────────┐
                                    │ Reactive Update  │◄───│ SSE Stream  │
                                    │ messages[]       │    │ onChunk()   │
                                    │ toolCalls[]      │    │ onToolCall  │
                                    └───────┬─────────┘    └─────────────┘
                                            │
                                            ▼
                                    ┌───────────────┐
                                    │ ChatInterface │
                                    │ Auto-scroll   │
                                    │ Re-render     │
                                    └───────────────┘
```

### 4.2 文件系统数据流

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────┐
│ Drag & Drop  │───►│ Tauri Event  │───►│ Workspace    │───►│ Rust     │
│ or Dialog    │    │ file-drop    │    │ openProject() │    │ FS API   │
└──────────────┘    └──────────────┘    └──────┬───────┘    └──────────┘
                                               │
                                               ▼
                                        ┌──────────────┐
                                        │ File Tree    │
                                        │ Build Tree   │
                                        │ Read Dir     │
                                        └──────┬───────┘
                                               │
                                               ▼
                                        ┌──────────────┐
                                        │ FileNode[]   │
                                        │ Reactive     │
                                        │ Render       │
                                        └──────────────┘
```

## 5. 状态管理设计

### 5.1 Store 职责划分

| Store | 职责 | 持久化 | 关键状态 |
|-------|------|--------|----------|
| SessionStore | 会话 CRUD、消息收发 | 服务端 | sessions[], currentSessionId, messages[] |
| AgentStore | Agent 模式、工具确认 | 无 | currentMode, pendingConfirmations[] |
| SettingsStore | 应用配置、模型管理 | localStorage | theme, modelProviders[], toolPermissions{} |
| WorkspaceStore | 项目文件、最近项目 | Rust 侧 | projectPath, fileTree, selectedFile |

### 5.2 Store 间交互规则

- **SessionStore → AgentStore**: 创建会话时读取 AgentStore.currentMode
- **WorkspaceStore → SessionStore**: 切换项目时关联对应会话
- **SettingsStore → All**: 设置变更影响所有 Store 行为
- **AgentStore → SessionStore**: 工具确认结果写入 SessionStore

## 6. 错误处理策略

### 6.1 错误层级

| 层级 | 错误类型 | 处理策略 |
|------|---------|---------|
| 服务层 | 服务器崩溃 | Watchdog 自动重启，失败后通知用户 |
| 桥接层 | IPC 调用失败 | 前端 toast 提示，提供重试选项 |
| 展示层 | API 请求失败 | 消息区域显示错误，不阻塞 UI |
| 网络层 | SSE 断连 | 自动重连（3s 间隔） |

### 6.2 优雅降级

1. **服务器不可用** - UI 仍可浏览历史会话和设置，显示服务器状态
2. **网络中断** - 本地消息缓存，恢复后重试发送
3. **端口冲突** - 自动探测并切换到可用端口
4. **Sidecar 缺失** - 引导用户下载或配置路径

## 7. 安全设计

### 7.1 API Key 存储

- API Key 通过 Tauri 的安全存储 API 加密保存
- 前端不直接持有 API Key，通过 Rust 侧代理请求
- 导出会话时可选是否包含敏感信息

### 7.2 CSP 策略

```
default-src 'self';
script-src 'self' 'unsafe-inline';
style-src 'self' 'unsafe-inline';
connect-src 'self' http://localhost:* http://127.0.0.1:* ws://localhost:*;
img-src 'self' data: asset: https://asset.localhost;
```

### 7.3 命令执行安全

- `bash` 工具默认权限为 `Ask`，需要用户显式确认
- `delete_file` 工具默认权限为 `Deny`
- 确认对话框显示完整命令内容，防止注入攻击

## 8. 性能优化

### 8.1 前端优化

- **虚拟列表** - 会话列表和文件树使用虚拟滚动
- **惰性加载** - 文件树按需展开加载子目录
- **消息分页** - 长会话分页加载，避免一次性渲染
- **SSE 节流** - 流式输出使用 requestAnimationFrame 节流渲染

### 8.2 后端优化

- **异步进程管理** - 使用 tokio 异步运行时
- **日志轮转** - 保留最近 1000 条日志，避免内存泄漏
- **端口复用** - 快速重启时优先复用上次的端口
- **健康检查** - 5 秒间隔轮询，避免频繁 IPC
