# -*- coding: utf-8 -*-
"""补丁 3：列表显示字数 + 导出 Markdown。"""
import io, os, sys

M = r"C:\Users\刘旺\Doubao\chats\2026-12-06\new-chat\MiNote-Project\src\app\src\main"
J = os.path.join(M, "java", "net", "micode", "notes")


def patch(path, pairs):
    with io.open(path, encoding="utf-8") as f:
        s = f.read()
    for old, new in pairs:
        n = s.count(old)
        if n != 1:
            print("!! %d 次 %s | %r" % (n, os.path.basename(path), old[:60]))
            sys.exit(1)
        s = s.replace(old, new)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok:", os.path.basename(path))


CNT = '''
    /**
     * 统计便签摘要中的有效字数（忽略空白字符）。
     *
     * 列表只拿到 snippet，拿不到完整正文，所以在列表上用摘要字数作为篇幅提示，
     * 与编辑页的精确统计口径保持一致：空格、换行、制表符都不计数。
     */
    private static int countWords(String text) {
        if (text == null) {
            return 0;
        }
        int count = 0;
        for (int i = 0; i < text.length(); i++) {
            if (!Character.isWhitespace(text.charAt(i))) {
                count++;
            }
        }
        return count;
    }
'''

# ---------- 1. 列表时间后追加字数 ----------
item = os.path.join(J, "ui", "NotesListItem.java")
patch(item, [(
    "        mTime.setText(DateUtils.getRelativeTimeSpanString(data.getModifiedDate()));",
    "        mTime.setText(DateUtils.getRelativeTimeSpanString(data.getModifiedDate()));\n"
    "        // 维护新增：普通便签在时间前追加字数，便于快速判断篇幅；\n"
    "        // 文件夹与通话记录便签没有正文字数概念，保持原样。\n"
    "        if (data.getType() == Notes.TYPE_NOTE && !data.isCallRecord()) {\n"
    "            int wordCount = countWords(data.getSnippet());\n"
    "            if (wordCount > 0) {\n"
    "                mTime.setText(context.getString(R.string.list_time_with_count,\n"
    "                        DateUtils.getRelativeTimeSpanString(data.getModifiedDate()), wordCount));\n"
    "            }\n"
    "        }"
)])

with io.open(item, encoding="utf-8") as f:
    s = f.read().rstrip()
if not s.endswith("}"):
    sys.exit("!! NotesListItem 结尾异常")
