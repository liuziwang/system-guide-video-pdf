---
name: system-guide-video-pdf
description: Automatically generates narrated demo videos and screenshot-based PDF user guides for any target web system. Use when the user wants to create system tutorials, training videos, user manuals, onboarding guides, or documentation that combines screenshots with voice narration. Triggers include mentions of "演示视频", "使用指南", "PDF", "配音", "录屏", "系统教程", "截图", "narration", "demo video", or "user guide".
---

# 系统自动化演示视频 + PDF 使用指南生成

## 目标

为任意目标 Web 系统同时生成两份交付物：

1. **带 AI 语音讲解的使用说明视频**（OBS 录屏 + edge-tts 配音 + ffmpeg 合成）
2. **带截图的详细使用指南 PDF**（浏览器自动截图 + fpdf2 生成）

## 触发条件

当用户提到以下任一需求时使用本 skill：

- 生成系统演示/讲解/培训视频
- 制作带截图的使用指南/操作手册
- 为系统添加 AI 配音/旁白
- 自动生成 PDF 文档/用户手册
- 录制系统操作视频教程

## 输入信息收集

开始前必须确认以下信息（按优先级）：

| 信息项 | 说明 | 是否必填 |
|--------|------|----------|
| 系统名称 | 用于 PDF 封面和视频标题 | 是 |
| 系统访问地址 | 如 `http://192.168.3.87:5173/` | 是 |
| 登录凭据 | 账号/密码，用于浏览器自动化 | 是 |
| 需要展示的页面清单 | URL 路径 + 功能说明 | 否（可自动探索） |
| 目标系统类型 | Vue/React/Angular/普通后台 | 否 |
| 输出目录 | 默认 `./docs/` | 否 |
| 配音音色 | 默认 `zh-CN-XiaoxiaoNeural` | 否 |
| 视频分辨率 | 默认 1920x1080 | 否 |

## 前置检查与人工介入提示

执行本 skill 前，agent 必须主动检查以下事项。如果检查不通过，应明确向用户说明并请求人工介入，**不要静默跳过或假设可用**：

| 检查项 | 正常状态 | 异常处理 |
|--------|----------|----------|
| 系统访问地址可访问 | 浏览器能打开登录页 | 提示用户确认地址、网络或系统是否启动 |
| 登录凭据有效 | 能成功登录系统 | 提示用户重新提供账号/密码，或确认是否有演示账号 |
| Python 3.10+ 已安装 | `python --version` 正常输出 | 提示用户安装 Python，或提供可用解释器路径 |
| edge-tts 已安装 | `python -m edge_tts --help` 正常 | 提示运行 `pip install edge-tts` |
| fpdf2 已安装 | `python -c "import fpdf"` 正常 | 提示运行 `pip install fpdf2` |
| ffmpeg 已安装 | `ffmpeg -version` 正常输出 | 提示用户下载安装 ffmpeg 并加入 PATH |
| OBS Studio 已安装 | 能找到 `obs64.exe` | 提示用户安装 OBS，或改用 Browser Agent 录屏方案 |
| 中文字体存在 | 系统存在 msyh/simhei/simsun 字体 | 提示用户通过 `--font` 指定中文字体路径 |

**需要人工介入时的标准话术示例：**

> 检测到当前环境未安装 ffmpeg，无法合成最终视频。请前往 https://ffmpeg.org/download.html 下载安装，并将 bin 目录添加到系统 PATH，然后重新执行。

> 系统登录失败，账号或密码可能不正确。请确认是否使用演示账号，或提供新的登录凭据。

## 默认工具链

- **OBS Studio**：屏幕录制
- **edge-tts**：AI 语音合成
- **ffmpeg**：音视频合成
- **fpdf2**：PDF 生成
- **Browser Agent / Playwright**：浏览器自动化截图与演示
- **Python 3.10+**：脚本运行环境

## 执行流程

### Phase 1: 环境检查与依赖安装

1. 检查 Python 环境是否可用
2. 安装依赖：`fpdf2`, `edge-tts`, `playwright`
3. 检查 OBS 和 ffmpeg 是否已安装
4. 创建输出目录结构：

```
guide_output/
├── 01_screenshots/              # 页面截图（按序号命名）
├── 02_narration/
│   ├── scripts/                 # 旁白文案
│   └── audio/                   # AI 配音片段
├── 03_video/
│   ├── obs_recording.mkv        # OBS 原始录屏
│   ├── narration_full.mp3       # 完整配音音轨
│   └── system_user_guide.mp4    # 最终合成视频
├── 04_pdf/
│   ├── generate_guide.py        # PDF 生成脚本
│   └── system_user_guide.pdf    # 最终 PDF
└── 05_assets/                   # 字体、Logo、片头片尾等公共资源
```

**文件夹管理规范：**

- 所有素材按阶段分目录存放，禁止散落在项目根目录
- 截图统一按 `{序号}_{页面名称}.png` 命名，方便排序和引用
- 配音片段按 `{序号}_{页面名称}.mp3` 命名，与截图一一对应
- 最终交付物（PDF + MP4）单独放在 `04_pdf/` 和 `03_video/` 根目录，方便查找
- 每次重新生成时，先备份旧版本或在目录名中加入时间戳（如 `guide_output_20260702/`）

### Phase 2: 探索系统页面

如果用户未提供页面清单：

