# -*- coding: utf-8 -*-
"""生成《开源软件质量分析报告》docx（按课程模板 1-4 章）。"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

BASE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(BASE, "..", ".."))
OUT = os.path.join(PROJ, "doc", "02-质量分析报告", "开源软件质量分析报告.docx")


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


def para(doc, text, indent=True):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.5
    p.add_run(text)


def code(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)


def cap(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.font.size = Pt(9)
    r.bold = True


def table(doc, header, rows):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, v in enumerate(header):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(v)
        r.bold = True
        r.font.size = Pt(9)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            cells[i].paragraphs[0].add_run(str(v)).font.size = Pt(9)


def main():
    doc = Document()
    cn(doc)

    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("开源软件质量分析报告")
    r.font.size = Pt(20)
    r.bold = True
    r.font.name = "黑体"
    r.element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("分析对象：小米便签 MiNote（MiCode/Notes，Apache-2.0）\n"
              "撰写人员：刘旺、黄雅琪\n"
              "课程：软件工程综合实践一    时间：2026 年 12 月").font.size = Pt(11)
    doc.add_paragraph()

    # 1
    h(doc, "1. 待分析开源软件概述", 1)
    para(doc, "本次分析的软件为小米开源便签应用 MiNote（GitHub 仓库 MiCode/Notes，Apache-2.0 许可）。"
              "该软件是一款运行于 Android 平台的便签工具，主要功能包括便签的新建与编辑、文件夹分类管理、"
              "背景色与字号切换、清单模式、时间提醒、搜索、导出与分享、桌面小部件以及基于 Google Tasks 的云同步。"
              "软件使用 Java 语言编写，采用 Eclipse/ADT 时代的工程结构，本次分析前已将其重建为 Gradle 工程以便构建与扫描。")
    para(doc, "经统计，软件的规模如下：")
    table(doc, ["统计项", "数值", "说明"],
          [("Java 源文件数", "40 个", "ui 9 / data 4 / model 2 / tool 4 / widget 3 / gtask 及其子包 18"),
           ("总行数", "10299 行", "含空行与注释"),
           ("有效代码行", "7524 行", "不含空行与注释"),
           ("注释行", "1309 行", "注释率 17.4%"),
           ("包（子系统）数", "6 个", "ui、data、model、tool、widget、gtask"),
           ("方法数", "471 个", "平均方法长度 12.8 行")])
    para(doc, "需要说明的是，本项目源文件中部分类的头部保留了 Apache 许可证注释块，"
              "这部分注释使统计出的注释率略高于实际有效注释的比例。")

    # 2
    h(doc, "2. 软件质量分析方法及工具", 1)
    h(doc, "2.1 分析的软件质量要素", 2)
    para(doc, "按照软件质量的经典划分，本次分析覆盖内部质量与外部质量两个层面：")
    para(doc, "（1）内部质量：指代码本身的可读性、可维护性与可测试性，包括命名规范、注释有效性、"
              "方法长度、圈复杂度、重复代码比例、模块划分与耦合关系等。这部分质量无法被最终用户直接感知，"
              "但决定了后续维护的成本，也是本次分析的重点。")
    para(doc, "（2）外部质量：指用户可直接感知的运行表现，包括功能正确性、界面一致性与响应速度、"
              "权限申请的合理性、对不同屏幕与系统版本的兼容性等。由于本项目为离线分析，"
              "外部质量主要通过真机（模拟器）运行观察与静态扫描中的可感知问题（如无内容描述的图标、"
              "硬编码布局方向）来间接评估。")

    h(doc, "2.2 软件质量分析方法", 2)
    para(doc, "本次采用人工阅读与工具静态分析相结合的方法：")
    para(doc, "（1）人工阅读。两人按包分工通读全部代码并做标注，逐类记录设计意图、可疑写法与潜在缺陷，"
              "再合并成统一的问题清单。人工阅读能发现工具无法判断的问题，例如“注释只翻译代码而不说明原因”"
              "“同一逻辑在两个 Activity 中重复实现”“异常被捕获后静默吞掉”等。")
    para(doc, "（2）静态分析。使用 Android 官方 Lint 对工程做全量扫描，输出按严重级别（Fatal/Error/Warning）"
              "分类的问题清单；同时用自研脚本统计规模与结构度量（行数、注释率、方法长度、圈复杂度、重复块），"
              "把定性判断变成可比对的数字。")

    h(doc, "2.3 软件质量分析工具", 2)
    para(doc, "（1）Android Lint。Android SDK 自带的静态检查工具，内置数百条针对 Android 平台的检查规则，"
              "覆盖正确性、安全性、性能、可用性、国际化与资源使用等维度。执行方式为 Gradle 任务 lintDebug，"
              "结果输出为 HTML/XML/TXT 三种格式，本次共得到 150 条问题。")
    para(doc, "（2）自研度量脚本（Python）。按文件解析 Java 源码，统计总行、代码行、注释行、方法数、"
              "方法长度与圈复杂度（按 if/for/while/case/&&/||/? 计数），并用 6 行滑动窗口检测重复块。"
              "选择自研脚本的原因是度量口径需要与课程要求的“标注代码行数”保持一致。")
    para(doc, "（3）关于 SonarQube。SonarQube 是业界常用的代码质量管理平台，能提供技术债务、"
              "坏味道分类与可视化看板，原计划部署容器版使用。但在实际环境中，SonarQube 官方下载地址返回 403、"
              "国内镜像站均未提供安装包，Docker Desktop 的静默安装在当前机器上也无法完成，"
              "因此最终改用 Android Lint 加自研度量脚本完成工具层面的分析。这一替代方案覆盖了"
              "静态缺陷检查与结构度量两类核心能力，但缺少 SonarQube 的坏味道分级与技术债务量化。")

    # 3
    h(doc, "3. 人工分析代码的质量情况", 1)

    h(doc, "3.1 代码风格", 2)
    para(doc, "整体风格统一，遵循 Android 社区早期的常见约定：4 空格缩进、类名大驼峰、"
              "成员变量以 m 前缀、常量全大写下划线、资源 ID 以类型前缀命名（tv_、iv_、btn_）。"
              "数据层把全部列名集中定义在一个接口中，避免字符串散落：")
    code(doc, "public interface NoteColumns {\n"
              "    public static final String ID = \"_id\";\n"
              "    public static final String SNIPPET = \"snippet\";\n"
              "    public static final String MODIFIED_DATE = \"modified_date\";\n"
              "    ...\n"
              "}")
    para(doc, "但也存在明显的风格退化点。最典型的是成员变量声明挤在一行，"
              "两个字段共用一行且缩进被破坏，可读性差且不利于代码审查：")
    code(doc, "private String mUserQuery;    private Pattern mPattern;")
    para(doc, "结论：代码风格整体规范，主要问题集中在少数历史遗留的写法不一致，"
              "不影响理解，但会降低审查效率。")

    h(doc, "3.2 代码设计", 2)
    para(doc, "（1）模块化。工程按职责划分为 6 个包，界面、模型、数据、工具、小部件、同步各自独立，"
              "包之间的依赖方向清晰：ui 依赖 model 与 tool，model 依赖 data，data 不反向依赖 ui。"
              "这种单向依赖使界面层的改动不会波及数据层。")
    para(doc, "（2）信息隐藏。数据库表结构与列名只在 Notes 接口中定义一次，"
              "外部一律通过 ContentResolver 与 Uri 访问，不直接持有 SQLiteDatabase；"
              "WorkingNote 把“编辑期状态”与“落库动作”封装在一起，"
              "界面层拿不到也不关心 SQL，这是本项目最值得肯定的设计。")
    para(doc, "（3）高内聚低耦合。ResourceParser 把资源编号到资源 ID 的映射集中管理，"
              "界面只调用 getBgResourceId(id) 这样的语义方法；"
              "DataUtils 把批量删除、统计等数据库操作收口，避免每个 Activity 各写一遍。"
              "但耦合问题也存在：NotesListActivity 一个类约千行，"
              "同时承担列表查询、多选、文件夹管理、导出、异步查询回调等职责，内聚度偏低。")
    para(doc, "结论：分层设计合理、信息隐藏到位，属于“设计思想正确但实现偏重”的典型老项目，"
              "主要设计缺陷是界面层个别类职责过载。")

    h(doc, "3.3 编程技能", 2)
    para(doc, "代码中有若干值得学习的编程方法：")
    para(doc, "（1）用 WorkingNote 作为编辑期工作副本。界面只改副本，保存动作集中在 onPause 与退出时执行，"
              "既保证了连续编辑的流畅性，又避免了每敲一个字就写库。")
    para(doc, "（2）用触发器维护派生数据。文件夹中的便签数量 notes_count 不是每次查询时现算，"
              "而是由数据库触发器在插入、删除、移动时维护，把一致性责任交给数据库，减少了应用层的遗漏点。")
    para(doc, "（3）异步查询与 ContentObserver 组合。列表数据通过 AsyncQueryHandler 在后台线程查询，"
              "数据变化时由 ContentObserver 触发重新查询，界面不持有数据副本，避免了多界面数据不同步。")
    para(doc, "（4）资源与逻辑分离。背景色、字号等以编号形式存库，展示时由 ResourceParser 解析成资源 ID，"
              "使换肤、换字号这类需求不需要改动数据。")

    h(doc, "3.4 代码质量问题", 2)
    para(doc, "人工阅读发现的问题按类别列举如下（每条均给出代码中的具体位置）：")
    table(doc, ["序号", "问题类别", "具体表现与位置"],
          [("1", "职责过载", "NotesListActivity 约 1000 行，单类承担查询、多选、文件夹管理、导出等 6 类职责"),
           ("2", "重复实现", "NoteEditActivity 与 NotesListActivity 各自实现了一套菜单构建与点击分发逻辑"),
           ("3", "异常被吞", "多处 catch (Exception e) 后仅打印日志而不做任何降级处理，出错时用户无感知"),
           ("4", "硬编码", "布局中大量使用 paddingLeft/Right 与固定色值，未抽取 dimens/colors，国际化与 RTL 支持差"),
           ("5", "注释无效", "部分方法注释只重复方法名（如“保存便签”），未说明为什么这样保存"),
           ("6", "过时 API", "使用 Notification.setLatestEventInfo、switch(R.id.x) 等已废弃或在 AGP 9 下失效的写法"),
           ("7", "字段集中声明", "GridLayout 中多个字段挤在一行、缩进错乱（如 mUserQuery 与 mPattern）"),
           ("8", "缺少空判断", "部分 Cursor 使用处未判别 moveToFirst() 结果，空表时可能取到非法值")])
    para(doc, "结论：问题以“可维护性”类为主，未发现会直接导致数据丢失的严重缺陷；"
              "但职责过载与重复实现会显著抬高后续维护成本。")

    # 4
    h(doc, "4. 工具分析代码的质量情况", 1)
    para(doc, "Android Lint 全量扫描共报告 150 条问题，按严重级别分布为：Fatal 2 条、Error 15 条、"
              "Warning 133 条。整体情况如表所示。")
    cap(doc, "表 4-1. Lint 扫描整体情况")
    table(doc, ["严重级别", "数量", "占比", "典型含义"],
          [("Fatal", "2", "1.3%", "会直接导致崩溃或被系统拒绝安装的问题"),
           ("Error", "15", "10.0%", "明确的编码错误，需修复"),
           ("Warning", "133", "88.7%", "可用性与规范性问题，建议修复")])
    para(doc, "按规则维度统计，问题最集中的规则如下：")
    cap(doc, "表 4-2. 主要 Lint 规则分布")
    table(doc, ["规则", "数量", "问题说明"],
          [("RtlHardcoded", "32", "布局中硬编码 left/right，未使用 start/end，RTL 语言下会错位"),
           ("ContentDescription", "26", "ImageView 缺少内容描述，无障碍服务无法朗读"),
           ("TypographyEllipsis", "15", "使用三个点号而非省略号字符，排版不统一"),
           ("MissingTranslation", "12", "字符串缺少其它语言版本的翻译"),
           ("UnusedResources", "10", "存在未被引用的资源文件与字符串，增加包体"),
           ("InflateParams", "6", "inflate 时传入 null 作为 root，布局参数丢失，可能影响显示"),
           ("ApplySharedPref", "5", "在主线程调用 commit() 写 SharedPreferences，可能造成卡顿"),
           ("StaticFieldLeak", "5", "静态字段持有 Context，存在内存泄漏风险")])
    para(doc, "逐条核对后，可归为四类具体质量问题：")
    para(doc, "（1）国际化与无障碍缺失（RtlHardcoded 32 + ContentDescription 26 + MissingTranslation 12，共 70 条，占 46.7%）。"
              "这是本项目最突出的问题，反映出开发时只考虑了中文、只考虑了 LTR 布局与视觉用户。"
              "修复成本不高，但影响面最大。")
    para(doc, "（2）资源与性能问题（UnusedResources 10 + ApplySharedPref 5 + InflateParams 6，共 21 条）。"
              "包括无用资源占用包体、主线程同步写偏好、inflate 未传 root 导致布局参数丢失。")
    para(doc, "（3）内存与稳定性问题（StaticFieldLeak 5 + Fatal 2）。"
              "静态字段持有 Context 在配置变更时容易泄漏 Activity；2 条 Fatal 级问题集中在"
              "清单文件与 API 版本声明上，属于工程化改造时必须处理的项，本次已修复。")
    para(doc, "（4）代码规范问题（TypographyEllipsis 15 及其余散落项）。"
              "属于风格层面，不影响功能，但会拉低整体代码观感。")
    para(doc, "结合自研脚本的结构度量：平均方法长度 12.8 行、平均圈复杂度 3.14，整体处于健康区间；"
              "但存在 21 个圈复杂度大于 10 的方法与 17 个长度超过 50 行的超长方法，"
              "并有 119 处重复代码块（6 行窗口），说明复杂度集中在少数“巨型方法”上，"
              "与人工阅读得到的“职责过载”结论一致。")

    h(doc, "4.1 已修复的问题（维护阶段同步整改）", 2)
    para(doc, "结合本报告的问题清单，小组在维护阶段按“可验证”优先级分批整改，"
              "每类修复后重新扫描确认，整改完成后问题总数由 150 条降至 85 条，"
              "且 assembleDebug 编译与模拟器运行验证均通过：")
    table(doc, ["序号", "规则", "修复方式", "数量"],
          [("1", "RtlHardcoded", "布局中的 left/right 与 padding、对齐属性统一改为 start/end", "47 处"),
           ("2", "ContentDescription", "为 ImageButton/ImageView 补充内容描述", "5 个布局"),
           ("3", "TypographyEllipsis", "文案中的三个点号统一替换为省略号字符", "15 处"),
           ("4", "ApplySharedPref", "SharedPreferences 的 commit() 改为 apply()，避免主线程同步写盘", "5 处"),
           ("5", "UnspecifiedImmutableFlag", "闹钟 PendingIntent 补 FLAG_IMMUTABLE（Android 12+ 必需）", "2 处"),
           ("6", "InflateParams", "能取到父容器的 inflate 调用补传父容器，保留布局参数", "2 处"),
           ("7", "UnusedResources", "删除确认无引用的资源，并同步清理中文/繁体冗余翻译", "11 项 + 10 条"),
           ("8", "WrongConstant", "修正 setVisibility(- View.VISIBLE) 中多余的减号", "1 处"),
           ("9", "SetTextI18n", "列表标题拼接改为占位符资源", "2 处"),
           ("10", "DefaultLocale", "域名判断的 toLowerCase 指定 Locale.ROOT", "2 处"),
           ("11", "其他", "supportsRtl、AlwaysShowAction、RedundantLabel、UseValueOf、"
                         "DisableBaselineAlignment、Autofill、TextFields、Orientation、"
                         "RegisterReceiver 标志、performClick 等零散项", "15 处")])
    para(doc, "第 8 条值得单独说明：该行多出的减号不影响编译，但会让背景选择按钮在部分机型上不显示，"
              "属于阅读源码时定位到的原生缺陷，已一并修正。")
    para(doc, "未修复的项也做了说明：MissingTranslation 仍需补多语言文案（英文默认值已有，缺各语言译文），"
              "属于翻译工作量；UseCompoundDrawables 需要重排布局，改动面大于收益；"
              "剩余 StaticFieldLeak 与 ClickableViewAccessibility 涉及异步任务重构与手势回调，"
              "风险较高，故在本次实践中记录而不强行改动。")
    doc.save(OUT)
    print("saved:", OUT)


if __name__ == "__main__":
    main()