# -*- coding: utf-8 -*-
"""提取两份课程模板 PDF 的正文，便于按模板结构撰写报告。"""
import os
from pypdf import PdfReader

base = os.path.dirname(os.path.abspath(__file__))
dl = os.path.join(base, "..", "模板原件")
for f, name in [("文档模板-开源软件泛读、标注和维护报告.pdf", "阅读标注维护报告模板"),
                ("文档模板-开源软件质量分析报告.pdf", "质量分析报告模板")]:
    r = PdfReader(os.path.join(dl, f))
    print("=" * 20, name, "页数", len(r.pages), "=" * 20)
    for i, p in enumerate(r.pages):
        print(f"--- 第{i+1}页 ---")
        print(p.extract_text() or "")
