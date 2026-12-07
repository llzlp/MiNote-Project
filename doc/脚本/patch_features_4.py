# -*- coding: utf-8 -*-
"""补丁 5：便签复制 + 导出 HTML。"""
import io, os, sys

M = r"C:\Users\刘旺\Doubao\chats\2026-12-06\new-chat\MiNote-Project\src\app\src\main"
J = os.path.join(M, "java", "net", "micode", "notes")


def patch(path, pairs):
    with io.open(path, encoding="utf-8") as f:
        s = f.read()
    for old, new in pairs:
        n = s.count(old)
        if n != 1:
            print("!! %d 次 %s | %r" % (n, os.path.basename(path), old[:50]))
            sys.exit(1)
        s = s.replace(old, new)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok:", os.path.basename(path))


# ---------- 1. BackupUtils：导出 HTML ----------
HTML = '''
    /**
     * 把一条便签导出为 HTML 文件，返回文件绝对路径；失败返回 null。
     *
     * 与 Markdown 导出共用同一套目录约定（应用专属外部目录），
     * 但 HTML 面向“直接双击在浏览器里看”的场景，因此带上了内联样式，
     * 不依赖任何外部 css 文件，单独拷走也能正常显示。
     */
    public static String exportNoteAsHtml(Context context, String content) {
        if (TextUtils.isEmpty(content)) {
            return null;
        }
        File dir = new File(context.getExternalFilesDir(null), "export");
        if (!dir.exists() && !dir.mkdirs()) {
            Log.e(TAG, "create html dir failed");
            return null;
        }
        String stamp = (String) DateFormat.format("yyyyMMdd_HHmmss", System.currentTimeMillis());
        File file = new File(dir, "note_" + stamp + ".html");
        PrintStream out = null;
        try {
            out = new PrintStream(new FileOutputStream(file), true, "UTF-8");
            out.println(buildHtml(content, stamp));
            return file.getAbsolutePath();
        } catch (Exception e) {
            Log.e(TAG, "export html failed", e);
            return null;
        } finally {
            if (out != null) {
                out.close();
            }
        }
    }

    /**
     * 由便签正文拼出完整的 HTML 文档。
     *
     * 正文先做转义再拼标签：便签里出现 &amp;、&lt; 这类字符时如果不转义，
     * 浏览器会把它们当成标签解析，轻则显示错乱，重则把后续内容吞掉。
     */
    private static String buildHtml(String content, String stamp) {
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
        sb.append("<!DOCTYPE html>\\n<html lang=\\"zh-CN\\">\\n<head>\\n<meta charset=\\"utf-8\\">\\n");
        sb.append("<meta name=\\"viewport\\" content=\\"width=device-width, initial-scale=1\\">\\n");
        sb.append("<title>").append(escapeHtml(title)).append("</title>\\n");
        sb.append("<style>body{max-width:720px;margin:40px auto;padding:0 20px;");
        sb.append("font-family:-apple-system,\\"PingFang SC\\",\\"Microsoft YaHei\\",sans-serif;");
        sb.append("line-height:1.8;color:#222}h1{font-size:26px}.");
        sb.append("meta{color:#888;font-size:13px;border-bottom:1px solid #eee;padding-bottom:12px}");
        sb.append("li{margin:4px 0}</style>\\n</head>\\n<body>\\n");
        sb.append("<h1>").append(escapeHtml(title)).append("</h1>\\n");
        sb.append("<p class=\\"meta\\">导出时间：").append(stamp)
          .append("　来源：小米便签 MiNote（维护版）</p>\\n");
        boolean inList = false;
        for (String line : lines) {
            String trimmed = line.trim();
            if (trimmed.startsWith("[] ") || trimmed.startsWith("[x] ")
                    || trimmed.startsWith("[X] ")) {
                if (!inList) {
                    sb.append("<ul>\\n");
                    inList = true;
                }
                boolean done = !trimmed.startsWith("[] ");
                sb.append("<li>").append(done ? "☑ " : "☐ ")
                  .append(escapeHtml(trimmed.substring(done ? 4 : 3))).append("</li>\\n");
            } else {
                if (inList) {
                    sb.append("</ul>\\n");
                    inList = false;
                }
                if (trimmed.length() > 0) {
                    sb.append("<p>").append(escapeHtml(trimmed)).append("</p>\\n");
                }
            }
        }
        if (inList) {
            sb.append("</ul>\\n");
        }
        sb.append("</body>\\n</html>\\n");
        return sb.toString();
    }

    /**
     * HTML 转义。只处理会引起标签/实体歧义的四个字符，其余字符原样输出。
     */
    private static String escapeHtml(String text) {
        if (text == null) {
            return "";
        }
        return text.replace("&", "&amp;").replace("<", "&lt;")
                .replace(">", "&gt;").replace("\\"", "&quot;");
    }
'''

bk = os.path.join(J, "tool", "BackupUtils.java")
with io.open(bk, encoding="utf-8") as f:
    s = f.read().rstrip()
