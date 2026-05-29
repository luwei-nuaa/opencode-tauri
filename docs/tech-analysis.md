# 技术选型分析文档

## 1. 核心问题

OpenCode 后端使用 TypeScript/Bun 编写，基于 HTTP 服务器（Hono 框架）。Tauri 2.0 使用 Rust 后端 + WebView 前端。如何将两者有效整合是本项目的核心挑战。

## 2. 候选方案

### 方案 A：Sidecar 模式

将 OpenCode CLI 作为 sidecar 二进制文件打包进 Tauri 应用，通过 `tokio::process::Command` 启动和管理进程。

**架构图：**

```
┌──────────────────────────────────┐
│        Tauri Application         │
│                                  │
│  ┌──────────┐  ┌──────────────┐ │
│  │ WebView  │  │ ServerManager│ │
│  │ (Vue 3)  │  │   (Rust)     │ │
│  └────┬─────┘  └──────┬───────┘ │
│       │ HTTP/SSE       │ spawn   │
│       │                ▼         │
│       │        ┌──────────────┐  │
│       └───────►│ OpenCode     │  │
│                │ Sidecar      │  │
│                │ (Binary)     │  │
│                └──────────────┘  │
└──────────────────────────────────┘
```

**实现细节：**

1. Tauri 配置 `externalBin` 指向 sidecar 二进制
2. Rust 侧通过 `Command::new()` 启动 `opencode serve --port {port}`
3. 前端通过 `http://localhost:{port}` 访问 API
4. SSE 用于流式响应

**优点：**
- ✅ **功能完整性 100%** - 直接复用官方二进制，无需重写任何逻辑
- ✅ **维护成本最低** - OpenCode 更新只需替换 sidecar 二进制文件
- ✅ **进程隔离** - 服务器崩溃不影响 UI 进程
- ✅ **Tauri 原生支持** - `tauri.conf.json` 中的 `externalBin` 配置自动处理跨平台路径
- ✅ **调试方便** - 可独立运行 sidecar 进行调试
- ✅ **版本灵活** - 可同时支持多个 OpenCode 版本

**缺点：**
- ❌ **包体积较大** - 需要打包额外的二进制文件（约 30-80MB，视平台而定）
- ❌ **启动延迟** - 需要启动子进程，约 1-3 秒延迟
- ❌ **内存占用** - 独立进程额外占用约 50-150MB 内存
- ❌ **进程管理复杂** - 需要处理端口冲突、僵尸进程等问题
- ❌ **IPC 开销** - HTTP 通信相比内存直调有网络开销

---

### 方案 B：内嵌 Node.js 运行时

在 Tauri Rust 侧通过 FFI 调用嵌入的 Node.js 运行时，直接在进程内运行 OpenCode 服务器代码。

**架构图：**

```
┌──────────────────────────────────────┐
│          Tauri Application           │
│                                      │
│  ┌──────────┐  ┌──────────────────┐ │
│  │ WebView  │  │   Rust Backend   │ │
│  │ (Vue 3)  │  │                  │ │
│  └────┬─────┘  │  ┌────────────┐  │ │
│       │        │  │ Node.js    │  │ │
│       │        │  │ Runtime    │  │ │
│       │        │  │ (embedded) │  │ │
│       │        │  └──────┬─────┘  │ │
│       │        │         │ eval    │ │
│       │        │  ┌──────▼─────┐   │ │
│       │        │  │ OpenCode   │   │ │
│       │        │  │ Server JS  │   │ │
│       └────────┘  └────────────┘   │ │
└──────────────────────────────────────┘
```

**实现细节：**

1. 使用 `node-bindgen` 或 `napi-rs` 在 Rust 中调用 Node.js
2. 嵌入 Node.js 运行时（约 40MB），加载 OpenCode 的 JS 代码
3. 通过 FFI 桥接实现 Rust ↔ JavaScript 通信
4. 共享进程内存空间

**优点：**
- ✅ **无端口冲突** - 进程内通信，无需 HTTP 端口
- ✅ **启动更快** - 省去进程启动开销
- ✅ **内存共享** - 不需要独立进程的额外内存
- ✅ **低延迟** - FFI 调用比 HTTP 请求快
- ✅ **深度集成** - 可直接调用 OpenCode 内部 API