1. 使用 Browser Agent 登录系统
2. 遍历主导航菜单，记录每个页面的 URL 和标题
3. 生成页面清单表格供用户确认

如果用户已提供页面清单，直接进入 Phase 3。

### Phase 3: 编写旁白文案

为每个页面编写 2-4 句中文旁白：

- 第一句：说明当前页面名称和作用
- 第二句：介绍核心操作区域
- 第三句：说明典型操作步骤
- 第四句（可选）：注意事项或业务价值

旁白要求：
- 口语化，避免技术术语堆砌
- 每段控制在 15-25 秒
- 使用系统真实菜单名称和按钮名称

### Phase 4: 浏览器自动截图

1. 使用 Browser Agent 按页面清单依次访问
2. 等待页面完全加载（至少 2 秒）
3. 对需要交互的元素（下拉菜单、弹窗、Tab 切换）先执行操作再截图
4. 截图保存为 `docs/guide_screenshots/{序号}_{页面名称}.png`

### Phase 5: 合成 AI 配音

1. 将旁白文案分段保存
2. 使用 edge-tts 为每段生成 MP3：

```bash
python -m edge_tts --voice zh-CN-XiaoxiaoNeural --text "旁白文本" --write-media audio.mp3
```

3. 用 ffmpeg 拼接所有音频为完整音轨：

```bash
ffmpeg -f concat -i audio_list.txt -acodec libmp3lame -y narration_full.mp3
```

### Phase 6: OBS 自动录屏

1. 配置 OBS 场景（如未配置）：
   - 来源：显示器捕获
   - 输出路径：`docs/guide_video/`
   - 格式：mkv
   - 分辨率：1920x1080
2. 启动 OBS 录制：`obs64.exe --startrecording --minimize-to-tray`
3. 使用 Browser Agent 按旁白节奏逐页浏览
4. 每个页面停留时间 = 对应配音片段时长 + 1 秒缓冲
5. 停止录制：`obs64.exe --stoprecording`

### Phase 7: 合成最终视频

```bash
ffmpeg -i obs_recording.mkv -i narration_full.mp3 -c:v libx264 -c:a aac -shortest -y system_user_guide.mp4
```

### Phase 8: 生成 PDF 使用指南

PDF 结构：

1. **封面页**：系统名称、版本号、生成日期
2. **目录页**：功能模块索引
3. **逐模块章节**：
   - 功能概述
   - 页面截图
   - 操作步骤（1/2/3 编号）
   - 注意事项
4. **附录**：常见问题、快捷键、联系方式

使用 `fpdf2` 生成 PDF，确保：
- 截图自适应页面宽度
- 中文字体使用支持中文的 TTF（如微软雅黑或 Noto Sans CJK）
- 每页布局清晰，避免截图被截断

### Phase 9: 交付与验证

1. 检查最终文件是否生成
2. 播放视频确认音画同步
3. 打开 PDF 检查截图和排版
4. 向用户汇报输出文件路径

## 通用脚本模板

### 旁白与语音合成脚本

```python
# narration_script.py
import os
import subprocess

pages = [
    {"name": "登录页", "text": "欢迎使用{system_name}。请输入账号密码，点击登录按钮进入系统。"},
    # 更多页面...
]

os.makedirs("docs/narration_audio", exist_ok=True)

for i, page in enumerate(pages, 1):
    audio_path = f"docs/narration_audio/{i:02d}_{page['name']}.mp3"
    subprocess.run([
        "python", "-m", "edge_tts",
        "--voice", "zh-CN-XiaoxiaoNeural",
        "--text", page["text"],
        "--write-media", audio_path
    ], check=True)
```

### PDF 生成脚本框架

```python
# generate_guide.py
from fpdf import FPDF

class GuidePDF(FPDF):
    def header(self):
        self.set_font("MicrosoftYaHei", "", 10)
        self.cell(0, 10, f"{system_name} 使用指南", align="C")
        self.ln(10)

    def chapter(self, title, screenshot, steps):
        self.add_page()
        self.set_font("MicrosoftYaHei", "B", 14)
        self.cell(0, 10, title)
        self.ln(12)
        self.image(screenshot, w=180)
        self.ln(10)
        self.set_font("MicrosoftYaHei", "", 11)
        for i, step in enumerate(steps, 1):
            self.multi_cell(0, 8, f"{i}. {step}")
```

## 注意事项

- 截图前确保页面完全加载，必要时增加等待时间
- 弹窗、下拉菜单等需要先交互再截图
- OBS 录屏分辨率固定为 1920x1080
- 配音语速适中，每段旁白控制在 25 秒以内
- PDF 中文字体必须提前准备好 TTF 文件
- 如果系统有敏感数据，提前准备演示账号或脱敏数据

## 输出物

完成后的交付物：

- `guide_output/04_pdf/system_user_guide.pdf` — 带截图的详细使用指南
- `guide_output/03_video/system_user_guide.mp4` — 带 AI 配音的讲解视频
- `guide_output/01_screenshots/*.png` — 原始截图
- `guide_output/02_narration/audio/*.mp3` — 配音片段

## 进阶用法

- 为不同角色生成不同版本：管理员版、操作员版、领导看板版
- 添加多语言配音：切换 edge-tts voice 参数生成英文/其他语言版本
- 自动生成章节字幕：使用 ffmpeg 或剪映自动识别字幕并叠加
