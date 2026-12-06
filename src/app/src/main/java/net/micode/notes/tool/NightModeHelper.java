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
import android.content.SharedPreferences;
import android.graphics.Color;
import android.preference.PreferenceManager;
import android.view.View;
import android.view.ViewGroup;
import android.widget.EditText;
import android.widget.TextView;

/**
 * 维护新增类：夜间模式（深色主题）的开关与界面着色助手。
 *
 * <p>设计意图：
 * <ul>
 *     <li>原小米便签只有一个浅色主题，源码中大量界面颜色直接写在布局 XML 与
 *     {@link net.micode.notes.tool.ResourceParser} 中，没有走 Theme 属性，
 *     因此无法通过 {@code setTheme()} 整体切换主题；</li>
 *     <li>为在不破坏原有布局结构的前提下实现深色显示，这里采用“开关集中管理 +
 *     界面渲染后统一遍历着色”的方案：开关状态存于 SharedPreferences（与设置页
 *     的 CheckBoxPreference 共用同一个 key），Activity 在 setContentView 之后
 *     调用 {@link #applyNightMode(View)} 完成着色。</li>
 * </ul>
 *
 * <p>这样做的代价是需要在每个界面入口显式调用一次着色方法，好处是改动范围小、
 * 与原项目的资源体系完全解耦，不会影响便签自身的背景色等既有功能。
 */
public final class NightModeHelper {

    /** 夜间模式开关在 SharedPreferences 中的键，与 preferences.xml 中的 key 保持一致 */
    public static final String PREF_NIGHT_MODE = "pref_night_mode";

    /** 夜间模式下的窗口背景色：近黑色，避免纯黑在 OLED 上对比过强 */
    public static final int NIGHT_BACKGROUND = 0xFF121212;

    /** 夜间模式下的主文本色：浅灰白，比纯白更柔和，长时间阅读不刺眼 */
    public static final int NIGHT_TEXT_PRIMARY = 0xFFE6E6E6;

    /** 夜间模式下的次要文本色：中灰，用于时间、提示等辅助信息 */
    public static final int NIGHT_TEXT_SECONDARY = 0xFF9E9E9E;

    private NightModeHelper() {
        // 工具类不允许实例化
    }

    /**
     * 查询当前是否处于夜间模式。
     *
     * @param context 任意 Context，内部使用默认 SharedPreferences
     * @return true 表示夜间模式已开启
     */
    public static boolean isNightMode(Context context) {
        if (context == null) {
            return false;
        }
        SharedPreferences prefs = PreferenceManager.getDefaultSharedPreferences(context);
        return prefs.getBoolean(PREF_NIGHT_MODE, false);
    }

    /**
     * 设置夜间模式开关状态。
     *
     * @param context  Context
     * @param enabled  true 开启，false 关闭
     */
    public static void setNightMode(Context context, boolean enabled) {
        if (context == null) {
            return;
        }
        PreferenceManager.getDefaultSharedPreferences(context)
                .edit()
                .putBoolean(PREF_NIGHT_MODE, enabled)
                .apply();
    }

    /**
     * 对界面根视图整体着色。
     *
     * <p>实现上采用深度优先遍历：容器设置深色背景，文本控件设置浅色文字，
     * 编辑框额外去掉原有浅色背景（便签正文区原本用的是便签纸颜色）。
     *
     * @param root 界面根视图，一般为 {@code findViewById(android.R.id.content)} 或布局根节点
     */
    public static void applyNightMode(View root) {
        if (root == null) {
            return;
        }
        if (root instanceof ViewGroup) {
            ViewGroup group = (ViewGroup) root;
            // 只给最外层容器换底色，避免把便签内部卡片也刷成黑色
            if (group.getParent() == null || group.getParent() instanceof ViewGroup) {
                group.setBackgroundColor(NIGHT_BACKGROUND);
            }
            for (int i = 0; i < group.getChildCount(); i++) {
                View child = group.getChildAt(i);
                applyNightModeRecursive(child);
            }
        } else {
            applyToWidget(root);
        }
    }

    /**
     * 递归处理子视图：容器继续向下遍历，叶子控件按类型着色。
     *
     * @param view 待处理视图
     */
    private static void applyNightModeRecursive(View view) {
        if (view == null) {
            return;
        }
        if (view instanceof ViewGroup) {
            ViewGroup group = (ViewGroup) view;
            for (int i = 0; i < group.getChildCount(); i++) {
                applyNightModeRecursive(group.getChildAt(i));
            }
            return;
        }
        applyToWidget(view);
    }

    /**
     * 按控件类型设置深色主题下的前景/背景色。
     *
     * @param view 叶子控件
     */
    private static void applyToWidget(View view) {
        if (view instanceof EditText) {
            EditText editor = (EditText) view;
            editor.setTextColor(NIGHT_TEXT_PRIMARY);
            // 便签正文原本是便签纸颜色，夜间模式下统一为透明，露出容器深色底
            editor.setBackgroundColor(Color.TRANSPARENT);
        } else if (view instanceof TextView) {
            TextView text = (TextView) view;
            text.setTextColor(NIGHT_TEXT_PRIMARY);
        }
    }
}
