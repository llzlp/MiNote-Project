# -*- coding: utf-8 -*-
"""
小米便签代码度量脚本（替代 SonarQube 的"规模 / 注释 / 复杂度 / 重复"四项指标）。

用法：python code_metrics.py
输出：doc/03-标注成果/代码度量数据.json 与 同目录的 代码度量报告.md
"""
import json
import os
import re
import hashlib
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(BASE, "..", ".."))
JAVA_ROOT = os.path.join(PROJ, "src", "app", "src", "main", "java", "net", "micode", "notes")
LINT_XML = os.path.join(PROJ, "src", "app", "build", "reports", "lint-results-debug.xml")
OUT_DIR = os.path.join(PROJ, "doc", "03-标注成果")

METHOD_RE = re.compile(
    r"^\s*(?:public|protected|private|static|final|abstract|synchronized|native|\s)*"
    r"[\w<>\[\],\.\s]+\s+(\w+)\s*\([^;]*\)\s*(?:throws\s+[\w,\s\.]+)?\{"
)
BRANCH_RE = re.compile(r"\b(if|for|while|case|catch)\b|&&|\|\||\?")


def analyze_file(path):
    with open(path, encoding="utf-8", errors="ignore") as f:
        lines = f.read().split("\n")
    total = len(lines)
    blank = sum(1 for l in lines if not l.strip())
    comment = 0
    in_block = False
    for l in lines:
        s = l.strip()
        if in_block:
            comment += 1
            if "*/" in s:
                in_block = False
            continue
        if s.startswith("/*"):
            comment += 1
            if "*/" not in s:
                in_block = True
        elif s.startswith("//") or s.startswith("*"):
            comment += 1
    code = total - blank - comment

    # 方法长度与圈复杂度粗估
    methods = []
    cur = None
    depth = 0
    for i, l in enumerate(lines):
        if cur is None:
            m = METHOD_RE.match(l)
            if m and "class " not in l and "interface " not in l:
                cur = {"name": m.group(1), "start": i + 1, "len": 0, "cc": 1}
                depth = l.count("{") - l.count("}")
                if depth <= 0:
                    methods.append(cur)
                    cur = None
                continue
        else:
            cur["len"] += 1
            cur["cc"] += len(BRANCH_RE.findall(l))
            depth += l.count("{") - l.count("}")
            if depth <= 0:
                methods.append(cur)
                cur = None
    return {
        "file": os.path.relpath(path, JAVA_ROOT).replace("\\", "/"),
        "total": total,
        "blank": blank,
        "comment": comment,
        "code": code,
        "methods": methods,
    }


def main():
    files = []
    for root, _, names in os.walk(JAVA_ROOT):
        for n in names:
            if n.endswith(".java"):
                files.append(analyze_file(os.path.join(root, n)))

    total_lines = sum(f["total"] for f in files)
    code_lines = sum(f["code"] for f in files)
    comment_lines = sum(f["comment"] for f in files)
    all_methods = [m for f in files for m in f["methods"]]

    # 重复代码：连续 6 个非空代码行做指纹
    fingerprints = defaultdict(list)
    for f in files:
        p = os.path.join(JAVA_ROOT, f["file"])
        with open(p, encoding="utf-8", errors="ignore") as fh:
            rows = [r.strip() for r in fh.read().split("\n")]
        rows = [r for r in rows if r and not r.startswith("//") and not r.startswith("*")]
        for i in range(len(rows) - 5):
            key = hashlib.md5("\n".join(rows[i:i + 6]).encode()).hexdigest()
            fingerprints[key].append((f["file"], i + 1))
    dup_groups = {k: v for k, v in fingerprints.items() if len(v) > 1}
    dup_blocks = sum(len(v) - 1 for v in dup_groups.values())

    # 公开/私有方法比例、超长方法
    long_methods = sorted([m for m in all_methods if m["len"] >= 50],
                          key=lambda x: -x["len"])[:10]
    complex_methods = sorted(all_methods, key=lambda x: -x["cc"])[:10]

    # Lint 结果
    lint = {"total": 0, "by_severity": Counter(), "by_issue": Counter()}
    if os.path.exists(LINT_XML):
        import xml.etree.ElementTree as ET
        tree = ET.parse(LINT_XML)
        for issue in tree.getroot():
            if issue.tag != "issue":
                continue
            lint["total"] += 1
            lint["by_severity"][issue.get("severity", "Unknown")] += 1
            lint["by_issue"][issue.get("id", "Unknown")] += 1

    result = {
        "文件数": len(files),
        "总行数": total_lines,
        "代码行数": code_lines,
        "注释行数": comment_lines,
        "空行数": total_lines - code_lines - comment_lines,
        "注释率": round(comment_lines / code_lines * 100, 1) if code_lines else 0,
        "方法数": len(all_methods),
        "平均方法长度": round(sum(m["len"] for m in all_methods) / len(all_methods), 1) if all_methods else 0,
        "最长方法": max(all_methods, key=lambda x: x["len"]) if all_methods else None,
        "平均圈复杂度": round(sum(m["cc"] for m in all_methods) / len(all_methods), 2) if all_methods else 0,
        "复杂度>10的方法数": sum(1 for m in all_methods if m["cc"] > 10),
        "超长方法(>=50行)数": len([m for m in all_methods if m["len"] >= 50]),
        "重复块数(6行窗口)": dup_blocks,
        "重复组数": len(dup_groups),
        "Lint问题总数": lint["total"],
        "Lint按级别": dict(lint["by_severity"]),
        "Lint按类型Top15": dict(lint["by_issue"].most_common(15)),
        "超长方法Top10": long_methods,
        "高复杂度方法Top10": complex_methods,
        "按文件的规模": sorted(
            [{"文件": f["file"], "总行": f["total"], "代码行": f["code"], "注释行": f["comment"]} for f in files],
            key=lambda x: -x["总行"]),
    }

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "代码度量数据.json"), "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=2)

    lines = ["# 小米便签源码度量结果（工具自动统计）", ""]
    lines.append("| 指标 | 数值 |")
    lines.append("| --- | --- |")
    for k in ["文件数", "总行数", "代码行数", "注释行数", "注释率", "方法数",
              "平均方法长度", "平均圈复杂度", "复杂度>10的方法数", "超长方法(>=50行)数",
              "重复块数(6行窗口)", "Lint问题总数"]:
        lines.append(f"| {k} | {result[k]} |")
    lines.append("")
    lines.append("## Lint 问题按级别")
    lines.append("")
    for k, v in result["Lint按级别"].items():
        lines.append(f"- {k}: {v}")
    lines.append("")
    lines.append("## Lint 问题类型 Top15")
    lines.append("")
    lines.append("| 规则 | 数量 |")
    lines.append("| --- | --- |")
    for k, v in result["Lint按类型Top15"].items():
        lines.append(f"| {k} | {v} |")
    lines.append("")
    lines.append("## 超长方法 Top10")
    lines.append("")
    lines.append("| 方法 | 起始行 | 行数 |")
    lines.append("| --- | --- | --- |")
    for m in long_methods:
        lines.append(f"| {m['name']} | {m['start']} | {m['len']} |")
    with open(os.path.join(OUT_DIR, "代码度量报告.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print("OK")


if __name__ == "__main__":
    main()
