/*
 * Copyright (c) 2010-2011, The MiCode Open Source Community (www.micode.net)
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *        http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

package net.micode.notes.tool;

import android.content.Context;
import android.database.Cursor;
import android.os.Environment;
import android.text.TextUtils;
import android.text.format.DateFormat;
import android.util.Log;

import net.micode.notes.R;
import net.micode.notes.data.Notes;
import net.micode.notes.data.Notes.DataColumns;
import net.micode.notes.data.Notes.DataConstants;
import net.micode.notes.data.Notes.NoteColumns;

import java.io.File;
import java.io.FileNotFoundException;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.PrintStream;


/**
 * 便签的备份与导出。
 *
 * 职责：把便签内容按文件夹结构导出为文本文件，写入外部存储，并在完成后给出提示。
 *
 * 设计意图：导出过程与界面解耦，采用回调通知进度；对存储不可用、目录创建失败等
 * 异常情况逐层兜底，保证导出失败时不会导致应用崩溃。
 */
public class BackupUtils {
    private static final String TAG = "BackupUtils";
    // Singleton stuff
    private static BackupUtils sInstance;

    public static synchronized BackupUtils getInstance(Context context) {
        if (sInstance == null) {
            sInstance = new BackupUtils(context);
        }
        return sInstance;
    }

    /**
     * Following states are signs to represents backup or restore
     * status
     */
    // Currently, the sdcard is not mounted
    public static final int STATE_SD_CARD_UNMOUONTED           = 0;
    // The backup file not exist
    public static final int STATE_BACKUP_FILE_NOT_EXIST        = 1;
    // The data is not well formated, may be changed by other programs
    public static final int STATE_DATA_DESTROIED               = 2;
    // Some run-time exception which causes restore or backup fails
    public static final int STATE_SYSTEM_ERROR                 = 3;
    // Backup or restore success
    public static final int STATE_SUCCESS                      = 4;

    private TextExport mTextExport;

    private BackupUtils(Context context) {
        mTextExport = new TextExport(context);
    }

    private static boolean externalStorageAvailable() {
        return Environment.MEDIA_MOUNTED.equals(Environment.getExternalStorageState());
    }

    public int exportToText() {
        return mTextExport.exportToText();
    }

    public String getExportedTextFileName() {
        return mTextExport.mFileName;
    }

    public String getExportedTextFileDir() {
        return mTextExport.mFileDirectory;
    }

    private static class TextExport {
        private static final String[] NOTE_PROJECTION = {
                NoteColumns.ID,
                NoteColumns.MODIFIED_DATE,
                NoteColumns.SNIPPET,
                NoteColumns.TYPE
        };

        private static final int NOTE_COLUMN_ID = 0;

        private static final int NOTE_COLUMN_MODIFIED_DATE = 1;

        private static final int NOTE_COLUMN_SNIPPET = 2;

        private static final String[] DATA_PROJECTION = {
                DataColumns.CONTENT,
                DataColumns.MIME_TYPE,
                DataColumns.DATA1,
                DataColumns.DATA2,
                DataColumns.DATA3,
                DataColumns.DATA4,
        };

        private static final int DATA_COLUMN_CONTENT = 0;

        private static final int DATA_COLUMN_MIME_TYPE = 1;

        private static final int DATA_COLUMN_CALL_DATE = 2;

        private static final int DATA_COLUMN_PHONE_NUMBER = 4;

        private final String [] TEXT_FORMAT;
        private static final int FORMAT_FOLDER_NAME          = 0;
        private static final int FORMAT_NOTE_DATE            = 1;
        private static final int FORMAT_NOTE_CONTENT         = 2;

        private Context mContext;
        private String mFileName;
        private String mFileDirectory;

        public TextExport(Context context) {
            TEXT_FORMAT = context.getResources().getStringArray(R.array.format_for_exported_note);
            mContext = context;
            mFileName = "";
            mFileDirectory = "";
        }

        private String getFormat(int id) {
            return TEXT_FORMAT[id];
        }

        /**
         * Export the folder identified by folder id to text
         */
        private void exportFolderToText(String folderId, PrintStream ps) {
            // Query notes belong to this folder
            Cursor notesCursor = mContext.getContentResolver().query(Notes.CONTENT_NOTE_URI,
                    NOTE_PROJECTION, NoteColumns.PARENT_ID + "=?", new String[] {
                        folderId
                    }, null);

            if (notesCursor != null) {
                if (notesCursor.moveToFirst()) {
                    do {
                        // Print note's last modified date
                        ps.println(String.format(getFormat(FORMAT_NOTE_DATE), DateFormat.format(
                                mContext.getString(R.string.format_datetime_mdhm),
                                notesCursor.getLong(NOTE_COLUMN_MODIFIED_DATE))));
                        // Query data belong to this note
                        String noteId = notesCursor.getString(NOTE_COLUMN_ID);
                        exportNoteToText(noteId, ps);
                    } while (notesCursor.moveToNext());
                }
                notesCursor.close();
            }
        }

