# -*- coding: utf-8 -*-
"""补丁 2：编辑页置顶方法 + 文案资源。"""
import io, os, sys

ROOT = r"C:\Users\刘旺\Doubao\chats\2026-12-06\new-chat\MiNote-Project\src\app\src\main"
J = os.path.join(ROOT, "java", "net", "micode", "notes")
R = os.path.join(ROOT, "res")

METHODS = '''
    /**
     * 从数据库读取当前便签的置顶标记。
     *
     * 只投影 pinned 一列，避免为了一个布尔值把整条便签（含 snippet）重新读一遍。
     */
    private void refreshPinnedState() {
        if (mWorkingNote == null || mWorkingNote.getNoteId() <= 0) {
            return;
        }
        Cursor cursor = null;
        try {
            cursor = getContentResolver().query(
                    ContentUris.withAppendedId(Notes.CONTENT_NOTE_URI, mWorkingNote.getNoteId()),
                    PINNED_PROJECTION, null, null, null);
            mPinned = cursor != null && cursor.moveToFirst() && cursor.getInt(0) == 1;
        } finally {
            if (cursor != null) {
                cursor.close();
            }
        }
    }

    /**
     * 切换置顶状态并立即写入数据库。
     *
     * 这里刻意不调用 saveNote()：置顶不是便签内容的一部分，
     * 走完整保存流程会顺带刷新 snippet 与 widget，属于无谓开销。
     * 写库后调用 invalidateOptionsMenu()，让菜单标题在下一次展开时立即刷新。
     */
    private void togglePin() {
        if (mWorkingNote == null || mWorkingNote.getNoteId() <= 0) {
            return;
        }
        mPinned = !mPinned;
        ContentValues values = new ContentValues();
        values.put(Notes.NoteColumns.PINNED, mPinned ? 1 : 0);
        getContentResolver().update(
                ContentUris.withAppendedId(Notes.CONTENT_NOTE_URI, mWorkingNote.getNoteId()),
                values, null, null);
        Toast.makeText(this, mPinned ? R.string.pin_toast_pinned : R.string.pin_toast_unpinned,
                Toast.LENGTH_SHORT).show();
        invalidateOptionsMenu();
    }
'''


def patch(path, pairs):
    with io.open(path, encoding="utf-8") as f:
        s = f.read()
    for old, new in pairs:
        n = s.count(old)
        if n != 1:
            print("!! %d 次：%s | %r" % (n, os.path.basename(path), old[:50]))
            sys.exit(1)
        s = s.replace(old, new)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok:", os.path.basename(path))


# 1) 编辑页：静态投影常量 + 两个方法（插在类末尾）
act = os.path.join(J, "ui", "NoteEditActivity.java")
patch(act, [(
    "    private boolean mPinned;",
    "    private boolean mPinned;\n"
    "\n"
    "    private static final String[] PINNED_PROJECTION = new String[] {\n"
    "            Notes.NoteColumns.PINNED\n"
    "    };"
)])

with io.open(act, encoding="utf-8") as f:
    s = f.read().rstrip()
if not s.endswith("}"):
    print("!! 文件结尾不是类结束括号")
    sys.exit(1)
s = s[:-1].rstrip("\n") + "\n" + METHODS + "}\n"
with io.open(act, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
print("methods appended")

# 2) 文案
strs = os.path.join(R, "values", "strings.xml")
with io.open(strs, encoding="utf-8") as f:
    s = f.read()
add = '''    <string name="menu_pin">置顶便签</string>
    <string name="menu_unpin">取消置顶</string>
    <string name="pin_toast_pinned">已置顶，将显示在列表最前</string>
    <string name="pin_toast_unpinned">已取消置顶</string>
</resources>'''
if "menu_pin" in s:
    print("strings 已存在，跳过")
else:
    s = s.replace("</resources>", add)
    with io.open(strs, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok: strings.xml")

# 3) 检查 import
need = ["android.content.ContentUris", "android.content.ContentValues", "android.database.Cursor",
        "android.widget.Toast", "net.micode.notes.data.Notes"]
with io.open(act, encoding="utf-8") as f:
    s = f.read()
missing = [i for i in need if ("import %s;" % i) not in s]
if missing:
    lines = ["import %s;" % i for i in missing]
    s = s.replace("import ", "\n".join(lines) + "\nimport ", 1)
    with io.open(act, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
print("补 import:", missing)