s = s[:-1].rstrip("\n") + "\n" + CNT + "}\n"
with io.open(item, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
print("ok: NotesListItem 追加 countWords")

with io.open(item, encoding="utf-8") as f:
    s = f.read()
if "import net.micode.notes.data.Notes;" not in s:
    s = s.replace("import ", "import net.micode.notes.data.Notes;\nimport ", 1)
    with io.open(item, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok: 补 Notes import")

# ---------- 2. BackupUtils 增加 Markdown 导出 ----------
MD = '''
    /**
     * 把一条便签导出为 Markdown 文件，返回文件绝对路径；失败返回 null。
     *
     * 维护新增：原项目只能导出为纯文本，粘到博客或文档里要手工加标题和引用块；
     * 这里直接生成带标题、元信息和分隔线的 Markdown，清单项转成 - [ ] / - [x] 语法。
     * 文件写到应用专属外部目录，避免申请存储权限，卸载应用即清理。
     */
    public static String exportNoteAsMarkdown(Context context, String content) {
        if (TextUtils.isEmpty(content)) {
            return null;
        }
        File dir = new File(context.getExternalFilesDir(null), "export");
        if (!dir.exists() && !dir.mkdirs()) {
            Log.e(TAG, "create markdown dir failed");
            return null;
        }
        String stamp = (String) DateFormat.format("yyyyMMdd_HHmmss", System.currentTimeMillis());
        File file = new File(dir, "note_" + stamp + ".md");
        PrintStream out = null;
        try {
            out = new PrintStream(new FileOutputStream(file), true, "UTF-8");
            out.println(buildMarkdown(content, stamp));
            return file.getAbsolutePath();
        } catch (Exception e) {
            Log.e(TAG, "export markdown failed", e);
            return null;
        } finally {
            if (out != null) {
                out.close();
            }
        }
    }

    /**
     * 由便签正文拼出 Markdown 文本。
     *
     * 标题取正文第一段非空文字的前 20 个字符：便签本身没有独立标题字段，
     * 直接截断正文比生成“未命名便签”更符合用户预期。
     */
    private static String buildMarkdown(String content, String stamp) {
        String[] lines = content.split("\\n", -1);
        String title = "未命名便签";
        for (String line : lines) {
            String trimmed = line.trim();
            if (trimmed.length() > 0) {
                title = trimmed.length() > 20 ? trimmed.substring(0, 20) : trimmed;
                break;
            }
        }
        StringBuilder sb = new StringBuilder();
        sb.append("# ").append(title).append("\\n\\n");
        sb.append("> 导出时间：").append(stamp).append("\\n");
        sb.append("> 来源：小米便签 MiNote（维护版）\\n\\n");
        sb.append("---\\n\\n");
        for (String line : lines) {
            if (line.startsWith("[] ")) {
                sb.append("- [ ] ").append(line.substring(3));
            } else if (line.startsWith("[x] ") || line.startsWith("[X] ")) {
                sb.append("- [x] ").append(line.substring(4));
            } else if (line.startsWith("- ")) {
                sb.append(line);
            } else {
                sb.append(line);
            }
            sb.append("\\n");
        }
        return sb.toString();
    }
'''

bk = os.path.join(J, "tool", "BackupUtils.java")
with io.open(bk, encoding="utf-8") as f:
    s = f.read().rstrip()
if not s.endswith("}"):
    sys.exit("!! BackupUtils 结尾异常")
s = s[:-1].rstrip("\n") + "\n" + MD + "}\n"
with io.open(bk, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
print("ok: BackupUtils 追加 Markdown 导出")

# ---------- 3. 编辑页菜单项 ----------
patch(os.path.join(M, "res", "menu", "note_edit.xml"), [(
    '    <item\n        android:id="@+id/menu_pin"\n        android:title="@string/menu_pin" />',
    '    <item\n        android:id="@+id/menu_pin"\n        android:title="@string/menu_pin" />\n'
    '\n'
    '    <item\n        android:id="@+id/menu_export_md"\n        android:title="@string/menu_export_md" />'
)])

EXP = '''
    /**
     * 把当前便签导出为 Markdown 文件。
     *
     * 导出前先 getWorkingText()，保证用户在输入框里尚未失焦的内容也能落进文件，
     * 这是原项目分享功能踩过的坑：直接取 mWorkingNote.getContent() 会丢掉最后一次输入。
     */
    private void exportMarkdown() {
        getWorkingText();
        String path = BackupUtils.exportNoteAsMarkdown(this, mWorkingNote.getContent());
        if (path == null) {
            Toast.makeText(this, R.string.export_md_failed, Toast.LENGTH_SHORT).show();
        } else {
            Toast.makeText(this, getString(R.string.export_md_success, path),
                    Toast.LENGTH_LONG).show();
        }
    }
'''

act = os.path.join(J, "ui", "NoteEditActivity.java")
patch(act, [(
    "        } else if (itemId == R.id.menu_pin) {\n            togglePin();",
    "        } else if (itemId == R.id.menu_pin) {\n            togglePin();\n"
    "        } else if (itemId == R.id.menu_export_md) {\n            exportMarkdown();"
)])

with io.open(act, encoding="utf-8") as f:
    s = f.read().rstrip()
s = s[:-1].rstrip("\n") + "\n" + EXP + "}\n"
with io.open(act, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
print("ok: NoteEditActivity 追加 exportMarkdown")

with io.open(act, encoding="utf-8") as f:
    s = f.read()
if "import net.micode.notes.tool.BackupUtils;" not in s:
    s = s.replace("import ", "import net.micode.notes.tool.BackupUtils;\nimport ", 1)
    with io.open(act, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok: 补 BackupUtils import")

# ---------- 4. 文案 ----------
strs = os.path.join(M, "res", "values", "strings.xml")
with io.open(strs, encoding="utf-8") as f:
    s = f.read()
if "list_time_with_count" not in s:
    s = s.replace("</resources>",
                  '    <string name="list_time_with_count">%1$s · %2$d 字</string>\n'
                  '    <string name="menu_export_md">导出为 Markdown</string>\n'
                  '    <string name="export_md_success">已导出到：%1$s</string>\n'
                  '    <string name="export_md_failed">导出失败，请检查存储空间</string>\n'
                  "</resources>")
    with io.open(strs, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok: strings.xml")
print("done")