        /**
         * Export note identified by id to a print stream
         */
        private void exportNoteToText(String noteId, PrintStream ps) {
            Cursor dataCursor = mContext.getContentResolver().query(Notes.CONTENT_DATA_URI,
                    DATA_PROJECTION, DataColumns.NOTE_ID + "=?", new String[] {
                        noteId
                    }, null);

            if (dataCursor != null) {
                if (dataCursor.moveToFirst()) {
                    do {
                        String mimeType = dataCursor.getString(DATA_COLUMN_MIME_TYPE);
                        if (DataConstants.CALL_NOTE.equals(mimeType)) {
                            // Print phone number
                            String phoneNumber = dataCursor.getString(DATA_COLUMN_PHONE_NUMBER);
                            long callDate = dataCursor.getLong(DATA_COLUMN_CALL_DATE);
                            String location = dataCursor.getString(DATA_COLUMN_CONTENT);

                            if (!TextUtils.isEmpty(phoneNumber)) {
                                ps.println(String.format(getFormat(FORMAT_NOTE_CONTENT),
                                        phoneNumber));
                            }
                            // Print call date
                            ps.println(String.format(getFormat(FORMAT_NOTE_CONTENT), DateFormat
                                    .format(mContext.getString(R.string.format_datetime_mdhm),
                                            callDate)));
                            // Print call attachment location
                            if (!TextUtils.isEmpty(location)) {
                                ps.println(String.format(getFormat(FORMAT_NOTE_CONTENT),
                                        location));
                            }
                        } else if (DataConstants.NOTE.equals(mimeType)) {
                            String content = dataCursor.getString(DATA_COLUMN_CONTENT);
                            if (!TextUtils.isEmpty(content)) {
                                ps.println(String.format(getFormat(FORMAT_NOTE_CONTENT),
                                        content));
                            }
                        }
                    } while (dataCursor.moveToNext());
                }
                dataCursor.close();
            }
            // print a line separator between note
            try {
                ps.write(new byte[] {
                        Character.LINE_SEPARATOR, Character.LETTER_NUMBER
                });
            } catch (IOException e) {
                Log.e(TAG, e.toString());
            }
        }

        /**
         * Note will be exported as text which is user readable
         */
        public int exportToText() {
            if (!externalStorageAvailable()) {
                Log.d(TAG, "Media was not mounted");
                return STATE_SD_CARD_UNMOUONTED;
            }

            PrintStream ps = getExportToTextPrintStream();
            if (ps == null) {
                Log.e(TAG, "get print stream error");
                return STATE_SYSTEM_ERROR;
            }
            // First export folder and its notes
            Cursor folderCursor = mContext.getContentResolver().query(
                    Notes.CONTENT_NOTE_URI,
                    NOTE_PROJECTION,
                    "(" + NoteColumns.TYPE + "=" + Notes.TYPE_FOLDER + " AND "
                            + NoteColumns.PARENT_ID + "<>" + Notes.ID_TRASH_FOLER + ") OR "
                            + NoteColumns.ID + "=" + Notes.ID_CALL_RECORD_FOLDER, null, null);

            if (folderCursor != null) {
                if (folderCursor.moveToFirst()) {
                    do {
                        // Print folder's name
                        String folderName = "";
                        if(folderCursor.getLong(NOTE_COLUMN_ID) == Notes.ID_CALL_RECORD_FOLDER) {
                            folderName = mContext.getString(R.string.call_record_folder_name);
                        } else {
                            folderName = folderCursor.getString(NOTE_COLUMN_SNIPPET);
                        }
                        if (!TextUtils.isEmpty(folderName)) {
                            ps.println(String.format(getFormat(FORMAT_FOLDER_NAME), folderName));
                        }
                        String folderId = folderCursor.getString(NOTE_COLUMN_ID);
                        exportFolderToText(folderId, ps);
                    } while (folderCursor.moveToNext());
                }
                folderCursor.close();
            }

            // Export notes in root's folder
            Cursor noteCursor = mContext.getContentResolver().query(
                    Notes.CONTENT_NOTE_URI,
                    NOTE_PROJECTION,
                    NoteColumns.TYPE + "=" + +Notes.TYPE_NOTE + " AND " + NoteColumns.PARENT_ID
                            + "=0", null, null);

            if (noteCursor != null) {
                if (noteCursor.moveToFirst()) {
                    do {
                        ps.println(String.format(getFormat(FORMAT_NOTE_DATE), DateFormat.format(
                                mContext.getString(R.string.format_datetime_mdhm),
                                noteCursor.getLong(NOTE_COLUMN_MODIFIED_DATE))));
                        // Query data belong to this note
                        String noteId = noteCursor.getString(NOTE_COLUMN_ID);
                        exportNoteToText(noteId, ps);
                    } while (noteCursor.moveToNext());
                }
                noteCursor.close();
            }
            ps.close();

            return STATE_SUCCESS;
        }

