#!/usr/bin/env python3
"""
通用旁白生成脚本：为系统每个页面生成 AI 配音音频片段。
用法：
    python generate_narration.py --config pages.json --output docs/narration_audio
"""

import argparse
import json
import os
import subprocess
import sys


def check_edge_tts():
    """检查 edge-tts 是否已安装，未安装则给出明确提示并退出。"""
    try:
        subprocess.run(
            [sys.executable, "-m", "edge_tts", "--help"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("[ERROR] 未检测到 edge-tts，无法生成 AI 配音。")
        print("[HINT] 请运行以下命令安装：")
        print(f"    {sys.executable} -m pip install edge-tts")
        print("如果已安装，请确认 Python 环境正确。")
        sys.exit(1)


def generate_audio(text, output_path, voice="zh-CN-XiaoxiaoNeural", rate="-10%"):
    """使用 edge-tts 生成单段音频。"""
    cmd = [
        sys.executable, "-m", "edge_tts",
        "--voice", voice,
        "--rate", rate,
        "--text", text,
        "--write-media", output_path,
    ]
    subprocess.run(cmd, check=True)
    print(f"[OK] {output_path}")


def main():
    check_edge_tts()

    parser = argparse.ArgumentParser(description="生成系统演示旁白音频")
    parser.add_argument("--config", required=True, help="页面配置 JSON 文件路径")
    parser.add_argument("--output", default="guide_output/02_narration/audio", help="音频输出目录")
    parser.add_argument("--voice", default="zh-CN-XiaoxiaoNeural", help="edge-tts 音色")
    parser.add_argument("--rate", default="-10%", help="语速调整，如 -10% 或 +0%")
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 支持两种配置格式：直接是页面列表，或包含 pages 字段的对象
    pages = data if isinstance(data, list) else data.get("pages", [])
    if not pages:
        print("[ERROR] 配置文件中没有找到页面列表。")
        sys.exit(1)

    os.makedirs(args.output, exist_ok=True)

    for i, page in enumerate(pages, start=1):
        name = page["name"]
        text = page["narration"]
        safe_name = name.replace("/", "_").replace("\\", "_")
        output_path = os.path.join(args.output, f"{i:02d}_{safe_name}.mp3")
        generate_audio(text, output_path, args.voice, args.rate)

    print(f"\n全部完成，共生成 {len(pages)} 段音频，输出目录：{args.output}")


if __name__ == "__main__":
    main()
