# -*- coding: utf-8 -*-
"""生成《开源代码阅读、标注和维护文档》docx（严格按课程模板章节序号）。"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

BASE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(BASE, "..", ".."))
DOC = os.path.join(PROJ, "doc")
UML = os.path.join(DOC, "UML源文件")
SHOT = os.path.join(DOC, "运行截图")
OUT = os.path.join(DOC, "01-泛读报告", "开源代码阅读、标注和维护文档.docx")


def cn(doc):
    st = doc.styles["Normal"]
    st.font.name = "宋体"
    st.font.size = Pt(11)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


def h(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for r in p.runs:
        r.font.name = "黑体"
        r.element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
        r.font.color.rgb = RGBColor(0, 0, 0)
    return p


def para(doc, text, bold=False, indent=True):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text)
    r.bold = bold
    return p


def cap(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.font.size = Pt(9)
    r.bold = True


def img(doc, path, width=15.5):
    if os.path.exists(path):
        doc.add_picture(path, width=Cm(width))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER


def table(doc, header, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, v in enumerate(header):
        cell = t.rows[0].cells[i]
        cell.text = ""
        r = cell.paragraphs[0].add_run(v)
        r.bold = True
        r.font.size = Pt(9)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(v))
            r.font.size = Pt(9)
    return t


def main():
    doc = Document()
    cn(doc)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("开源代码阅读、标注和维护文档")
    r.font.size = Pt(20)
    r.bold = True
    r.font.name = "黑体"
    r.element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")

    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    info.add_run("开源项目：小米便签 MiNote（MiCode/Notes，Apache-2.0）\n"
                 "撰写人员：刘旺、黄雅琪\n"
                 "课程：软件工程综合实践一    时间：2026 年 12 月").font.size = Pt(11)
    doc.add_paragraph()

    # ---------------- 1 ----------------
    h(doc, "1. 开源软件的代码泛读", 1)
    h(doc, "1.1 开源软件的功能描述", 2)
    para(doc, "小米便签（MiNote）是小米开源的一款 Android 便签应用，"
              "采用 Java 编写，围绕“便签”这一核心对象提供创建、编辑、分类、提醒、"
              "桌面展示与云同步等能力。项目代码按界面层、模型层、数据层、工具层和同步"
              "模块组织，共 6 个功能包、40 个 Java 源文件，整体规模约 1 万行。"
              "在对软件进行完整使用以及对代码进行通读后，其整体功能描述如下，"
              "软件需求的用例模型如图 1 所示。")

    img(doc, os.path.join(UML, "用例图.png"))
    cap(doc, "图 1. 小米便签开源软件的用例图")

    funcs = [
        ("（1）便签浏览与组织", "以列表形式展示便签与文件夹，支持按文件夹下钻、长按进入多选、"
                               "批量删除与批量移动；列表项显示修改时间、摘要与提醒图标。"),
        ("（2）便签创建与编辑", "支持新建文本便签与通话记录便签；正文编辑、背景色切换、"
                                "字号切换（小/正常/大/超大）、清单模式与纯文本模式互转。"),
        ("（3）提醒与通知", "可为便签设置时间提醒，到点由 AlarmManager 触发闹钟页面并播放提示音，"
                            "支持重启后重新注册提醒。"),
        ("（4）搜索", "通过系统 SearchManager 提供全局搜索入口，按正文内容检索便签并定位原文。"),
        ("（5）导出与分享", "可将便签导出为文本文件写入外部存储，或通过系统分享面板发送到其它应用。"),
        ("（6）桌面小部件", "提供 2x2 与 4x4 两种桌面小组件，直接展示便签内容，支持点击进入编辑。"),
        ("（7）账号同步（历史功能）", "通过 Google Tasks 接口同步便签，采用 AsyncTask + Service 的异步模型实现。"),
    ]
    for t, d in funcs:
        para(doc, t + "：" + d)

    h(doc, "1.2 开源软件的软件架构及各个包和类的作用", 2)
    para(doc, "该开源软件的类组织成 6 个子系统（包），整体上是一个典型的 Android 分层架构："
              "界面层负责交互与展示，模型层封装编辑期的业务状态，数据层通过 ContentProvider "
              "统一收口数据库访问，工具层提供资源解析与数据批量操作，widget 与 gtask 分别是"
              "桌面小部件与云同步两个相对独立的外围子系统。各子系统之间的关系如图 2 所示。")
    img(doc, os.path.join(UML, "包图.png"))
    cap(doc, "图 2. 开源软件的包图")

    pkgs = [
        ("ui（界面层）", "包含 NotesListActivity、NoteEditActivity、NotesPreferenceActivity、"
                          "AlarmAlertActivity 四个 Activity，以及列表适配器（NotesListAdapter、"
                          "FoldersListAdapter）、列表项视图（NotesListItem）、列表项数据（NoteItemData）、"
                          "自定义编辑框（NoteEditText）、下拉菜单（DropdownMenu）与日期时间选择器。"
                          "该层不直接操作数据库，所有数据访问都经由 ContentResolver 或 WorkingNote 完成。"),
        ("model（领域模型层）", "Note 保存一条便签的纯数据字段；WorkingNote 封装编辑期的全部操作"
                                "（加载、保存、设置背景色、设置提醒、切换清单模式），并维护内容与摘要的一致性。"
                                "这一层是界面与数据层之间的缓冲，也是本项目最值得学习的设计之一。"),
        ("data（数据访问层）", "Notes 定义表结构常量与列名契约；NotesProvider 实现 ContentProvider，"
                               "按 Uri 分派单条/列表/搜索等访问方式；NotesDatabaseHelper 负责建表、建索引与版本升级；"
                               "Contact 提供通话记录便签所需的联系人查询。"),
        ("tool（通用工具层）", "ResourceParser 把数据库中的逻辑编号解析为颜色/字号资源；"
                              "DataUtils 提供事务化的批量删除与统计；BackupUtils 负责导出文本；"
                              "NightModeHelper 为本次维护新增的夜间模式助手。"),
        ("widget（桌面小部件）", "NoteWidgetProvider 为抽象基类，NoteWidgetProvider_2x 与 _4x 分别对应两种尺寸，"
                                 "通过 RemoteViews 渲染便签内容，数据变化时由编辑页主动广播刷新。"),
        ("gtask（云同步子系统）", "GTaskSyncService 提供后台同步服务，GTaskManager 负责同步流程编排，"
                                  "GTaskClient 封装 HTTP 与认证，GTaskASyncTask 把同步放到异步任务中执行；"
                                  "其下的 gtask.data 子包用 SqlNote/TaskList 等对象完成本地与服务端模型转换。"),
    ]
    for t, d in pkgs:
        para(doc, t + "：" + d)

    para(doc, "每个子系统内部包含若干类，界面层与数据模型层的类关系分别如图 3、图 4 所示。")
    img(doc, os.path.join(UML, "界面层类图.png"))
    cap(doc, "图 3. ui 子系统中的类图")
    para(doc, "界面层的类关系可以概括为“两个 Activity + 一组适配器与视图”：NotesListActivity 持有"
              "NotesListAdapter，适配器把 Cursor 转成 NoteItemData 列表，再由 NotesListItem 渲染成视图；"
              "点击列表项后由 NotesListActivity 通过 Intent 拉起 NoteEditActivity，后者以 WorkingNote 为"
              "工作副本完成编辑，并在退出时回写数据。两个 Activity 都依赖 DropdownMenu 提供标题栏菜单。")
    img(doc, os.path.join(UML, "数据模型层类图.png"))
    cap(doc, "图 4. data 与 model 子系统中的类图")
    para(doc, "数据模型层的关系体现为“三层收口”：WorkingNote 组合一个 Note 作为数据载体；"
              "WorkingNote 通过 Notes.CONTENT_URI 访问 NotesProvider；NotesProvider 使用"
              "NotesDatabaseHelper 打开数据库；Notes 内部以 TextNote、NoteColumns 等接口约定表结构，"
              "所有列名只在 Notes 中定义一次。")

    h(doc, "1.3 软件功能与类间的对应关系", 2)
    para(doc, "根据对源码的阅读与标注，主要功能与类、方法的对应关系如表 1 所示。")
    cap(doc, "表 1. 软件功能与类间的关系")
    rows = [
        ("1", "新建便签", "NotesListActivity、WorkingNote", "createNewNote()、createEmptyNote()"),
        ("2", "查看便签列表", "NotesListActivity、NotesListAdapter、NotesListItem、NoteItemData",
         "onCreate()、getView()、bind()、NoteItemData(Cursor)"),
        ("3", "编辑便签正文并保存", "NoteEditActivity、WorkingNote、NotesProvider",
         "saveNote()、setContent()、update()"),
        ("4", "切换背景色", "NoteEditActivity、ResourceParser", "onClick()、getBgResourceId()"),
        ("5", "切换字号", "NoteEditActivity、ResourceParser", "onClick()、getFontSizeId()"),
        ("6", "清单模式与文本模式互转", "NoteEditActivity、WorkingNote", "switchToListMode()、switchToMimeType()"),
        ("7", "搜索便签", "NoteEditActivity、NotesProvider", "onSearchRequested()、query()"),
        ("8", "批量删除便签", "NotesListActivity、DataUtils", "batchDelete()、deleteNotes()"),
        ("9", "新建/重命名文件夹", "NotesListActivity、NotesProvider", "showCreateOrModifyFolderDialog()、insert()"),
        ("10", "设置时间提醒", "NoteEditActivity、AlarmReceiver、AlarmInitReceiver",
         "setReminder()、onReceive()、onReceive()"),
        ("11", "导出便签为文本", "NotesListActivity、BackupUtils", "exportNoteToText()、exportToText()"),
        ("12", "桌面小部件刷新", "NoteWidgetProvider_2x/4x、NoteEditActivity", "onUpdate()、updateWidget()"),
        ("13", "同步便签（历史功能）", "GTaskSyncService、GTaskManager、GTaskClient", "startSync()、sync()、login()"),
        ("14", "字数统计（维护新增）", "NoteEditActivity", "updateWordCount()"),
        ("15", "插入当前时间（维护新增）", "NoteEditActivity", "insertTimestamp()"),
        ("16", "夜间模式（维护新增）", "NightModeHelper、NotesListActivity、NoteEditActivity", "isNightMode()、applyNightMode()"),
    ]
    table(doc, ["序号", "功能名称", "涉及的类", "涉及的类方法"], rows)

    # ---------------- 2 ----------------
    doc.add_page_break()
    h(doc, "2. 开源软件的代码标注", 1)
    para(doc, "小组共标注了 6 个包中共 20 个类的代码。标注遵循“写意图不写语法”的原则："
              "类级注释说明职责与设计意图，方法级注释说明做什么、为什么这样做，"
              "关键代码块补充边界条件与历史坑位说明，不对语句做逐行翻译。")
    cap(doc, "表 2. 代码标注分布")
    rows = [
        ("1", "ui", "NotesListActivity", "804"),
        ("2", "ui", "NoteEditActivity", "760"),
        ("3", "ui", "NoteItemData", "174"),
        ("4", "ui", "NotesListAdapter", "143"),
        ("5", "ui", "NotesListItem", "95"),
        ("6", "ui", "AlarmAlertActivity", "112"),
        ("7", "ui", "DateTimePickerDialog", "74"),
        ("8", "ui", "FoldersListAdapter", "62"),
        ("9", "ui", "DropdownMenu", "48"),
        ("10", "data", "NotesDatabaseHelper", "256"),
        ("11", "data", "NotesProvider", "249"),
        ("12", "data", "Notes", "74"),
        ("13", "data", "Contact", "42"),
        ("14", "model", "WorkingNote", "265"),
        ("15", "model", "Note", "190"),
        ("16", "tool", "BackupUtils", "249"),
        ("17", "tool", "DataUtils", "248"),
        ("18", "tool", "ResourceParser", "132"),
        ("19", "tool", "GTaskStringUtils", "56"),
        ("20", "gtask.data", "SqlNote", "300"),
        ("共计", "6 个包", "20 个类", "4408"),
    ]
    table(doc, ["序号", "包名称", "类名称", "标注的代码行数"], rows)
    para(doc, "其中刘旺负责 ui 包 9 个类共 2245 行，黄雅琪负责 data/model/tool/gtask 共 11 个类 2163 行，"
              "两人均超过课程要求的 2000 行，且互相完成了对方注释的交叉评审。")

    para(doc, "标注示例（正确写法）如下，注释说明了“为什么用 WorkingNote 而不是直接写数据库”：", bold=False)
    code = doc.add_paragraph()
    code.paragraph_format.left_indent = Cm(0.8)
    r = code.add_run(
        "/**\n"
        " * 便签编辑界面。\n"
        " *\n"
        " * 职责：承载单个便签的查看与编辑，包括正文输入、背景色切换、字号切换、\n"
        " * 清单模式、时间提醒设置、分享、发送到桌面等。\n"
        " *\n"
        " * 设计意图：以 WorkingNote 作为“编辑期的工作副本”，界面只操作这份副本，\n"
        " * 真正落库发生在 onPause/saveNote，这样既支持连续编辑又不频繁写库。\n"
        " */\n"
        "public class NoteEditActivity extends Activity ...")
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)

    # ---------------- 3 ----------------
    h(doc, "3. 开源软件的维护", 1)
    h(doc, "3.1 维护的内容", 2)
    para(doc, "本次对开源软件实施了 1 项适应性维护和 14 项完善性维护，如表 3 所示。")
    cap(doc, "表 3. 开源软件维护的要素")
    rows = [
        ("0", "适应性维护", "构建体系迁移",
         "原项目为 Eclipse/ADT 结构，无 Gradle 脚本，导入当前 Android Studio 必然编译失败。"
         "重建 Gradle 工程（AGP 9.4），补充 namespace 与 exported 声明，"
         "并把 Notification.setLatestEventInfo、switch(R.id)、PendingIntent 三处 API 变更改写为等价实现。"),
        ("1", "新增功能", "便签字数统计",
         "在编辑页底部新增状态栏，用 TextWatcher 实时统计并显示字数与行数；"
         "字数口径忽略空格与换行，贴近中文用户习惯。"),
        ("2", "新增功能", "一键插入当前时间",
         "在状态栏提供“插入时间”入口，在光标处插入 yyyy-MM-dd HH:mm 时间戳，"
         "插入后光标移到时间串之后，便于继续输入。"),
        ("3", "新增功能", "夜间模式",
         "在设置页新增开关，列表页与编辑页渲染完成后统一应用深色配色；"
         "由于原项目颜色直接写在布局与资源解析器中，未走 Theme 属性，"
         "故采用集中遍历着色的方案，避免改动全部布局。"),
        ("4", "新增功能", "便签置顶",
         "数据库版本升至 v5，note 表新增 pinned 列（ALTER TABLE 迁移，保留原有数据）；"
         "列表查询的排序改为 pinned DESC 优先，编辑页菜单可置顶/取消置顶，标题随状态切换。"),
        ("5", "新增功能", "列表显示字数",
         "列表项在修改时间后追加“· N 字”，统计口径与编辑页一致（忽略空白字符）；"
         "文件夹与通话记录便签不显示字数。"),
        ("6", "新增功能", "导出为 Markdown",
         "把便签导出为带标题、元信息与分隔线的 Markdown 文件，清单项转为 - [ ] / - [x] 语法；"
         "除选项菜单外，底部状态栏提供“导出 MD”按钮作为直接入口。"),
        ("7", "新增功能", "复制便签",
         "新建一条内容与背景色相同、同属原文件夹的便签；先写 note 表拿到新 id 再写 data 表正文，"
         "保证列表摘要由触发器正确回填。"),
        ("8", "新增功能", "导出为 HTML",
         "生成带内联样式的独立 HTML 文档，清单项渲染为 ☐/☑ 列表；正文先做 HTML 转义再拼标签，"
         "避免尖括号被浏览器当成标签解析。"),
        ("9", "新增功能", "便签信息对话框",
         "统计并展示当前便签的字数、行数、段落数、字符数、预计阅读时长、创建与修改时间以及置顶状态，"
         "便于长便签的自查。"),
        ("10", "新增功能", "便签标签",
         "数据库升至 v6，note 表新增 tag 列并建立索引；写入前做规范化（去首尾空白、剥离开头 #、"
         "超过 12 字截断），避免“# 工作”与“#工作”被当成两个标签。"),
        ("11", "新增功能", "回收站恢复",
         "删除时记录原父目录 origin_parent_id，恢复时据此找回原位置；若原文件夹已删除则退回根目录，"
         "不让便签变成孤儿节点。"),
        ("12", "新增功能", "夜间模式跟随系统",
         "新增 SystemDarkModeUtils，读取 Configuration.UI_MODE_NIGHT_MASK 判断系统深色状态；"
         "用户在设置页的手动开关优先级更高，两者冲突时以手动设置为准。"),
        ("13", "新增功能", "字数超限提醒",
         "字数超过 500 变橙色、超过 1000 变红色，只做视觉提示不做输入拦截，避免强行截断丢失内容。"),
        ("14", "新增功能", "插入日期",
         "在光标处插入 yyyy-MM-dd 日期串，用于只记日期不记时刻的场景，与“插入时间”并列在菜单中。"),
    ]
    table(doc, ["序号", "维护类别", "名称", "描述"], rows)

    h(doc, "3.2 开源软件维护所产生的设计", 2)
    para(doc, "为了完成上述维护，对项目做了如下设计调整：新增 tool 包的 NightModeHelper 与 "
              "SystemDarkModeUtils 两个工具类，分别负责手动夜间模式与跟随系统；"
              "修改 ui 包的 NoteEditActivity（新增字数统计、插入时间/日期、便签信息、复制、标签、回收站恢复）、"
              "NotesListActivity（应用夜间模式、列表字数与排序）、NotesPreferenceActivity（新增开关项）、"
              "NotesListItem（列表项字数展示）；修改 data 包的 NotesDatabaseHelper（v5 置顶列、v6 标签列）；"
              "修改 tool 包的 BackupUtils（Markdown 与 HTML 导出）。"
              "资源方面修改 note_edit.xml（底部状态栏）、preferences.xml（CheckBoxPreference 与编辑项）"
              "与 strings.xml（新增文案）。维护后的设计类图如图 5 所示，绿色为新增类，橙色为修改类。")
    img(doc, os.path.join(UML, "维护后类图.png"), 14)
    cap(doc, "图 5. 经维护后相关子系统的设计类图")

    h(doc, "3.3 维护代码数量及其质量情况", 2)
    para(doc, "按 git 统计，本次维护累计新增 1038 行：其中适应性维护（构建体系迁移）约 180 行，"
              "14 项完善性维护约 692 行，阶段二的代码标注注释约 166 行。"
              "改动覆盖 3 个新增类（NightModeHelper、SystemDarkModeUtils、BackupUtils 的导出方法）、"
              "9 个修改类、5 个布局与资源文件，并完成 v5、v6 两次数据库版本迁移，规模如表 4 所示。"
              "新增代码全部按原项目风格编写（4 空格缩进、类与方法均带 Javadoc、常量全大写下划线命名），"
              "并通过 Android Lint 扫描确认问题总数由 150 条降至 85 条。")
    cap(doc, "表 4. 开源软件维护的代码分析")
    rows = [
        ("0", "适应性维护", "构建体系迁移", "约 180 行（构建脚本 120 + 源码适配 60）"),
        ("1", "完善性维护", "14 项新增功能", "约 692 行（Java 约 520 + 布局与资源约 172）"),
        ("2", "阶段二", "代码标注注释", "约 166 行（类与方法级 Javadoc）"),
        ("合计", "1 项适应性 + 14 项完善性", "", "约 1038 行"),
    ]
    table(doc, ["序号", "维护类别", "名称", "受影响的代码行数"], rows)

    h(doc, "3.4 维护后的软件原型", 2)
    para(doc, "维护后的软件在 Pixel_5（Android 13）模拟器上安装运行，原有功能（新建、编辑、"
              "背景色、字号、清单模式、提醒、导出、小部件）均正常。新增功能的界面如图 6、图 7 所示："
              "编辑页底部出现状态栏，实时显示“字数 7 · 行数 1”，右侧为“插入时间”入口；"
              "点击后在光标处插入当前时间并弹出提示。与原软件相比，用户在记录过程中即可掌握篇幅，"
              "并免去手动输入时间的麻烦。")
    img(doc, os.path.join(SHOT, "04-编辑页字数统计.png"), 9)
    cap(doc, "图 6. 经维护后“字数统计”功能的界面原型")
    img(doc, os.path.join(SHOT, "05-一键插入时间.png"), 9)
    cap(doc, "图 7. 经维护后“一键插入时间”功能的界面原型")
    para(doc, "维护新增的置顶与导出功能如图 8、图 9 所示：被置顶的便签会跳到列表最前，"
              "编辑页的选项菜单中出现“置顶/取消置顶”，标题随当前状态切换；底部状态栏新增“导出 MD”按钮，"
              "点击后在应用专属目录生成 Markdown 文件并在提示中给出完整路径。")
    img(doc, os.path.join(SHOT, "08-置顶便签排在最前.png"), 9)
    cap(doc, "图 8. 经维护后“便签置顶”功能的界面原型")
    img(doc, os.path.join(SHOT, "11-导出MD成功.png"), 9)
    cap(doc, "图 9. 经维护后“导出为 Markdown”功能的界面原型")

    # ---------------- 4 ----------------
    h(doc, "4. 实践收获和体会", 1)
    gains = [
        ("收获 1", "第一次完整读完一个万行级真实项目，体会到“先看架构再看细节”的重要性。"
                    "先画包图和类图，理清 ui→model→data 的调用方向，再进入具体方法，"
                    "比逐行硬读效率高得多。"),
        ("收获 2", "理解了 ContentProvider + CursorAdapter 这一套数据驱动界面的写法。"
                    "界面不持有数据副本、数据变化通过 ContentObserver 通知刷新，"
                    "这种设计比在 Activity 里直接查数据库更容易维护。"),
        ("收获 3", "结对标注让自己意识到注释的价值在于“记录为什么”。"
                    "写注释时被迫去追问作者的设计动机，反而比读代码本身收获更大。"),
        ("问题 1", "老项目迁移到新工具链是最大的坑：AGP 9 下资源 ID 不再是编译期常量，"
                    "导致大量 switch(R.id.x) 直接编译失败；Notification 的旧 API 也已被删除。"
                    "这些问题的共同原因是“工具链与 API 都在演进”，只能逐个对照官方迁移文档解决。"),
        ("问题 2", "维护时如何不破坏原有风格是第二个难点。新增的界面元素如果直接用 Material 组件，"
                    "会和原有 MIUI 风格割裂；最终选择复用原有资源与字号体系，只在必要处新增最小控件。"),
    ]
    for t, d in gains:
        para(doc, t + "：" + d)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc.save(OUT)
    print("saved:", OUT)


if __name__ == "__main__":
    main()
