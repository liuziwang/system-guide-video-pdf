#!/usr/bin/env python3
"""
通用 PDF 使用指南生成脚本：根据页面截图和说明生成带截图的 PDF。
用法：
    python generate_pdf.py --config pages.json --output docs/system_user_guide.pdf
"""

import argparse
import datetime
import json
import os
import sys

try:
    from fpdf import FPDF
except ImportError:
    print("[ERROR] 未检测到 fpdf2，无法生成 PDF。")
    print("[HINT] 请运行以下命令安装：")
    print(f"    {sys.executable} -m pip install fpdf2")
    sys.exit(1)


class SystemGuidePDF(FPDF):
    def __init__(self, system_name, font_path=None):
        super().__init__()
        self.system_name = system_name
        self.font_path = font_path or self._find_chinese_font()
        self.add_font("CustomFont", "", self.font_path, uni=True)
        self.add_font("CustomFont", "B", self.font_path, uni=True)

    def _find_chinese_font(self):
        """尝试定位系统中文字体。"""
        candidates = [
            "C:/Windows/Fonts/msyh.ttc",          # 微软雅黑
            "C:/Windows/Fonts/simhei.ttf",        # 黑体
            "C:/Windows/Fonts/simsun.ttc",        # 宋体
        ]
        for path in candidates:
            if os.path.exists(path):
                return path
        print("[ERROR] 未找到中文字体文件，无法生成 PDF。")
        print("[HINT] 请通过 --font 参数指定中文字体路径，例如：")
        print("    python generate_pdf.py --config pages.json --font C:/Windows/Fonts/msyh.ttc")
        print("常用中文字体路径：")
        print("    C:/Windows/Fonts/msyh.ttc  （微软雅黑）")
        print("    C:/Windows/Fonts/simhei.ttf （黑体）")
        print("    C:/Windows/Fonts/simsun.ttc （宋体）")
        sys.exit(1)

    def header(self):
        self.set_font("CustomFont", "", 9)
        self.set_text_color(100, 100, 100)
        self.cell(0, 8, f"{self.system_name} 使用指南", align="C")
        self.ln(8)

    def footer(self):
        self.set_y(-15)
        self.set_font("CustomFont", "", 9)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"第 {self.page_no()} 页", align="C")

    def cover_page(self, version, date):
        self.add_page()
        self.set_font("CustomFont", "B", 24)
        self.set_y(80)
        self.multi_cell(0, 20, self.system_name, align="C")
        self.set_font("CustomFont", "", 14)
        self.cell(0, 12, "使用指南", align="C")
        self.ln(30)
        self.set_font("CustomFont", "", 11)
        self.cell(0, 10, f"版本：{version}", align="C")
        self.ln(8)
        self.cell(0, 10, f"生成日期：{date}", align="C")

    def toc_page(self, pages):
        self.add_page()
        self.set_font("CustomFont", "B", 16)
        self.cell(0, 12, "目录")
        self.ln(12)
        self.set_font("CustomFont", "", 11)
        for i, page in enumerate(pages, start=1):
            self.cell(0, 9, f"{i}. {page['name']}")
            self.ln(8)

    def chapter(self, index, page):
        self.add_page()
        self.set_font("CustomFont", "B", 15)
        self.set_text_color(33, 37, 41)
        self.cell(0, 12, f"{index}. {page['name']}")
        self.ln(12)

        # 功能概述
        self.set_font("CustomFont", "B", 12)
        self.cell(0, 9, "功能概述")
        self.ln(9)
        self.set_font("CustomFont", "", 11)
        self.multi_cell(0, 7, page.get("description", ""))
        self.ln(6)

        # 截图
        screenshot = page.get("screenshot")
        if screenshot and os.path.exists(screenshot):
            self.set_font("CustomFont", "B", 12)
            self.cell(0, 9, "页面截图")
            self.ln(9)
            self.image(screenshot, w=180)
            self.ln(8)

        # 操作步骤
        steps = page.get("steps", [])
        if steps:
            self.set_font("CustomFont", "B", 12)
            self.cell(0, 9, "操作步骤")
            self.ln(9)
            self.set_font("CustomFont", "", 11)
            for i, step in enumerate(steps, start=1):
                self.multi_cell(0, 7, f"{i}. {step}")
            self.ln(4)

        # 注意事项
        notes = page.get("notes", [])
        if notes:
            self.set_font("CustomFont", "B", 12)
            self.set_text_color(200, 80, 60)
            self.cell(0, 9, "注意事项")
            self.ln(9)
            self.set_font("CustomFont", "", 11)
            self.set_text_color(0, 0, 0)
            for note in notes:
                self.multi_cell(0, 7, f"• {note}")


def main():
    parser = argparse.ArgumentParser(description="生成系统使用指南 PDF")
    parser.add_argument("--config", required=True, help="页面配置 JSON 文件路径")
    parser.add_argument("--output", default="guide_output/04_pdf/system_user_guide.pdf", help="PDF 输出路径")
    parser.add_argument("--font", help="中文字体 TTF/TTC 路径")
    parser.add_argument("--version", default="V1.0", help="文档版本号")
    args = parser.parse_args()

    if not os.path.exists(args.config):
        print(f"[ERROR] 配置文件不存在：{args.config}")
        print("[HINT] 请确认配置文件路径正确，或参考 example-config.json 创建配置。")
        sys.exit(1)

    with open(args.config, "r", encoding="utf-8") as f:
        data = json.load(f)

    system_name = data.get("system_name", "目标系统")
    pages = data.get("pages", [])
    if not pages:
        print("[ERROR] 配置文件中没有找到页面列表（pages 字段为空）。")
        sys.exit(1)

    version = args.version
    date = data.get("date") or datetime.datetime.now().strftime("%Y-%m-%d")

    pdf = SystemGuidePDF(system_name, args.font)
    pdf.cover_page(version, date)
    pdf.toc_page(pages)

    for i, page in enumerate(pages, start=1):
        pdf.chapter(i, page)

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    pdf.output(args.output)
    print(f"[OK] PDF 已生成：{args.output}")


if __name__ == "__main__":
    main()