        /**
         * Get a print stream pointed to the file {@generateExportedTextFile}
         */
        private PrintStream getExportToTextPrintStream() {
            File file = generateFileMountedOnSDcard(mContext, R.string.file_path,
                    R.string.file_name_txt_format);
            if (file == null) {
                Log.e(TAG, "create file to exported failed");
                return null;
            }
            mFileName = file.getName();
            mFileDirectory = mContext.getString(R.string.file_path);
            PrintStream ps = null;
            try {
                FileOutputStream fos = new FileOutputStream(file);
                ps = new PrintStream(fos);
            } catch (FileNotFoundException e) {
                e.printStackTrace();
                return null;
            } catch (NullPointerException e) {
                e.printStackTrace();
                return null;
            }
            return ps;
        }
    }

    /**
     * Generate the text file to store imported data
     */
    private static File generateFileMountedOnSDcard(Context context, int filePathResId, int fileNameFormatResId) {
        StringBuilder sb = new StringBuilder();
        sb.append(Environment.getExternalStorageDirectory());
        sb.append(context.getString(filePathResId));
        File filedir = new File(sb.toString());
        sb.append(context.getString(
                fileNameFormatResId,
                DateFormat.format(context.getString(R.string.format_date_ymd),
                        System.currentTimeMillis())));
        File file = new File(sb.toString());

        try {
            if (!filedir.exists()) {
                filedir.mkdir();
            }
            if (!file.exists()) {
                file.createNewFile();
            }
            return file;
        } catch (SecurityException e) {
            e.printStackTrace();
        } catch (IOException e) {
            e.printStackTrace();
        }

        return null;
    }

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
        String[] lines = content.split("\n", -1);
        String title = "未命名便签";
        for (String line : lines) {
            String trimmed = line.trim();
            if (trimmed.length() > 0) {
                title = trimmed.length() > 20 ? trimmed.substring(0, 20) : trimmed;
                break;
            }
        }
        StringBuilder sb = new StringBuilder();
        sb.append("# ").append(title).append("\n\n");
        sb.append("> 导出时间：").append(stamp).append("\n");
        sb.append("> 来源：小米便签 MiNote（维护版）\n\n");
        sb.append("---\n\n");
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
            sb.append("\n");
        }
        return sb.toString();
    }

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
        String[] lines = content.split("\n", -1);
        String title = "未命名便签";
        for (String line : lines) {
            String trimmed = line.trim();
            if (trimmed.length() > 0) {
                title = trimmed.length() > 20 ? trimmed.substring(0, 20) : trimmed;
                break;
            }
        }
        StringBuilder sb = new StringBuilder();
        sb.append("<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n<meta charset=\"utf-8\">\n");
        sb.append("<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n");
        sb.append("<title>").append(escapeHtml(title)).append("</title>\n");
        sb.append("<style>body{max-width:720px;margin:40px auto;padding:0 20px;");
        sb.append("font-family:-apple-system,\"PingFang SC\",\"Microsoft YaHei\",sans-serif;");
        sb.append("line-height:1.8;color:#222}h1{font-size:26px}.");
        sb.append("meta{color:#888;font-size:13px;border-bottom:1px solid #eee;padding-bottom:12px}");
        sb.append("li{margin:4px 0}</style>\n</head>\n<body>\n");
        sb.append("<h1>").append(escapeHtml(title)).append("</h1>\n");
        sb.append("<p class=\"meta\">导出时间：").append(stamp)
          .append("　来源：小米便签 MiNote（维护版）</p>\n");
        boolean inList = false;
        for (String line : lines) {
            String trimmed = line.trim();
            if (trimmed.startsWith("[] ") || trimmed.startsWith("[x] ")
                    || trimmed.startsWith("[X] ")) {
                if (!inList) {
                    sb.append("<ul>\n");
                    inList = true;
                }
                boolean done = !trimmed.startsWith("[] ");
                sb.append("<li>").append(done ? "☑ " : "☐ ")
                  .append(escapeHtml(trimmed.substring(done ? 4 : 3))).append("</li>\n");
            } else {
                if (inList) {
                    sb.append("</ul>\n");
                    inList = false;
                }
                if (trimmed.length() > 0) {
                    sb.append("<p>").append(escapeHtml(trimmed)).append("</p>\n");
                }
            }
        }
        if (inList) {
            sb.append("</ul>\n");
        }
        sb.append("</body>\n</html>\n");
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
                .replace(">", "&gt;").replace("\"", "&quot;");
    }
}
