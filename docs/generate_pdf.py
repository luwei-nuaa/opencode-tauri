#!/usr/bin/env python3
"""Generate the OpenCode Tauri Design Document PDF."""

import os
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.lib.units import inch, cm, mm
from reportlab.lib import colors
from reportlab.platypus import (
    Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.platypus import SimpleDocTemplate

# ── Font Registration ──
pdfmetrics.registerFont(TTFont('NotoSerifSC', '/usr/share/fonts/truetype/noto-serif-sc/NotoSerifSC-Regular.ttf'))
pdfmetrics.registerFont(TTFont('NotoSerifSCBold', '/usr/share/fonts/truetype/noto-serif-sc/NotoSerifSC-Bold.ttf'))
pdfmetrics.registerFont(TTFont('NotoSerifSCSemiBold', '/usr/share/fonts/truetype/noto-serif-sc/NotoSerifSC-SemiBold.ttf'))
pdfmetrics.registerFont(TTFont('SarasaMonoSC', '/usr/share/fonts/truetype/chinese/SarasaMonoSC-Regular.ttf'))
pdfmetrics.registerFont(TTFont('SarasaMonoSCBold', '/usr/share/fonts/truetype/chinese/SarasaMonoSC-Bold.ttf'))
pdfmetrics.registerFont(TTFont('DejaVuSans', '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'))

registerFontFamily('NotoSerifSC', normal='NotoSerifSC', bold='NotoSerifSCBold')
registerFontFamily('SarasaMonoSC', normal='SarasaMonoSC', bold='SarasaMonoSCBold')

# ── Palette ──
PAGE_BG       = colors.HexColor('#f4f3f2')
SECTION_BG    = colors.HexColor('#efeeed')
CARD_BG       = colors.HexColor('#eae9e6')
TABLE_STRIPE  = colors.HexColor('#f2f2f0')
HEADER_FILL   = colors.HexColor('#6f674e')
BORDER        = colors.HexColor('#ccc5af')
ICON          = colors.HexColor('#776940')
ACCENT        = colors.HexColor('#287189')
TEXT_PRIMARY   = colors.HexColor('#272623')
TEXT_MUTED     = colors.HexColor('#838179')
SEM_SUCCESS   = colors.HexColor('#3f7652')
SEM_WARNING   = colors.HexColor('#91763f')
SEM_ERROR     = colors.HexColor('#a95952')
SEM_INFO      = colors.HexColor('#52779c')

# ── Page Setup ──
PAGE_W, PAGE_H = A4
LEFT_MARGIN = 1.0 * inch
RIGHT_MARGIN = 1.0 * inch
TOP_MARGIN = 0.8 * inch
BOTTOM_MARGIN = 0.8 * inch
CONTENT_W = PAGE_W - LEFT_MARGIN - RIGHT_MARGIN

# ── Styles ──
styles = getSampleStyleSheet()

cover_title = ParagraphStyle(
    'CoverTitle', fontName='NotoSerifSC', fontSize=36, leading=48,
    alignment=TA_CENTER, textColor=ACCENT, spaceAfter=20
)
cover_subtitle = ParagraphStyle(
    'CoverSubtitle', fontName='NotoSerifSC', fontSize=16, leading=24,
    alignment=TA_CENTER, textColor=TEXT_MUTED, spaceAfter=8
)
cover_meta = ParagraphStyle(
    'CoverMeta', fontName='NotoSerifSC', fontSize=12, leading=18,
    alignment=TA_CENTER, textColor=TEXT_MUTED
)

h1_style = ParagraphStyle(
    'H1Custom', fontName='NotoSerifSC', fontSize=20, leading=28,
    textColor=ACCENT, spaceBefore=24, spaceAfter=12, wordWrap='CJK'
)
h2_style = ParagraphStyle(
    'H2Custom', fontName='NotoSerifSC', fontSize=15, leading=22,
    textColor=TEXT_PRIMARY, spaceBefore=18, spaceAfter=8, wordWrap='CJK'
)
h3_style = ParagraphStyle(
    'H3Custom', fontName='NotoSerifSC', fontSize=12, leading=18,
    textColor=TEXT_PRIMARY, spaceBefore=12, spaceAfter=6, wordWrap='CJK'
)
body_style = ParagraphStyle(
    'BodyCustom', fontName='NotoSerifSC', fontSize=10.5, leading=18,
    alignment=TA_LEFT, textColor=TEXT_PRIMARY, spaceAfter=6,
    firstLineIndent=21, wordWrap='CJK'
)
body_no_indent = ParagraphStyle(
    'BodyNoIndent', fontName='NotoSerifSC', fontSize=10.5, leading=18,
    alignment=TA_LEFT, textColor=TEXT_PRIMARY, spaceAfter=6, wordWrap='CJK'
)
code_style = ParagraphStyle(
    'CodeCustom', fontName='SarasaMonoSC', fontSize=9, leading=14,
    alignment=TA_LEFT, textColor=TEXT_PRIMARY, spaceAfter=4,
    leftIndent=12, wordWrap='CJK'
)
caption_style = ParagraphStyle(
    'CaptionCustom', fontName='NotoSerifSC', fontSize=9, leading=14,
    alignment=TA_CENTER, textColor=TEXT_MUTED, spaceAfter=12
)
bullet_style = ParagraphStyle(
    'BulletCustom', fontName='NotoSerifSC', fontSize=10.5, leading=18,
    alignment=TA_LEFT, textColor=TEXT_PRIMARY, spaceAfter=4,
    leftIndent=24, bulletIndent=12, wordWrap='CJK'
)
table_header_style = ParagraphStyle(
    'TableHeader', fontName='NotoSerifSC', fontSize=10, leading=14,
    alignment=TA_CENTER, textColor=colors.white, wordWrap='CJK'
)
table_cell_style = ParagraphStyle(
    'TableCell', fontName='NotoSerifSC', fontSize=9.5, leading=14,
    alignment=TA_CENTER, textColor=TEXT_PRIMARY, wordWrap='CJK'
)
table_cell_left = ParagraphStyle(
    'TableCellLeft', fontName='NotoSerifSC', fontSize=9.5, leading=14,
    alignment=TA_LEFT, textColor=TEXT_PRIMARY, wordWrap='CJK'
)

# ── Helper functions ──
def h1(text):
    return Paragraph(f'<b>{text}</b>', h1_style)

def h2(text):
    return Paragraph(f'<b>{text}</b>', h2_style)

def h3(text):
    return Paragraph(f'<b>{text}</b>', h3_style)

def body(text):
    return Paragraph(text, body_style)

def body_ni(text):
    return Paragraph(text, body_no_indent)

def bullet(text):
    return Paragraph(f'\u2022 {text}', bullet_style)

def code(text):
    return Paragraph(text, code_style)

def spacer(h=12):
    return Spacer(1, h)

def make_table(headers, rows, col_ratios=None):
    """Create a styled table with header and data rows."""
    data = []
    header_row = [Paragraph(f'<b>{h}</b>', table_header_style) for h in headers]
    data.append(header_row)

    for row in rows:
        data_row = []
        for i, cell in enumerate(row):
            st = table_cell_left if i == 0 else table_cell_style
            data_row.append(Paragraph(str(cell), st))
        data.append(data_row)

    if col_ratios:
        col_widths = [r * CONTENT_W for r in col_ratios]
    else:
        col_widths = [CONTENT_W / len(headers)] * len(headers)

    table = Table(data, colWidths=col_widths, hAlign='CENTER')
    style_cmds = [
        ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]
    for i in range(1, len(data)):
        bg = colors.white if i % 2 == 1 else TABLE_STRIPE
        style_cmds.append(('BACKGROUND', (0, i), (-1, i), bg))
    table.setStyle(TableStyle(style_cmds))
    return table

def add_image(path, max_width=None, caption_text=None):
    """Add an image with optional caption."""
    elements = []
    if not os.path.exists(path):
        elements.append(Paragraph(f'[Image not found: {path}]', body_style))
        return elements
    w = max_width or CONTENT_W * 0.9
    # Calculate max height based on available page space
    max_height = 500  # limit height to avoid page overflow
    img = Image(path, width=w, height=None)
    img.hAlign = 'CENTER'
    # Maintain aspect ratio
    from reportlab.lib.utils import ImageReader
    ir = ImageReader(path)
    iw, ih = ir.getSize()
    ratio = ih / iw
    calculated_height = w * ratio
    if calculated_height > max_height:
        # Scale down to fit max height
        w = max_height / ratio
        calculated_height = max_height
    img = Image(path, width=w, height=calculated_height)
    img.hAlign = 'CENTER'
    elements.append(img)
    if caption_text:
        elements.append(Paragraph(caption_text, caption_style))
    return elements

# ── Document Template ──
class TocDocTemplate(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        if hasattr(flowable, 'bookmark_name'):
            level = getattr(flowable, 'bookmark_level', 0)
            text = getattr(flowable, 'bookmark_text', '')
            key = getattr(flowable, 'bookmark_key', '')
            self.notify('TOCEntry', (level, text, self.page, key))

import hashlib

def add_heading(text, style, level=0):
    key = 'h_%s' % hashlib.md5(text.encode()).hexdigest()[:8]
    p = Paragraph(f'<a name="{key}"/><b>{text}</b>', style)
    p.bookmark_name = text
    p.bookmark_level = level
    p.bookmark_text = text
    p.bookmark_key = key
    return p

# ── Build Document ──
OUTPUT_DIR = '/home/z/my-project/download/opencode-tauri/docs/'
IMAGES_DIR = os.path.join(OUTPUT_DIR, 'images')
os.makedirs(OUTPUT_DIR, exist_ok=True)
OUTPUT_PDF = os.path.join(OUTPUT_DIR, 'design-document.pdf')

doc = TocDocTemplate(
    OUTPUT_PDF,
    pagesize=A4,
    leftMargin=LEFT_MARGIN,
    rightMargin=RIGHT_MARGIN,
    topMargin=TOP_MARGIN,
    bottomMargin=BOTTOM_MARGIN,
)

story = []

# ── Cover Page ──
story.append(Spacer(1, PAGE_H * 0.25))
story.append(Paragraph('<b>OpenCode Tauri 2.0</b>', cover_title))
story.append(Spacer(1, 12))
story.append(Paragraph('<b>AI Coding Agent Desktop Client</b>', ParagraphStyle(
    'CoverTitleEN', fontName='NotoSerifSC', fontSize=20, leading=28,
    alignment=TA_CENTER, textColor=TEXT_MUTED
)))
story.append(Spacer(1, 40))
story.append(Paragraph('架构设计文档', ParagraphStyle(
    'CoverDocType', fontName='NotoSerifSC', fontSize=24, leading=32,
    alignment=TA_CENTER, textColor=ACCENT
)))
story.append(Spacer(1, 60))
story.append(Paragraph('技术选型分析 / 系统架构 / 核心模块设计', cover_meta))
story.append(Spacer(1, 20))
story.append(Paragraph('2026', cover_meta))
story.append(PageBreak())

# ── Table of Contents ──
toc = TableOfContents()
toc.levelStyles = [
    ParagraphStyle('TOC1', fontName='NotoSerifSC', fontSize=12, leading=20, leftIndent=20),
    ParagraphStyle('TOC2', fontName='NotoSerifSC', fontSize=10.5, leading=18, leftIndent=40),
]
story.append(Paragraph('<b>目录</b>', ParagraphStyle(
    'TOCTitle', fontName='NotoSerifSC', fontSize=18, leading=24,
    alignment=TA_CENTER, textColor=ACCENT, spaceAfter=24
)))
story.append(toc)
story.append(PageBreak())

# ════════════════════════════════════════════════
# Section 1: 项目背景与目标
# ════════════════════════════════════════════════
story.append(add_heading('一、项目背景与目标', h1_style, 0))
story.append(spacer(6))

story.append(body(
    'OpenCode 是一个开源的 AI 编程助手，采用 Client/Server 架构，后端基于 Bun/Node.js + TypeScript 的 HTTP 服务器'
    '（Hono 框架），内置 Agent 编排、会话管理、工具调用、LSP 集成、MCP 支持等功能。前端支持多种客户端形态，'
    '包括 TUI（终端界面）、Web UI（浏览器访问）、Desktop App（桌面应用）和 VS Code 插件。OpenCode 支持 75+ '
    '模型提供商，具备多 Agent 模式、文件快照与撤销系统、会话共享与多会话并发等核心特性。'
))

story.append(spacer(6))
story.append(add_heading('1.1 当前桌面端现状', h2_style, 1))
story.append(body(
    'OpenCode 桌面端最初基于 Tauri 构建，但已于 2026 年 4 月宣布迁移到 Electron。迁移原因主要包括：'
    'WebKit 渲染性能与跨平台一致性问题、Bun sidecar 启动不稳定等。当前 Tauri 版本处于维护状态，仅保留自动更新'
    '兼容性。本项目旨在重新设计并实现一个基于 Tauri 2.0 的独立桌面客户端，通过深度的能力整合与架构设计，'
    '解决原方案存在的问题，提供超越 Web 端的原生桌面体验。'
))

story.append(spacer(6))
story.append(add_heading('1.2 核心目标', h2_style, 1))
story.append(bullet('服务端集成：在 Tauri 2.0 应用中内嵌/启动 OpenCode 服务器，实现"开箱即用"'))
story.append(bullet('前端交互：设计并实现一个现代化的桌面 UI，替代原有的终端/Web 界面'))
story.append(bullet('原生能力增强：利用 Tauri 的原生 API 提供超越 Web 端的体验'))
story.append(bullet('架构合理性：代码结构清晰、可维护、可扩展'))

# ════════════════════════════════════════════════
# Section 2: 技术选型分析
# ════════════════════════════════════════════════
story.append(spacer(18))
story.append(add_heading('二、技术选型分析', h1_style, 0))
story.append(spacer(6))

story.append(body(
    'OpenCode 后端使用 TypeScript/Bun 编写，基于 HTTP 服务器。Tauri 2.0 使用 Rust 后端 + WebView 前端。'
    '如何将两者有效整合是本项目的核心挑战。我们对三种候选方案进行了深入对比分析。'
))

story.append(spacer(8))
story.append(add_heading('2.1 方案 A：Sidecar 模式', h2_style, 1))
story.append(body(
    '将 OpenCode CLI 作为 sidecar 二进制文件打包进 Tauri 应用，通过 tokio::process::Command 启动和管理进程。'
    'Tauri 配置 externalBin 指向 sidecar 二进制，Rust 侧通过 Command::new() 启动 "opencode serve --port {port}"，'
    '前端通过 http://localhost:{port} 访问 API，SSE 用于流式响应。Tauri 的 externalBin 配置自动处理跨平台路径'
    '（如 opencode-aarch64-apple-darwin、opencode-x86_64-pc-windows-msvc.exe 等），开发者无需手动适配。'
))

story.append(spacer(8))
story.append(add_heading('2.2 方案 B：内嵌 Node.js 运行时', h2_style, 1))
story.append(body(
    '在 Tauri Rust 侧通过 FFI 调用嵌入的 Node.js 运行时，直接在进程内运行 OpenCode 服务器代码。'
    '使用 node-bindgen 或 napi-rs 在 Rust 中调用 Node.js，嵌入 Node.js 运行时（约 40MB），加载 OpenCode 的 '
    'JS 代码，通过 FFI 桥接实现 Rust 与 JavaScript 的双向通信。此方案可消除端口冲突问题，实现进程内通信，'
    '启动更快且低延迟，但跨平台编译复杂度高，FFI 类型转换和异步桥接困难，维护成本较高。'
))

story.append(spacer(8))
story.append(add_heading('2.3 方案 C：Rust 重写核心逻辑', h2_style, 1))
story.append(body(
    '使用 Rust 重写 OpenCode 服务器的核心功能（Agent 编排、会话管理、工具调用等）。此方案性能最优，包体积最小，'
    '可实现最深度的集成，但工作量巨大，短期无法实现全部功能，需要重新实现 75+ 模型提供商的 API 对接、'
    'LSP/MCP 生态适配等，维护成本最高。Rust 的 LSP/MCP 库不如 JS 生态成熟，重写过程容易引入 bug。'
))

story.append(spacer(8))
story.append(add_heading('2.4 综合对比', h2_style, 1))
story.append(spacer(8))

comparison_table = make_table(
    ['评估维度', '权重', 'Sidecar (A)', '内嵌 Node.js (B)', 'Rust 重写 (C)'],
    [
        ['功能完整性', '20%', '5', '5', '2'],
        ['维护成本', '20%', '5', '3', '1'],
        ['启动速度', '15%', '3', '4', '5'],
        ['包体积', '10%', '3', '2', '5'],
        ['内存占用', '10%', '3', '2', '5'],
        ['跨平台兼容', '10%', '4', '3', '4'],
        ['实现难度', '10%', '5', '3', '1'],
        ['稳定性', '5%', '4', '3', '4'],
        ['加权总分', '100%', '4.15', '3.30', '2.80'],
    ],
    col_ratios=[0.18, 0.10, 0.18, 0.22, 0.22]
)
story.append(comparison_table)
story.append(Paragraph('表 1：三种服务端集成方案综合对比', caption_style))

story.append(spacer(12))
story.append(add_heading('2.5 最终选择：Sidecar 模式', h2_style, 1))
story.append(body(
    '经过详细分析，我们选择 Sidecar 模式作为服务端集成方案。选择理由如下：第一，Sidecar 模式是唯一能在合理时间内'
    '实现完整功能的方案，OpenCode 包含 75+ 模型适配、LSP 集成、MCP 支持等复杂功能，重写或深度嵌入都需要数倍的开发周期。'
    '第二，OpenCode 持续更新迭代，Sidecar 模式只需替换二进制文件即可升级，维护优势明显。第三，进程隔离意味着服务器'
    '崩溃不会导致整个应用崩溃，Watchdog 机制可以自动恢复。第四，后续可以逐步将关键路径用 Rust 重写，从 Sidecar '
    '模式平滑过渡，实现渐进增强。'
))

# ════════════════════════════════════════════════
# Section 3: 系统架构设计
# ════════════════════════════════════════════════
story.append(spacer(18))
story.append(add_heading('三、系统架构设计', h1_style, 0))
story.append(spacer(6))

story.append(body(
    'OpenCode Tauri 客户端采用分层架构设计，将系统分为三个主要层次：展示层（Vue 3 前端 UI）、桥接层（Tauri IPC + '
    '原生 API）和服务层（OpenCode Server + Rust 原生能力）。这种分层设计的核心优势在于各层之间通过明确的接口通信，'
    '任意层的变化不会影响其他层的稳定性。'
))

story.append(spacer(8))
# Add system architecture image
arch_img = os.path.join(IMAGES_DIR, 'system-architecture.png')
for el in add_image(arch_img, max_width=CONTENT_W * 0.85, caption_text='图 1：系统整体架构图'):
    story.append(el)

story.append(spacer(8))
story.append(add_heading('3.1 展示层', h2_style, 1))
story.append(body(
    '展示层基于 Vue 3 + TypeScript 构建，使用 Pinia 进行状态管理，Tailwind CSS 实现 UI 样式。'
    '核心视图包括：Session View（会话管理）、Agent Chat UI（Agent 交互界面）、Settings View（配置管理）和 '
    'Workspace View（项目工作区）。每个视图通过对应的 Pinia Store 管理状态，通过 API Client 和 Composables '
    '与后端通信。API Client 同时支持 HTTP REST（请求/响应式调用）和 SSE（流式 Agent 响应）两种通信模式。'
))

story.append(spacer(8))
story.append(add_heading('3.2 桥接层', h2_style, 1))
story.append(body(
    '桥接层由 Tauri IPC Commands 和 Tauri Plugins 两部分组成。Commands 包括 start_server、stop_server、'
    'restart_server、get_server_status、open_project_directory、get_recent_projects、export_session 等，'
    '实现了前端对后端服务的完整控制。Plugins 包括 fs（文件系统）、dialog（原生对话框）、notification（系统通知）、'
    'global-shortcut（全局快捷键）、deep-link（深度链接）、shell（进程管理）、updater（自动更新）等，'
    '提供了 Tauri 2.0 原生能力的完整封装。'
))

story.append(spacer(8))
story.append(add_heading('3.3 服务层', h2_style, 1))
story.append(body(
    '服务层是整个系统的核心，包含 Server Manager 和 OpenCode Sidecar 两个主要组件。Server Manager 使用 Rust '
    '实现，负责 OpenCode 服务器进程的完整生命周期管理，包括进程启动/停止/重启、端口检测与分配、崩溃恢复看门狗、'
    '日志收集与展示等功能。OpenCode Sidecar 作为子进程运行，提供 Agent 编排、会话管理、工具调用、LSP 集成、'
    'MCP 支持等完整功能。两者之间通过 HTTP API 通信，实现了良好的进程隔离。'
))

# ════════════════════════════════════════════════
# Section 4: 服务端集成方案
# ════════════════════════════════════════════════
story.append(spacer(18))
story.append(add_heading('四、服务端集成方案', h1_style, 0))
story.append(spacer(6))

story.append(body(
    '服务端集成是本项目的核心挑战，需要在 Tauri 2.0 中可靠地运行 OpenCode 服务器进程。以下详细说明基于 Sidecar '
    '模式的集成方案实现。'
))

story.append(spacer(8))
# Add server integration flow image
flow_img = os.path.join(IMAGES_DIR, 'server-integration-flow.png')
for el in add_image(flow_img, max_width=CONTENT_W * 0.8, caption_text='图 2：Sidecar 服务器集成流程'):
    story.append(el)

story.append(spacer(8))
story.append(add_heading('4.1 进程生命周期管理', h2_style, 1))
story.append(body(
    'Server Manager 使用 tokio 异步运行时管理 OpenCode 服务器进程的完整生命周期。启动时，通过 Command::new() '
    '创建子进程，设置 kill_on_drop(true) 确保应用退出时自动终止子进程，同时通过 Stdio::piped() 捕获 '
    'stdout 和 stderr 输出。停止时采用优雅关闭策略：先发送 SIGTERM 信号（Unix）或 CTRL_BREAK_EVENT（Windows），'
    '等待 10 秒超时后强制终止。健康检查每 5 秒执行一次 try_wait()，检测进程是否异常退出。'
))

story.append(spacer(8))
story.append(add_heading('4.2 端口检测与分配', h2_style, 1))
story.append(body(
    '端口管理模块负责自动检测和分配可用端口。启动时从 base port（默认 3000）开始扫描，检查每个端口是否可用'
    '（通过 TcpListener::bind 测试），最多扫描 100 个端口。如果全部不可用，则回退到操作系统自动分配端口'
    '（bind 到端口 0）。同时提供 check_port_available 命令供前端查询指定端口的可用性，以及 '
    'find_available_port 命令自动寻找可用端口。'
))

story.append(spacer(8))
story.append(add_heading('4.3 崩溃恢复（Watchdog 机制）', h2_style, 1))
story.append(body(
    'Watchdog 看门狗机制实现了自动崩溃恢复功能。当服务器进程异常退出时，Watchdog 会使用指数退避策略进行自动重启'
    '（1s、2s、4s、8s、16s），最多重试 5 次。每次重试前检查 can_retry() 判断是否达到最大重试次数。重启成功后'
    '通过 reset() 重置计数器。超过最大重试次数后，Watchdog 停止重试并通过系统通知告知用户服务器恢复失败。'
    '健康检查由 Server Manager 的 health_check() 方法驱动，每次调用时检查进程状态并在必要时触发 Watchdog。'
))

story.append(spacer(8))
story.append(add_heading('4.4 资源管理', h2_style, 1))
story.append(body(
    '服务器日志通过 BufReader 异步捕获 stdout 和 stderr 输出，使用 tracing 框架记录到日志系统。'
    '日志条目存储在 Server Manager 的 Vec<LogEntry> 中，最多保留 1000 条，超出后自动删除最早的条目。'
    '前端通过 get_server_logs 命令获取日志列表，可在 UI 中实时查看后端日志。日志条目包含时间戳、'
    '日志级别和消息内容，便于问题排查和运行状态监控。'
))

# ════════════════════════════════════════════════
# Section 5: Agent 交互设计
# ════════════════════════════════════════════════
story.append(spacer(18))
story.append(add_heading('五、Agent 交互设计', h1_style, 0))
story.append(spacer(6))

story.append(body(
    'Agent 交互是用户与 AI 编程助手的核心交互界面。设计目标是提供直观、高效的对话式交互体验，同时完整展示 '
    'Agent 的工具调用过程，让用户对 Agent 的行为有清晰的感知和控制。'
))

story.append(spacer(8))
# Add agent interaction sequence image
seq_img = os.path.join(IMAGES_DIR, 'agent-interaction-sequence.png')
for el in add_image(seq_img, max_width=CONTENT_W * 0.85, caption_text='图 3：Agent 交互时序图'):
    story.append(el)

story.append(spacer(8))
story.append(add_heading('5.1 消息交互流程', h2_style, 1))
story.append(body(
    '消息交互采用 SSE（Server-Sent Events）实现流式响应。用户输入消息后，SessionStore 将消息添加到本地状态，'
    '然后通过 API Client 发送 POST 请求到 OpenCode 服务器。服务器将 LLM 的响应通过 SSE 事件流逐块返回，'
    '前端通过 onChunk 回调实时更新消息内容，实现"打字机"效果。同时，onToolCall 回调处理工具调用事件，'
    'onFileOperation 回调处理文件操作事件，onComplete 回调标记响应结束。'
))

story.append(spacer(8))
story.append(add_heading('5.2 工具调用可视化', h2_style, 1))
story.append(body(
    '当 Agent 使用工具时（如 grep、read_file、bash 等），ToolCallPanel 组件会展示工具调用的详细信息，'
    '包括工具名称、输入参数和输出结果。工具调用面板支持展开/折叠，默认折叠显示一行摘要信息。'
    '文件操作（读取/写入/编辑/删除）以文件操作列表的形式展示，不同操作类型使用不同颜色标记。'
    '命令执行（bash 工具）需要用户显式确认，CommandConfirmation 组件会显示待执行的命令内容，'
    '并提供"批准"和"拒绝"两个操作按钮。'
))

story.append(spacer(8))
story.append(add_heading('5.3 工具权限管理', h2_style, 1))
story.append(spacer(6))

perm_table = make_table(
    ['工具名称', '默认权限', '说明'],
    [
        ['read_file', 'Allow', '读取文件，无安全风险'],
        ['write_file', 'Ask', '写入文件，需用户确认'],
        ['edit_file', 'Ask', '编辑文件，需用户确认'],
        ['bash', 'Ask', '执行 Shell 命令，需用户确认'],
        ['grep', 'Allow', '搜索文件内容，无安全风险'],
        ['glob', 'Allow', '搜索文件路径，无安全风险'],
        ['list_files', 'Allow', '列出目录文件，无安全风险'],
        ['delete_file', 'Deny', '删除文件，默认禁止'],
    ],
    col_ratios=[0.25, 0.20, 0.55]
)
story.append(perm_table)
story.append(Paragraph('表 2：工具权限配置', caption_style))

# ════════════════════════════════════════════════
# Section 6: Tauri 原生能力整合
# ════════════════════════════════════════════════
story.append(spacer(18))
story.append(add_heading('六、Tauri 原生能力整合', h1_style, 0))
story.append(spacer(6))

story.append(body(
    'Tauri 2.0 提供了丰富的原生 API，本方案充分利用这些能力，提供超越 Web 端的桌面体验。'
    '以下是各原生能力的详细集成方案。'
))

story.append(spacer(8))
story.append(add_heading('6.1 文件系统原生集成', h2_style, 1))
story.append(body(
    '使用 Tauri 的 fs API 实现项目文件夹的打开/浏览。文件树通过 Rust 侧的 read_directory 和 build_file_tree '
    '函数构建，支持递归加载子目录。文件拖拽打开通过 Tauri 的 fileDropEnabled 配置启用，用户可直接将文件夹'
    '拖拽到应用窗口加载项目。最近打开项目列表持久化存储，通过 get_recent_projects 和 add_recent_project '
    '命令管理，最多保留 20 个项目记录。使用 Tauri 的原生文件选择器对话框选择项目目录，替代 Web 端的文件输入。'
))

story.append(spacer(8))
story.append(add_heading('6.2 系统级通知', h2_style, 1))
story.append(body(
    '当 Agent 完成长时间任务时，使用 tauri-plugin-notification 发送系统原生通知，即使应用处于后台也能收到提醒。'
    '通知内容包含任务描述和耗时信息，点击通知可跳转到对应会话。同时，当服务器崩溃并自动恢复时，也会发送通知'
    '告知用户。通知模块提供了 build_task_completion_notification 和 build_crash_recovery_notification '
    '两个辅助函数，用于构建不同类型的通知内容。'
))

story.append(spacer(8))
story.append(add_heading('6.3 全局快捷键', h2_style, 1))
story.append(spacer(6))

shortcut_table = make_table(
    ['快捷键', '功能', '说明'],
    [
        ['Cmd/Ctrl + Shift + O', '显示/隐藏窗口', '全局唤起，随时可用'],
        ['Cmd/Ctrl + Shift + N', '新建会话', '快速创建新会话'],
        ['Enter', '发送消息', '聊天输入框内'],
        ['Shift + Enter', '换行', '聊天输入框内'],
    ],
    col_ratios=[0.30, 0.25, 0.45]
)
story.append(shortcut_table)
story.append(Paragraph('表 3：全局快捷键配置', caption_style))

story.append(spacer(8))
story.append(add_heading('6.4 深度链接（Deep Link）', h2_style, 1))
story.append(body(
    '支持 opencode:// 协议，允许从浏览器或其他应用跳转打开特定会话或功能。深度链接由 Rust 侧的 deeplink 模块解析，'
    '支持三种链接格式：opencode://session/{id} 打开指定会话，opencode://new?mode={build|plan|general} 创建新会话，'
    'opencode://settings 打开设置页。在 Tauri setup 阶段注册 deep-link 插件，前端通过事件监听处理深度链接动作。'
))

story.append(spacer(8))
story.append(add_heading('6.5 原生能力汇总', h2_style, 1))
story.append(spacer(6))

native_table = make_table(
    ['原生能力', 'Tauri API', '功能说明'],
    [
        ['文件系统', 'tauri-plugin-fs', '项目目录浏览、文件读写'],
        ['文件对话框', 'tauri-plugin-dialog', '原生文件选择器'],
        ['系统通知', 'tauri-plugin-notification', '任务完成推送'],
        ['全局快捷键', 'tauri-plugin-global-shortcut', 'Cmd+Shift+O/N'],
        ['深度链接', 'tauri-plugin-deep-link', 'opencode:// 协议'],
        ['拖拽打开', 'Tauri fileDropEnabled', '拖拽文件夹打开项目'],
        ['自动更新', 'tauri-plugin-updater', '版本检测与更新'],
    ],
    col_ratios=[0.20, 0.35, 0.45]
)
story.append(native_table)
story.append(Paragraph('表 4：Tauri 原生能力整合汇总', caption_style))

# ════════════════════════════════════════════════
# Section 7: 前端技术架构
# ════════════════════════════════════════════════
story.append(spacer(18))
story.append(add_heading('七、前端技术架构', h1_style, 0))
story.append(spacer(6))

story.append(add_heading('7.1 技术栈选择', h2_style, 1))
story.append(spacer(6))

frontend_table = make_table(
    ['技术', '选型', '理由'],
    [
        ['框架', 'Vue 3 + TypeScript', '组合式 API 提供良好的类型推导'],
        ['状态管理', 'Pinia', 'Vue 3 官方推荐，类型安全'],
        ['CSS', 'Tailwind CSS 3', '原子化 CSS，快速构建一致的设计系统'],
        ['代码编辑', 'CodeMirror 6', '轻量、可扩展、支持 LSP 集成'],
        ['Markdown', 'marked + highlight.js', '成熟的 Markdown 渲染 + 代码高亮方案'],
        ['图标', 'Lucide Icons', '现代设计风格，Vue 原生支持'],
        ['通信方式', 'HTTP REST + SSE', 'REST 用于请求/响应，SSE 用于流式响应'],
    ],
    col_ratios=[0.15, 0.30, 0.55]
)
story.append(frontend_table)
story.append(Paragraph('表 5：前端技术栈', caption_style))

story.append(spacer(8))
story.append(add_heading('7.2 状态管理设计', h2_style, 1))
story.append(spacer(6))

store_table = make_table(
    ['Store', '职责', '持久化', '关键状态'],
    [
        ['SessionStore', '会话 CRUD、消息收发', '服务端', 'sessions[], currentSessionId'],
        ['AgentStore', 'Agent 模式、工具确认', '无', 'currentMode, pendingConfirmations[]'],
        ['SettingsStore', '应用配置、模型管理', 'localStorage', 'theme, modelProviders[]'],
        ['WorkspaceStore', '项目文件、最近项目', 'Rust 侧', 'projectPath, fileTree'],
    ],
    col_ratios=[0.18, 0.28, 0.16, 0.38]
)
story.append(store_table)
story.append(Paragraph('表 6：Pinia Store 职责划分', caption_style))

# ════════════════════════════════════════════════
# Section 8: 构建与打包
# ════════════════════════════════════════════════
story.append(spacer(18))
story.append(add_heading('八、构建与打包', h1_style, 0))
story.append(spacer(6))

story.append(add_heading('8.1 构建配置', h2_style, 1))
story.append(body(
    '构建配置通过 tauri.conf.json 管理。关键配置项包括：externalBin 指向 sidecar 二进制文件路径，'
    'Tauri 自动处理平台后缀（如 opencode-aarch64-apple-darwin、opencode-x86_64-pc-windows-msvc.exe）；'
    'updater 插件配置自动更新端点，支持从远程服务器检测新版本；deep-link 插件注册 opencode:// 协议；'
    'CSP 策略限制 WebView 的网络访问范围，只允许 localhost 和必要的资源加载。'
))

story.append(spacer(8))
story.append(add_heading('8.2 自动更新', h2_style, 1))
story.append(body(
    '集成 Tauri 的 updater 插件，实现自动更新检测。更新策略采用全量更新模式，每次更新下载完整的新版本安装包。'
    '更新端点格式为 https://releases.opencode.dev/tauri/{target}/{arch}/{current_version}，'
    '返回当前平台的最新版本信息和下载链接。应用启动时自动检测更新，也可在设置页面手动检查。'
))

story.append(spacer(8))
story.append(add_heading('8.3 跨平台构建', h2_style, 1))
story.append(body(
    '项目提供 build.sh（Unix）和 build.ps1（Windows）两个构建脚本，自动化完成依赖检查、前端安装、'
    'Sidecar 下载和应用构建。Sidecar 二进制从 OpenCode 官方 Release 页面下载，自动识别当前平台和架构。'
    '构建产物位于 src-tauri/target/release/bundle/ 目录，包含 macOS 的 .dmg、Windows 的 .msi 和 '
    'Linux 的 .AppImage 等格式。'
))

# ════════════════════════════════════════════════
# Section 9: 错误处理与安全设计
# ════════════════════════════════════════════════
story.append(spacer(18))
story.append(add_heading('九、错误处理与安全设计', h1_style, 0))
story.append(spacer(6))

story.append(add_heading('9.1 错误处理策略', h2_style, 1))
story.append(spacer(6))

error_table = make_table(
    ['层级', '错误类型', '处理策略'],
    [
        ['服务层', '服务器崩溃', 'Watchdog 自动重启，失败后通知用户'],
        ['桥接层', 'IPC 调用失败', '前端 toast 提示，提供重试选项'],
        ['展示层', 'API 请求失败', '消息区域显示错误，不阻塞 UI'],
        ['网络层', 'SSE 断连', '自动重连（3 秒间隔）'],
    ],
    col_ratios=[0.15, 0.25, 0.60]
)
story.append(error_table)
story.append(Paragraph('表 7：错误处理策略', caption_style))

story.append(spacer(8))
story.append(add_heading('9.2 安全设计', h2_style, 1))
story.append(body(
    'API Key 通过 Tauri 的安全存储 API 加密保存，前端不直接持有 API Key，通过 Rust 侧代理请求。'
    '导出会话时可选是否包含敏感信息。CSP 策略严格限制 WebView 的网络访问范围，'
    '只允许 self、localhost 和必要的资源加载。bash 工具默认权限为 Ask，需要用户显式确认；'
    'delete_file 工具默认权限为 Deny，防止 Agent 误删文件。确认对话框显示完整命令内容，'
    '防止注入攻击。'
))

# ════════════════════════════════════════════════
# Section 10: 未来演进
# ════════════════════════════════════════════════
story.append(spacer(18))
story.append(add_heading('十、未来演进路径', h1_style, 0))
story.append(spacer(6))

story.append(body(
    '架构设计充分考虑了未来演进的可能性。当前 Phase 1 采用纯 Sidecar 模式，保证功能完整性和快速交付。'
    'Phase 2 计划引入混合模式，在 Rust 侧添加缓存层、文件索引和端口管理等模块，减少对 Sidecar 的依赖。'
    'Phase 3 目标是实现原生模式，用 Rust 重写 Agent 编排、工具调用等核心模块，Sidecar 降级为备选方案。'
    '这种渐进式演进策略确保每个阶段都有可交付的成果，同时为长期优化提供清晰的方向。'
))

story.append(spacer(8))
story.append(spacer(6))

evolution_table = make_table(
    ['阶段', '架构', 'Rust 模块', 'Sidecar 依赖'],
    [
        ['Phase 1 (当前)', '纯 Sidecar', 'Server Manager + Native APIs', '100%'],
        ['Phase 2 (计划)', '混合模式', '缓存层 + 文件索引 + 端口管理', '70%'],
        ['Phase 3 (远期)', '原生模式', 'Agent 编排 + 工具调用 + LSP', '20% (备选)'],
    ],
    col_ratios=[0.18, 0.18, 0.38, 0.26]
)
story.append(evolution_table)
story.append(Paragraph('表 8：架构演进路径', caption_style))

# ── Build ──
doc.multiBuild(story)

print(f'PDF generated: {OUTPUT_PDF}')
