# OpenCode Tauri 2.0 Desktop Client

> 将 OpenCode AI Coding Agent 深度集成到 Tauri 2.0 桌面客户端的完整方案实现

## 📋 项目概述

本项目将 [OpenCode](https://github.com/anomalyco/opencode) 的核心 AI 编程能力集成到一个独立的 Tauri 2.0 桌面应用中。这不是简单的 Web 包装，而是通过 Sidecar 架构实现了服务端的深度整合，同时利用 Tauri 的原生 API 提供了超越 Web 端的桌面体验。

### 核心特性

- 🚀 **开箱即用** - 内嵌 OpenCode 服务器，Sidecar 模式自动启动管理
- 💬 **多 Agent 模式** - 支持 Build/Plan/General 三种 Agent 交互模式
- 📁 **项目工作区** - 文件树浏览、代码编辑、Git 状态集成
- 🔔 **系统级通知** - 任务完成时推送原生通知
- ⌨️ **全局快捷键** - Cmd/Ctrl+Shift+O 快速唤起
- 🔗 **深度链接** - opencode:// 协议支持外部跳转
- 📦 **跨平台** - 支持 macOS / Linux / Windows
- 🎨 **现代 UI** - Vue 3 + TypeScript + 深色/浅色主题

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────┐
│                   Tauri 2.0 Runtime                  │
├──────────────────────┬──────────────────────────────┤
│   WebView (Frontend) │    Rust (Backend)            │
│                      │                              │
│  ┌──────────────┐    │  ┌─────────────────────┐     │
│  │  Vue 3 + TS  │    │  │  Server Manager     │     │
│  │              │◄──┼──►│  (Sidecar Control)  │     │
│  │ ┌──────────┐ │    │  └────────┬────────────┘     │
│  │ │ Sessions │ │    │           │                   │
│  │ │ Agent UI │ │    │  ┌────────▼────────────┐     │
│  │ │ Settings │ │    │  │  OpenCode Server    │     │
│  │ │ Workspace│ │    │  │  (Sidecar Process)  │     │
│  │ └──────────┘ │    │  └─────────────────────┘     │
│  │              │    │                              │
│  │ ┌──────────┐ │    │  ┌─────────────────────┐     │
│  │ │ Pinia    │ │    │  │  Native APIs        │     │
│  │ │ Store    │ │    │  │  - FS / Dialogs     │     │
│  │ └──────────┘ │    │  │  - Notifications    │     │
│  │              │    │  │  - Shortcuts        │     │
│  │ ┌──────────┐ │    │  │  - Deep Links       │     │
│  │ │ Compose  │ │    │  └─────────────────────┘     │
│  │ │ API/SSE  │ │    │                              │
│  │ └──────────┘ │    │                              │
│  └──────────────┘    │                              │
└──────────────────────┴──────────────────────────────┘
```

### 架构设计详解

详见 [docs/architecture.md](docs/architecture.md)

## 📁 项目结构

```
opencode-tauri/
├── src-tauri/                    # Rust 后端
│   ├── Cargo.toml               # Rust 依赖配置
│   ├── tauri.conf.json          # Tauri 应用配置
│   └── src/
│       ├── main.rs              # 应用入口
│       ├── lib.rs               # 核心逻辑 + Tauri 插件注册
│       ├── commands.rs          # Tauri IPC 命令
│       ├── server/              # 服务端集成模块
│       │   ├── manager.rs       # 服务器生命周期管理
│       │   ├── watchdog.rs      # 崩溃恢复看门狗
│       │   └── port.rs          # 端口检测与分配
│       └── native/              # 原生能力封装
│           ├── filesystem.rs    # 文件系统操作
│           ├── notifications.rs # 系统通知
│           ├── shortcuts.rs     # 全局快捷键
│           ├── dialogs.rs       # 原生对话框
│           └── deeplink.rs      # 深度链接
├── src/                          # Vue 3 前端
│   ├── main.ts                  # 前端入口
│   ├── App.vue                  # 根组件
│   ├── router/                  # 路由配置
│   ├── stores/                  # Pinia 状态管理
│   │   ├── session.ts           # 会话管理
│   │   ├── agent.ts             # Agent 状态
│   │   ├── settings.ts          # 应用设置
│   │   └── workspace.ts         # 工作区管理
│   ├── components/              # UI 组件
│   │   ├── layout/              # 布局组件
│   │   ├── agent/               # Agent 交互组件
│   │   ├── workspace/           # 工作区组件
│   │   └── settings/            # 设置组件
│   ├── views/                   # 页面视图
│   ├── composables/             # Vue 组合式函数
│   └── api/                     # API 客户端
├── docs/                         # 设计文档
│   ├── architecture.md          # 架构设计文档
│   └── tech-analysis.md         # 技术选型分析
├── scripts/                      # 构建脚本
│   ├── build.sh                 # Unix 构建脚本
│   └── build.ps1                # Windows 构建脚本
├── package.json
├── vite.config.ts
└── README.md
```

## 🔧 技术选型

### 服务端集成方案：Sidecar 模式

经过详细分析对比，我们选择 **Sidecar 模式** 作为服务端集成方案：

| 维度 | Sidecar 模式 | 内嵌 Node.js | Rust 重写 |
|------|-------------|-------------|----------|
| 启动速度 | ⭐⭐⭐ 中等 | ⭐⭐ 慢 | ⭐⭐⭐⭐⭐ 快 |
| 包体积 | ⭐⭐ 较大 | ⭐ 最大 | ⭐⭐⭐⭐ 最小 |
| 内存占用 | ⭐⭐ 中等 | ⭐ 高 | ⭐⭐⭐⭐ 低 |
| 跨平台兼容 | ⭐⭐⭐⭐ 好 | ⭐⭐⭐ 一般 | ⭐⭐⭐⭐ 好 |
| 维护成本 | ⭐⭐⭐⭐ 低 | ⭐⭐⭐ 中 | ⭐ 高 |
| 功能完整性 | ⭐⭐⭐⭐⭐ 完整 | ⭐⭐⭐⭐ 完整 | ⭐⭐ 部分 |

**选择理由：**
1. Sidecar 模式直接复用 OpenCode 官方二进制，保证功能 100% 兼容
2. Tauri 原生支持 Sidecar 打包，集成成本最低
3. 进程隔离带来更好的稳定性，服务器崩溃不影响 UI
4. 维护成本最低，OpenCode 更新只需替换 sidecar 二进制

详见 [docs/tech-analysis.md](docs/tech-analysis.md)

### 前端技术栈

| 技术 | 选型 | 理由 |
|------|------|------|
| 框架 | Vue 3 + TypeScript | 作业要求，组合式 API 提供良好的类型推导 |
| 状态管理 | Pinia | Vue 3 官方推荐，类型安全，模块化设计 |
| CSS | Tailwind CSS 3 | 原子化 CSS，快速构建一致的设计系统 |
| 代码编辑 | CodeMirror 6 | 轻量、可扩展、支持 LSP 集成 |
| Markdown | marked + highlight.js | 成熟的 Markdown 渲染 + 代码高亮方案 |
| 图标 | Lucide Icons | 现代设计风格，Vue 原生支持 |
| 与后端通信 | HTTP REST + SSE | REST 用于请求/响应，SSE 用于流式响应 |

## 🚀 快速开始

### 前置要求

- **Rust** >= 1.70 (`rustup` 安装)
- **Node.js** >= 18
- **npm** >= 9

### 安装与开发

```bash
# 1. 克隆项目
git clone https://github.com/your-username/opencode-tauri.git
cd opencode-tauri

# 2. 安装依赖 + 下载 sidecar
chmod +x scripts/build.sh
./scripts/build.sh install

# 3. 启动开发模式
./scripts/build.sh dev

# 或者手动执行
npm install
npm run tauri dev
```

### 构建发布

```bash
# 构建当前平台
./scripts/build.sh build

# 构建特定目标
./scripts/build.sh build aarch64-apple-darwin
```

构建产物位于 `src-tauri/target/release/bundle/`

## 🎯 核心模块说明

### 1. 服务端管理器 (Server Manager)

负责 OpenCode 服务器进程的完整生命周期管理：

- **启动/停止/重启** - 通过 Tauri Command API 控制进程
- **端口自动检测** - 从 base port 开始扫描，自动找到可用端口
- **崩溃恢复 (Watchdog)** - 指数退避重试，最多 5 次自动重启
- **日志收集** - stdout/stderr 实时捕获，UI 可查看
- **优雅关闭** - 超时 10s 后强制 kill，确保数据安全

### 2. 前端 Agent 交互界面

- **消息气泡** - 支持 Markdown 渲染、代码语法高亮
- **流式输出** - SSE 实时显示 Agent 响应
- **工具调用可视化** - 展示 grep/read_file/bash 等工具调用链
- **文件操作展示** - 显示 Agent 读取/修改的文件列表
- **命令确认对话框** - Agent 执行 shell 命令前需用户确认

### 3. 原生能力集成

| 能力 | Tauri API | 功能说明 |
|------|----------|---------|
| 文件系统 | `tauri-plugin-fs` | 项目目录浏览、文件读写 |
| 文件对话框 | `tauri-plugin-dialog` | 原生文件选择器 |
| 系统通知 | `tauri-plugin-notification` | 任务完成推送 |
| 全局快捷键 | `tauri-plugin-global-shortcut` | Cmd+Shift+O/N |
| 深度链接 | `tauri-plugin-deep-link` | opencode:// 协议 |
| 拖拽打开 | Tauri fileDropEnabled | 拖拽文件夹打开项目 |
| 自动更新 | `tauri-plugin-updater` | 版本检测与更新 |

## 🔌 深度链接协议

支持 `opencode://` 协议：

| 链接 | 动作 |
|------|------|
| `opencode://session/{id}` | 打开指定会话 |
| `opencode://new?mode=build` | 新建 Build 模式会话 |
| `opencode://settings` | 打开设置页 |

## 📸 截图

> 运行 `npm run tauri dev` 后可体验完整 UI

### 主界面
- 左侧：会话列表 + 搜索/筛选 + 快捷模式切换
- 中间：Agent 聊天界面（消息 + 工具调用 + 命令确认）
- 右侧：项目工作区（文件树 + 代码编辑器）

### 设置页面
- 外观：主题切换（深色/浅色/跟随系统）、字体大小、编辑器字体
- 模型：API Key 管理、模型选择、提供商配置
- Agent：默认模式、工具权限（Allow/Ask/Deny）
- 服务器：自动启动、端口配置

## 📄 设计文档

- [架构设计文档](docs/architecture.md) - 系统架构、模块划分、时序图
- [技术选型分析](docs/tech-analysis.md) - 三种服务端集成方案的详细对比

## 📝 License

MIT
