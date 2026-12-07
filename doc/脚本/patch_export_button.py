# -*- coding: utf-8 -*-
"""补丁 4：底部状态栏增加“导出 MD”按钮（免菜单键入口）。"""
import io, os, sys

M = r"C:\Users\刘旺\Doubao\chats\2026-12-06\new-chat\MiNote-Project\src\app\src\main"
J = os.path.join(M, "java", "net", "micode", "notes")

# 1) 布局：在 btn_insert_time 之后加一个按钮
lay = os.path.join(M, "res", "layout", "note_edit.xml")
with io.open(lay, encoding="utf-8") as f:
    s = f.read()
old = '''            <TextView
                android:id="@+id/btn_insert_time"'''
i = s.index(old)
j = s.index("</LinearLayout>", i)
btn = '''            <TextView
                android:id="@+id/btn_export_md"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:paddingLeft="10dip"
                android:paddingRight="4dip"
                android:paddingTop="2dip"
                android:paddingBottom="2dip"
                android:text="@string/export_md_short"
                android:textColor="#FF3B6EC6" />
'''
# 关闭顺序：btn 的 </TextView> 之后、</LinearLayout> 之前插入
k = s.index("/>", i) + len("/>")
s = s[:k] + "\n\n" + btn.rstrip("\n") + s[k:]
with io.open(lay, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
print("ok: note_edit.xml")

# 2) 代码：绑定监听 + 点击分支
act = os.path.join(J, "ui", "NoteEditActivity.java")
with io.open(act, encoding="utf-8") as f:
    s = f.read()

a = "        findViewById(R.id.btn_insert_time).setOnClickListener(this);"
if s.count(a) != 1:
    sys.exit("!! btn_insert_time 绑定锚点异常")
s = s.replace(a, a + "\n        findViewById(R.id.btn_export_md).setOnClickListener(this);")

b = "        } else if (id == R.id.btn_insert_time) {\n            insertTimestamp();"
if s.count(b) != 1:
    sys.exit("!! btn_insert_time 分支锚点异常")
s = s.replace(b, b + "\n        } else if (id == R.id.btn_export_md) {\n            exportMarkdown();")

with io.open(act, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
print("ok: NoteEditActivity")

# 3) 文案
strs = os.path.join(M, "res", "values", "strings.xml")
with io.open(strs, encoding="utf-8") as f:
    s = f.read()
if "export_md_short" not in s:
    s = s.replace("</resources>",
                  '    <string name="export_md_short">导出 MD</string>\n</resources>')
    with io.open(strs, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok: strings.xml")
print("done")
