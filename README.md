# system-guide-video-pdf

为任意 Web 系统自动生成 **AI 语音讲解视频** 和 **带截图的 PDF 使用指南**。

## 适用场景

- 系统演示视频 / 培训视频制作
- 用户操作手册 / 使用指南 PDF 生成
- 产品验收交付材料自动化产出
- 新员工入职系统教程

## 交付物

执行完成后会生成以下文件：

```
guide_output/
├── 01_screenshots/              # 系统自动截图
├── 02_narration/audio/          # AI 配音片段
├── 03_video/
│   ├── obs_recording.mkv        # OBS 原始录屏
│   ├── narration_full.mp3       # 完整配音音轨
│   └── system_user_guide.mp4    # 最终讲解视频
├── 04_pdf/
│   └── system_user_guide.pdf    # 最终使用指南 PDF
└── 05_assets/                   # 字体、Logo 等公共资源
```

## 安装与放置

### 1. 安装依赖

```bash
# Python 3.10+
pip install edge-tts fpdf2

# 浏览器自动化（可选，用于自动截图和录屏）
pip install playwright
playwright install chromium

# 视频合成工具
# ffmpeg: https://ffmpeg.org/download.html

# 屏幕录制工具
# OBS Studio: https://obsproject.com/
```

### 2. 放置 Skill

将本目录复制到 Qoder skills 目录：

```
Windows: C:\Users\<用户名>\.qoder\skills\system-guide-video-pdf\
macOS/Linux: ~/.qoder/skills/system-guide-video-pdf/
```

## 快速开始

### 第一步：准备配置文件

复制 `example-config.json` 为 `pages.json`，按目标系统修改：

```json
{
  "system_name": "你的系统名称",
  "version": "V1.0",
  "date": "2026-07-02",
  "base_url": "http://localhost:5173",
  "credentials": {
    "username": "admin",
    "password": "123456"
  },
  "voice": "zh-CN-XiaoxiaoNeural",
  "output_dir": "guide_output",
  "pages": [
    {
      "name": "登录页",
      "path": "/login",
      "narration": "欢迎使用XX系统，请输入账号密码登录。",
      "description": "系统登录入口。",
      "screenshot": "guide_output/01_screenshots/01_登录页.png",
      "steps": ["打开系统", "输入账号密码", "点击登录"],
      "notes": ["首次登录请修改密码"]
    }
  ]
}
```

### 第二步：生成 AI 配音

```bash
python scripts/generate_narration.py --config pages.json
```

### 第三步：生成 PDF 使用指南

```bash
python scripts/generate_pdf.py --config pages.json
```

### 第四步：录制视频并合成

1. 启动 OBS 录制：`obs64.exe --startrecording --minimize-to-tray`
2. 按旁白节奏操作系统并录屏
3. 停止 OBS 录制
4. 用 ffmpeg 合并音视频：

```bash
ffmpeg -i guide_output/03_video/obs_recording.mkv \
       -i guide_output/02_narration/audio/narration_full.mp3 \
       -c:v libx264 -c:a aac -shortest -y \
       guide_output/03_video/system_user_guide.mp4
```

## 目录结构

```
system-guide-video-pdf/
├── SKILL.md                  # Qoder Skill 主文件
├── README.md                 # 本说明文档
├── example-config.json       # 配置文件示例
└── scripts/
    ├── generate_narration.py # 旁白生成脚本
    └── generate_pdf.py       # PDF 生成脚本
```

## 常见问题

**Q: 没有安装 ffmpeg 怎么办？**
A: 前往 https://ffmpeg.org/download.html 下载，解压后将 `bin` 目录添加到系统 PATH。

**Q: 生成 PDF 时报字体错误？**
A: 通过 `--font` 指定中文字体路径：

```bash
python scripts/generate_pdf.py --config pages.json --font C:/Windows/Fonts/msyh.ttc
```

**Q: 配音语速太快或太慢？**
A: 使用 `--rate` 参数调整，例如 `--rate "-20%"` 变慢，`--rate "+10%"` 变快。

**Q: 能否用于非中文系统？**
A: 可以。修改配置文件中的 `voice` 参数，例如英文使用 `en-US-AriaNeural`。

## 许可证

MIT License
