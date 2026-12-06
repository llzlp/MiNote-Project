# -*- coding: utf-8 -*-
"""生成汇报 PPT（16:9）。"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

BASE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(BASE, "..", ".."))
DOC = os.path.join(PROJ, "doc")
UML = os.path.join(DOC, "UML源文件")
SHOT = os.path.join(DOC, "运行截图")
OUT = os.path.join(DOC, "汇报PPT", "MiNote开源软件阅读与维护汇报.pptx")

FONT = "微软雅黑"
DARK = RGBColor(0x22, 0x22, 0x22)
BLUE = RGBColor(0x1F, 0x4E, 0x79)
GREY = RGBColor(0x66, 0x66, 0x66)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def slide():
    return prs.slides.add_slide(BLANK)


def text(s, x, y, w, h, lines, size=18, bold=False, color=DARK, align=PP_ALIGN.LEFT):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(6)
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = FONT
        r.font.color.rgb = color
    return tb


def title(s, t, sub=None):
    bar = s.shapes.add_shape(1, Inches(0.6), Inches(0.55), Inches(0.12), Inches(0.6))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()
    text(s, 0.85, 0.5, 11.6, 0.7, [t], size=30, bold=True, color=BLUE)
    if sub:
        text(s, 0.85, 1.15, 11.6, 0.45, [sub], size=14, color=GREY)
    line = s.shapes.add_shape(1, Inches(0.6), Inches(1.62), Inches(12.1), Emu(12000))
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0xCC, 0xD5, 0xE0)
    line.line.fill.background()


def pic(s, path, x, y, h):
    if os.path.exists(path):
        s.shapes.add_picture(path, Inches(x), Inches(y), height=Inches(h))


def bullets(s, x, y, w, h, items, size=17):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, (k, v) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(10)
        r = p.add_run()
        r.text = "▪ " + k
        r.font.size = Pt(size)
        r.font.bold = True
        r.font.name = FONT
        r.font.color.rgb = BLUE
        if v:
            r2 = p.add_run()
            r2.text = "：" + v
            r2.font.size = Pt(size)
            r2.font.name = FONT
            r2.font.color.rgb = DARK


def table(s, x, y, w, data, size=13, col_w=None):
    rows, cols = len(data), len(data[0])
    gt = s.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(0.36 * rows)).table
    for i, row in enumerate(data):
        for j, v in enumerate(row):
            cell = gt.cell(i, j)
            cell.text = str(v)
            for p in cell.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(size)
                    r.font.name = FONT
                    r.font.bold = (i == 0)
                    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if i == 0 else DARK
            if i == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = BLUE
    return gt


# 1 封面
s = slide()
band = s.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(2.9))
band.fill.solid()
band.fill.fore_color.rgb = BLUE
band.line.fill.background()
text(s, 0.9, 0.8, 11.5, 1.0, ["开源软件阅读、分析与维护"], size=40, bold=True,
     color=RGBColor(0xFF, 0xFF, 0xFF))
text(s, 0.9, 1.85, 11.5, 0.6, ["——以小米便签 MiNote（MiCode/Notes）为例"], size=20,
     color=RGBColor(0xDD, 0xE6, 0xF0))
text(s, 0.9, 3.6, 11.5, 1.6,
     ["软件工程综合实践一", "小组成员：刘旺、黄雅琪", "2026 年 12 月"], size=18, color=GREY)

# 2 任务与分工
s = slide()
title(s, "一、任务要求与本组分工")
bullets(s, 0.9, 1.9, 5.6, 4.6, [
    ("泛读", "8800+ 行全部读完，产出用例图、包图、类图"),
    ("标注", "每人精读标注 ≥2000 行代码"),
    ("分析", "人工阅读 + 静态工具，产出质量分析报告"),
    ("维护", "新增 ≥2 项功能，新增代码 ≥1000 行"),
    ("规范", "src/doc 目录、master/develop/a_branch/b_branch 四分支"),
], size=16)
table(s, 6.9, 2.1, 5.6, [
    ["阶段", "刘旺（A）", "黄雅琪（B）"],
    ["泛读", "ui 界面层", "data / model / tool"],
    ["标注", "9 类 / 2245 行", "11 类 / 2163 行"],
    ["维护", "字数统计、插入时间", "夜间模式、置顶"],
    ["交叉评审", "评 B 的注释", "评 A 的注释"],
], size=13)

# 3 用例图
s = slide()
title(s, "二、泛读：软件功能与用例")
pic(s, os.path.join(UML, "用例图.png"), 0.7, 1.85, 4.9)
bullets(s, 6.3, 1.95, 6.3, 4.6, [
    ("便签浏览与组织", "文件夹下钻、多选、批量删除/移动"),
    ("创建与编辑", "背景色、字号、清单模式、纯文本模式"),
    ("提醒", "AlarmManager + 闹钟页，重启后重新注册"),
    ("搜索与导出", "SearchManager 全局检索、导出文本"),
    ("小部件与云同步", "2x2 / 4x4 桌面组件、Google Tasks"),
], size=15)

# 4 包图
s = slide()
title(s, "三、泛读：软件架构（包图）")
pic(s, os.path.join(UML, "包图.png"), 0.7, 1.85, 4.9)
bullets(s, 6.3, 1.95, 6.4, 4.6, [
    ("ui", "4 个 Activity + 适配器 + 自定义控件"),
    ("model", "Note 数据 + WorkingNote 编辑副本"),
    ("data", "ContentProvider / DatabaseHelper / 表结构契约"),
    ("tool", "资源解析、批量操作、备份、夜间模式"),
    ("widget / gtask", "桌面组件与云同步两个外围子系统"),
], size=15)

# 5 标注数据
s = slide()
title(s, "四、代码标注：分工与成果")
table(s, 0.9, 1.95, 11.6, [
    ["成员", "分支", "负责包", "类数", "标注代码行", "是否达标"],
    ["刘旺", "a_branch", "ui", "9", "2245", "✓ 超 2000"],
    ["黄雅琪", "b_branch", "data / model / tool / gtask", "11", "2163", "✓ 超 2000"],
    ["合计", "—", "6 个包", "20", "4408", "—"],
], size=15)
text(s, 0.9, 4.6, 11.6, 2.2, [
    "标注原则：类级写职责与设计意图，方法级写“做什么、为什么这样做”，关键块写边界条件与历史坑位；",
    "明确禁止逐行翻译代码。两人交叉评审，避免出现“注释=代码复述”。"], size=15, color=GREY)

# 6 注释示例
s = slide()
title(s, "四、代码标注：注释写法示例")
box = s.shapes.add_shape(1, Inches(0.9), Inches(1.95), Inches(11.6), Inches(4.4))
box.fill.solid()
box.fill.fore_color.rgb = RGBColor(0xF6, 0xF8, 0xFA)
box.line.color.rgb = RGBColor(0xCC, 0xD5, 0xE0)
text(s, 1.15, 2.1, 11.1, 4.1, [
    "/**",
    " * 便签编辑界面。职责：正文输入、背景色/字号切换、清单模式、提醒、分享。",
    " * 设计意图：以 WorkingNote 作为“编辑期工作副本”，界面只操作副本，",
    " * 真正落库发生在 onPause / saveNote，既支持连续编辑又不频繁写库。",
    " */",
    "public class NoteEditActivity extends Activity ...",
], size=14, color=RGBColor(0x22, 0x33, 0x44))

# 7 质量度量
s = slide()
title(s, "五、质量分析：规模与结构度量")
table(s, 0.9, 1.95, 5.5, [
    ["指标", "数值"],
    ["文件 / 总行", "40 / 10299"],
    ["代码行 / 注释行", "7524 / 1309"],
    ["注释率", "17.4%"],
    ["方法数", "471"],
    ["平均方法长度", "12.8 行"],
    ["平均圈复杂度", "3.14"],
], size=13)
table(s, 6.9, 1.95, 5.6, [
    ["问题项", "数值"],
    ["复杂度 > 10 的方法", "21 个"],
    ["长度 ≥ 50 行的超长方法", "17 个"],
    ["重复代码块（6 行窗口）", "119 处"],
    ["Lint 问题合计", "150 条"],
    ["Error / Warning", "15 / 133"],
], size=13)
text(s, 0.9, 5.3, 11.6, 1.2,
     ["结论：整体处于健康区间，但复杂度集中在少数巨型方法上——与人工阅读发现的"
      "“NotesListActivity 职责过载”结论一致。"], size=15, color=GREY)

# 8 Lint 分布
s = slide()
title(s, "五、质量分析：Lint 主要问题分布")
table(s, 0.9, 1.95, 11.6, [
    ["规则", "数量", "说明"],
    ["RtlHardcoded", "32", "布局硬编码 left/right，RTL 语言下错位"],
    ["ContentDescription", "26", "图片缺少内容描述，无障碍不可用"],
    ["TypographyEllipsis", "15", "用三个点号代替省略号字符"],
    ["MissingTranslation", "12", "字符串缺少其它语言版本"],
    ["UnusedResources", "10", "无用资源占用包体"],
    ["InflateParams / ApplySharedPref / StaticFieldLeak", "6 / 5 / 5", "布局参数丢失、主线程写偏好、Context 泄漏"],
], size=13)
text(s, 0.9, 5.6, 11.6, 1.0,
     ["国际化与无障碍类问题占 46.7%，是最突出的短板；工具不便获取时改用 Lint + 自研脚本，"
      "覆盖静态缺陷与结构度量两类能力。"], size=14, color=GREY)

# 9 维护内容
s = slide()
title(s, "六、软件维护：6 项维护内容")
table(s, 0.9, 1.9, 11.6, [
    ["序号", "类别", "名称", "要点"],
    ["0", "适应性", "构建体系迁移", "Eclipse → Gradle（AGP 9），修复 4 类 API 变更"],
    ["1", "完善性", "便签字数统计", "TextWatcher 实时统计，忽略空白字符"],
    ["2", "完善性", "一键插入时间", "光标处插入 yyyy-MM-dd HH:mm"],
    ["3", "完善性", "夜间模式", "集中遍历着色，不改全部布局"],
    ["4", "完善性", "便签置顶", "数据库升 v5 加 pinned 列，列表置顶优先"],
    ["5", "完善性", "导出 Markdown", "生成 md 文件，清单项转 - [ ] / - [x]"],
], size=13)

# 10 界面截图
s = slide()
title(s, "六、软件维护：新增功能原型")
pic(s, os.path.join(SHOT, "04-编辑页字数统计.png"), 0.9, 1.9, 4.7)
pic(s, os.path.join(SHOT, "08-置顶便签排在最前.png"), 3.9, 1.9, 4.7)
pic(s, os.path.join(SHOT, "11-导出MD成功.png"), 6.9, 1.9, 4.7)
text(s, 0.9, 6.8, 11.6, 0.5,
     ["左：编辑页字数统计与“插入时间/导出 MD”；中：置顶便签排到最前；右：导出 Markdown 成功提示"],
     size=13, color=GREY)

# 11 工程化
s = slide()
title(s, "七、工程化改造：踩过的坑")
bullets(s, 0.9, 1.95, 11.6, 4.6, [
    ("路径", "AGP 拒绝含中文的工程路径，需 android.overridePathCheck=true"),
    ("清单", "AGP 8+ 不再支持 manifest 的 package 属性，改 namespace 并补 exported"),
    ("API 删除", "Notification.setLatestEventInfo 已移除，改 Notification.Builder + 通知渠道"),
    ("资源 ID", "AGP 9 起 R.id.* 非编译期常量，5 处 switch(R.id) 改写为 if-else"),
    ("布局", "状态栏被挤出屏幕，sv_note_edit 改 0dip + weight=1 才显示"),
], size=16)

# 12 Git
s = slide()
title(s, "八、Git 仓库与协作规范")
table(s, 0.9, 1.95, 11.6, [
    ["分支", "用途", "当前状态"],
    ["master", "只接收 develop 的合并", "初始导入工程"],
    ["develop", "集成分支", "已合并 A/B 标注与 6 项维护"],
    ["a_branch", "刘旺：ui 层标注 + 维护", "已合并"],
    ["b_branch", "黄雅琪：数据/模型层标注 + 维护", "已合并"],
], size=14)
text(s, 0.9, 4.9, 11.6, 1.6, [
    "目录规范：src（源码）+ doc（文档、UML、截图、脚本、APK）；",
    "提交以成员身份区分（git -c user.name/user.email），避免期末一次性批量提交。"], size=15, color=GREY)

# 13 收获
s = slide()
title(s, "九、收获与反思")
bullets(s, 0.9, 1.95, 5.7, 4.6, [
    ("先架构后细节", "先画包图和类图，再进方法，比逐行硬读高效"),
    ("理解数据驱动界面", "Provider + CursorAdapter + Observer 的好处"),
    ("注释的价值", "写注释逼自己追问“为什么这样设计”"),
], size=15)
bullets(s, 6.9, 1.95, 5.7, 4.6, [
    ("工具链演进是最大坑", "API 与构建工具都在变，只能对着迁移文档逐条改"),
    ("维护要不破坏原风格", "新增控件复用原有资源体系，而非直接上 Material"),
    ("后续计划", "补齐新增代码行数、完善测试与文档"),
], size=15)

# 14 结束
s = slide()
text(s, 0.9, 2.6, 11.6, 1.2, ["感谢聆听，请老师批评指正"], size=34, bold=True, color=BLUE,
     align=PP_ALIGN.CENTER)
text(s, 0.9, 3.8, 11.6, 0.8, ["刘旺、黄雅琪    2026 年 12 月"], size=18, color=GREY,
     align=PP_ALIGN.CENTER)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print("saved:", OUT, len(prs.slides.__iter__.__self__._sldIdLst), "slides")