**缺点：**
- ❌ **包体积最大** - Node.js 运行时约 40MB + OpenCode 代码
- ❌ **内存占用高** - Node.js V8 引擎本身占用 100-200MB
- ❌ **跨平台复杂** - 需要为每个平台编译 Node.js 运行时
- ❌ **FFI 复杂性** - Rust ↔ JS 类型转换、错误处理、异步桥接困难
- ❌ **版本绑定** - 绑定特定 Node.js 版本，升级困难
- ❌ **维护成本高** - OpenCode 代码变更可能导致 FFI 接口不兼容
- ❌ **稳定性风险** - JS 运行时崩溃可能导致整个应用崩溃

---

### 方案 C：Rust 重写核心逻辑

使用 Rust 重写 OpenCode 服务器的核心功能（Agent 编排、会话管理、工具调用等）。

**架构图：**

```
┌──────────────────────────────────────┐
│          Tauri Application           │
│                                      │
│  ┌──────────┐  ┌──────────────────┐ │
│  │ WebView  │  │   Rust Backend   │ │
│  │ (Vue 3)  │  │                  │ │
│  └────┬─────┘  │  ┌────────────┐  │ │
│       │        │  │ OpenCode    │  │ │
│       │        │  │ Core (Rust) │  │ │
│       │        │  │ - Agent     │  │ │
│       │        │  │ - Session   │  │ │
│       │        │  │ - Tools     │  │ │
│       │        │  │ - LSP       │  │ │
│       └────────┘  └────────────┘   │ │
└──────────────────────────────────────┘
```

**优点：**
- ✅ **性能最优** - 原生 Rust，启动最快、内存最小
- ✅ **包体积最小** - 无需额外运行时或二进制
- ✅ **最深度集成** - 完全控制所有逻辑
- ✅ **类型安全** - Rust 编译期保证
- ✅ **无 IPC 开销** - 直接函数调用

**缺点：**
- ❌ **工作量巨大** - OpenCode 核心功能重写需要数月
- ❌ **功能不完整** - 短期无法实现 OpenCode 的全部功能
- ❌ **维护成本最高** - 需要持续跟进 OpenCode 上游变更
- ❌ **LSP/MCP 生态** - Rust 的 LSP/MCP 库不如 JS 生态成熟
- ❌ **75+ 模型适配** - 需要重新实现所有模型提供商的 API 对接
- ❌ **高风险** - 重写过程容易引入 bug

---

## 3. 综合对比

| 评估维度 | 权重 | Sidecar (A) | 内嵌 Node.js (B) | Rust 重写 (C) |
|---------|------|:-----------:|:----------------:|:------------:|
| 功能完整性 | 20% | ⭐⭐⭐⭐⭐ (5) | ⭐⭐⭐⭐⭐ (5) | ⭐⭐ (2) |
| 维护成本 | 20% | ⭐⭐⭐⭐⭐ (5) | ⭐⭐⭐ (3) | ⭐ (1) |
| 启动速度 | 15% | ⭐⭐⭐ (3) | ⭐⭐⭐⭐ (4) | ⭐⭐⭐⭐⭐ (5) |
| 包体积 | 10% | ⭐⭐⭐ (3) | ⭐⭐ (2) | ⭐⭐⭐⭐⭐ (5) |
| 内存占用 | 10% | ⭐⭐⭐ (3) | ⭐⭐ (2) | ⭐⭐⭐⭐⭐ (5) |
| 跨平台兼容 | 10% | ⭐⭐⭐⭐ (4) | ⭐⭐⭐ (3) | ⭐⭐⭐⭐ (4) |
| 实现难度 | 10% | ⭐⭐⭐⭐⭐ (5) | ⭐⭐⭐ (3) | ⭐ (1) |
| 稳定性 | 5% | ⭐⭐⭐⭐ (4) | ⭐⭐⭐ (3) | ⭐⭐⭐⭐ (4) |
| **加权总分** | **100%** | **4.15** | **3.30** | **2.80** |

