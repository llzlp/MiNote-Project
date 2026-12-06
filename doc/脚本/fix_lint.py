# -*- coding: utf-8 -*-
"""Lint 修复：RTL（分两批）/ 图片内容描述 / 排版省略号。每步独立可提交。"""
import io, os, re, sys, glob

M = r"C:\Users\刘旺\Doubao\chats\2026-12-06\new-chat\MiNote-Project\src\app\src\main"
LAYOUT = os.path.join(M, "res", "layout")
STR = os.path.join(M, "res", "values", "strings.xml")
step = sys.argv[1]

RTL = [
    ("android:layout_marginLeft=", "android:layout_marginStart="),
    ("android:layout_marginRight=", "android:layout_marginEnd="),
    ("android:paddingLeft=", "android:paddingStart="),
    ("android:paddingRight=", "android:paddingEnd="),
    ("android:layout_alignParentLeft=", "android:layout_alignParentStart="),
    ("android:layout_alignParentRight=", "android:layout_alignParentEnd="),
    ("android:layout_alignLeft=", "android:layout_alignStart="),
    ("android:layout_alignRight=", "android:layout_alignEnd="),
    ("android:layout_toLeftOf=", "android:layout_toStartOf="),
    ("android:layout_toRightOf=", "android:layout_toEndOf="),
]


def fix_rtl(files):
    changed = 0
    for p in files:
        with io.open(p, encoding="utf-8") as f:
            s = f.read()
        o = s
        for a, b in RTL:
            s = s.replace(a, b)
        s = re.sub(r'(android:gravity="[^"]*)\bleft\b', r"\1start", s)
        s = re.sub(r'(android:gravity="[^"]*)\bright\b', r"\1end", s)
        if s != o:
            with io.open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(s)
            changed += 1
    print("rtl files changed:", changed)


def fix_desc():
    files = sorted(glob.glob(os.path.join(LAYOUT, "*.xml")))
    n = 0
    for p in files:
        with io.open(p, encoding="utf-8") as f:
            s = f.read()
        o = s

        def repl(m):
            tag = m.group(0)
            if "contentDescription" in tag:
                return tag
            return tag[:-2] + '\n        android:contentDescription="@string/image_desc" />' \
                if tag.endswith("/>") else tag
        s = re.sub(r"<ImageView\b[^>]*?/>", repl, s, flags=re.S)
        if s != o:
            with io.open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(s)
            n += 1
    with io.open(STR, encoding="utf-8") as f:
        s = f.read()
    if "image_desc" not in s:
        s = s.replace("</resources>", '    <string name="image_desc">图片</string>\n</resources>')
        with io.open(STR, "w", encoding="utf-8", newline="\n") as f:
            f.write(s)
    print("desc files changed:", n)


def fix_typography():
    with io.open(STR, encoding="utf-8") as f:
        s = f.read()
    o = s
    s = s.replace("...", "…")
    with io.open(STR, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("typography changed:", s != o)


files = sorted(glob.glob(os.path.join(LAYOUT, "*.xml")))
if step == "rtl1":
    fix_rtl(files[: len(files) // 2])
elif step == "rtl2":
    fix_rtl(files[len(files) // 2:])
elif step == "desc":
    fix_desc()
elif step == "typo":
    fix_typography()
else:
    print("用法: rtl1|rtl2|desc|typo")