s = s[:-1].rstrip("\n") + "\n" + HTML + "}\n"
with io.open(bk, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
print("ok: BackupUtils HTML")

# ---------- 2. 编辑页：两个菜单项 + 两个方法 ----------
patch(os.path.join(M, "res", "menu", "note_edit.xml"), [(
    '    <item\n        android:id="@+id/menu_export_md"\n        android:title="@string/menu_export_md" />',
    '    <item\n        android:id="@+id/menu_export_md"\n        android:title="@string/menu_export_md" />\n'
    '\n'
    '    <item\n        android:id="@+id/menu_export_html"\n        android:title="@string/menu_export_html" />\n'
    '\n'
    '    <item\n        android:id="@+id/menu_duplicate"\n        android:title="@string/menu_duplicate" />'
)])

METHODS = '''
    /**
     * 复制当前便签：新建一条内容相同、同属一个文件夹的便签。
     *
     * 之所以分两次插入（先 note 表、再 data 表），是因为表结构本身就是主从关系：
     * note 表存摘要与元信息，data 表存正文。插入 note 后立刻用返回的 Uri 拿到新 id，
     * 再据此写 data，这样 snippet 触发器才能把正文摘要回填到列表。
     * 复制完成后留在原便签，不跳转，避免用户误以为“编辑的是副本”。
     */
    private void duplicateNote() {
        getWorkingText();
        String content = mWorkingNote.getContent();
        if (content == null) {
            content = "";
        }
        String snippet = content.replace("\\n", " ").trim();
        if (snippet.length() > 20) {
            snippet = snippet.substring(0, 20);
        }
        ContentValues noteValues = new ContentValues();
        noteValues.put(Notes.NoteColumns.PARENT_ID, mWorkingNote.getFolderId());
        noteValues.put(Notes.NoteColumns.TYPE, Notes.TYPE_NOTE);
        noteValues.put(Notes.NoteColumns.SNIPPET, snippet);
        noteValues.put(Notes.NoteColumns.BG_COLOR_ID, mWorkingNote.getBgColorId());
        Uri noteUri = getContentResolver().insert(Notes.CONTENT_NOTE_URI, noteValues);
        if (noteUri == null) {
            Toast.makeText(this, R.string.duplicate_failed, Toast.LENGTH_SHORT).show();
            return;
        }
        long newId = ContentUris.parseId(noteUri);
        ContentValues dataValues = new ContentValues();
        dataValues.put(Notes.DataColumns.NOTE_ID, newId);
        dataValues.put(Notes.DataColumns.MIME_TYPE, Notes.TextNote.CONTENT_ITEM_TYPE);
        dataValues.put(Notes.DataColumns.CONTENT, content);
        getContentResolver().insert(Notes.CONTENT_DATA_URI, dataValues);
        Toast.makeText(this, R.string.duplicate_success, Toast.LENGTH_SHORT).show();
    }

    /**
     * 把当前便签导出为 HTML 文件，便于直接在浏览器里打开或发给别人看。
     */
    private void exportHtml() {
        getWorkingText();
        String path = BackupUtils.exportNoteAsHtml(this, mWorkingNote.getContent());
        if (path == null) {
            Toast.makeText(this, R.string.export_html_failed, Toast.LENGTH_SHORT).show();
        } else {
            Toast.makeText(this, getString(R.string.export_html_success, path),
                    Toast.LENGTH_LONG).show();
        }
    }
'''

patch(os.path.join(J, "ui", "NoteEditActivity.java"), [(
    "        } else if (itemId == R.id.menu_export_md) {\n            exportMarkdown();",
    "        } else if (itemId == R.id.menu_export_md) {\n            exportMarkdown();\n"
    "        } else if (itemId == R.id.menu_export_html) {\n            exportHtml();\n"
    "        } else if (itemId == R.id.menu_duplicate) {\n            duplicateNote();"
)])

act = os.path.join(J, "ui", "NoteEditActivity.java")
with io.open(act, encoding="utf-8") as f:
    s = f.read().rstrip()
s = s[:-1].rstrip("\n") + "\n" + METHODS + "}\n"
with io.open(act, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
print("ok: NoteEditActivity 方法")

with io.open(act, encoding="utf-8") as f:
    s = f.read()
for imp in ["android.net.Uri"]:
    if ("import %s;" % imp) not in s:
        s = s.replace("import ", "import %s;\nimport " % imp, 1)
with io.open(act, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)

# ---------- 3. 文案 ----------
strs = os.path.join(M, "res", "values", "strings.xml")
with io.open(strs, encoding="utf-8") as f:
    s = f.read()
if "menu_duplicate" not in s:
    s = s.replace("</resources>",
                  '    <string name="menu_export_html">导出为 HTML</string>\n'
                  '    <string name="menu_duplicate">复制便签</string>\n'
                  '    <string name="duplicate_success">已复制一份新便签</string>\n'
                  '    <string name="duplicate_failed">复制失败</string>\n'
                  '    <string name="export_html_success">已导出到：%1$s</string>\n'
                  '    <string name="export_html_failed">导出失败，请检查存储空间</string>\n'
                  "</resources>")
    with io.open(strs, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok: strings.xml")
print("done")