## 4. 最终选择：Sidecar 模式（方案 A）

### 选择理由

1. **务实优先** - Sidecar 模式是唯一能在合理时间内实现完整功能的方案。OpenCode 包含 75+ 模型适配、LSP 集成、MCP 支持等复杂功能，重写或深度嵌入都需要数倍的开发周期。

2. **维护优势明显** - OpenCode 持续更新迭代，Sidecar 模式只需替换二进制文件即可升级，而方案 B 和 C 都需要大量适配工作。

3. **架构匹配度高** - OpenCode 本身就是 Client/Server 架构，Sidecar 模式完美匹配这一设计。Tauri 的 `externalBin` 配置自动处理跨平台二进制路径，无需额外适配。

4. **风险可控** - 进程隔离意味着服务器崩溃不会导致整个应用崩溃。Watchdog 机制可以自动恢复，用户体验不会受太大影响。

5. **渐进增强** - 后续可以逐步将关键路径用 Rust 重写，从 Sidecar 模式平滑过渡，而不需要一次性重写全部功能。

### 风险与缓解

| 风险 | 概率 | 影响 | 缓解措施 |
|------|------|------|---------|
| Sidecar 启动不稳定 | 中 | 中 | Bun sidecar → Node.js sidecar 备选；启动健康检查 + 重试 |
| 包体积过大 | 高 | 低 | 压缩传输；首次下载后缓存；差量更新 |
| 端口冲突 | 中 | 低 | 自动端口探测 + 端口复用 |
| 进程僵尸/泄漏 | 低 | 中 | kill_on_drop + 优雅关闭 + 定期健康检查 |

## 5. 实现方案细节

### 5.1 Sidecar 打包配置

```json
// tauri.conf.json
{
  "bundle": {
    "externalBin": ["binaries/opencode"]
  }
}
```

Tauri 自动处理平台后缀：
- `binaries/opencode-x86_64-pc-windows-msvc.exe` (Windows x64)
- `binaries/opencode-aarch64-apple-darwin` (macOS ARM)
- `binaries/opencode-x86_64-apple-darwin` (macOS Intel)
- `binaries/opencode-x86_64-unknown-linux-gnu` (Linux x64)

### 5.2 进程生命周期管理

```rust
// 启动
Command::new(&config.binary_path)
    .arg("serve")
    .arg("--port")
    .arg(port.to_string())
    .stdout(Stdio::piped())
    .stderr(Stdio::piped())
    .kill_on_drop(true)  // Tauri 退出时自动终止
    .spawn()

// 停止
1. 发送 SIGTERM (Unix) / CTRL_BREAK_EVENT (Windows)
2. 等待 10 秒
3. 超时后 kill -9

// 崩溃恢复
1. health_check 每 5 秒
2. try_wait() 检测退出
3. 指数退避重启（1s → 2s → 4s → 8s → 16s）
4. 最多 5 次重试
```

### 5.3 前端通信架构

```
Frontend (Vue 3)
├── HTTP REST API  → 请求/响应式调用（会话管理、配置）
├── SSE Stream     → 流式 Agent 响应（打字机效果）
└── Tauri IPC      → 原生能力调用（文件系统、通知）
```

HTTP 和 SSE 直接与 OpenCode 服务器通信（localhost），Tauri IPC 用于需要原生能力的场景。

## 6. 未来演进路径

```
Phase 1 (当前)         Phase 2               Phase 3
Sidecar 模式     →    混合模式             →   原生模式
┌──────────┐      ┌──────────────┐      ┌──────────────┐
│ Sidecar  │      │ Sidecar +    │      │ Rust Native  │
│ Binary   │      │ Rust Cache   │      │ Core         │
│ (100%)   │      │ Layer        │      │ + Sidecar    │
│          │      │              │      │ (fallback)   │
└──────────┘      └──────────────┘      └──────────────┘
                   • Rust 实现           • Rust 实现
                   • 会话缓存            • Agent 编排
                   • 文件索引            • 工具调用
                   • 端口管理            • LSP 客户端
                                        • MCP 适配
```
