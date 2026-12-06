# 第 6 周技术博客：把一个 2013 年的 Android 老项目塞进 Gradle 9 里

> 项目：小米便签 MiNote（MiCode/Notes）　成员：刘旺、黄雅琪

## 一、这周干了什么

把下载下来的源码打开了——里面没有 `build.gradle`、没有 `settings.gradle`，只有 `.project`、`.classpath` 和 `AndroidManifest.xml`，典型的 Eclipse/ADT 时代结构。Android Studio 打开它，连"同步"这一步都进不去。

所以我们这周的主要工作不是读代码，而是**先让它能编译、能跑起来**。因为"读不懂一个跑不起来的项目"这句话，我们这周体会得很清楚：没有编译器和模拟器反馈，你对代码的任何判断都只是猜测。

## 二、踩过的五个坑

**坑 1：路径里有中文。** AGP 直接报错拒绝编译。解法是在 `gradle.properties` 里加 `android.overridePathCheck=true`，绕过路径检查。

**坑 2：`<manifest package="...">` 不再被支持。** AGP 8 起要求用 `namespace`，同时凡是带 `intent-filter` 的组件必须显式声明 `android:exported`，否则安装即失败。这个改动看着小，但漏一个组件就起不来。

**坑 3：`Notification.setLatestEventInfo` 已经被删了。** 这个 API 在 API 23 就废弃，后来直接移除。原代码用它构造同步通知，我们改写成 `Notification.Builder` + 通知渠道，顺带给 `PendingIntent` 补上 `FLAG_IMMUTABLE`——targetSdk 31 以上不加这个标志会直接抛异常。

**坑 4：`switch (R.id.xxx)` 编译不过。** 这是最意外的一个。AGP 9 起资源 ID 不再是编译期常量，而 Java 的 `switch` 要求 case 是常量表达式。报错信息是"constant expression required"，指向 5 处菜单点击分发。我们把这些 `switch` 逐一改写为 `if-else` 链，行为完全等价。

**坑 5（自己挖的）：状态栏被挤出屏幕。** 给编辑页加字数统计条时，`ScrollView` 用了 `fill_parent`，把新增的状态栏顶到了屏幕外面，模拟器上根本看不见。改成 `0dip` + `layout_weight=1` 才正常。

## 三、一点体会

以前觉得"技术债"是个抽象的词，这周它变成了具体的东西：**每一个废弃 API，都是一次必须偿还的迁移成本**。原作者写 `setLatestEventInfo` 的时候，那是标准写法；十年后，它变成了必须被替换的障碍。

还有一点：**先用最小改动让它跑起来，再谈重构**。我们一开始想"顺便把架构也理一理"，结果改一处崩一处。后来改成"只做能让它编译和运行的最小修改"，一次只动一个问题、每次改完立刻 `assembleDebug` 验证，效率反而高得多。

## 四、下周计划

- 完成 ui 层与数据层的代码标注（各 2000 行以上）
- 补 UML：用例图、包图、子系统类图
- 开始第一次功能维护：便签字数统计

---

*本文同步提交至仓库 `doc/技术博客/` 目录。*
