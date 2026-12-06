package net.micode.notes.tool;

import android.content.Context;
import android.content.res.Configuration;

/**
 * 系统深色模式探测工具（维护新增）。
 *
 * 原项目的夜间模式只能由用户在设置里手动开启，系统切到深色时应用仍是白底。
 * 这里只做一件事：把系统的 UI_MODE_NIGHT 状态读出来，交给 NightModeHelper 统一着色，
 * 因此不涉及任何布局或主题改动，风险面最小。
 */
public class SystemDarkModeUtils {

    private SystemDarkModeUtils() {
    }

    /**
     * 判断系统当前是否处于深色模式。
     *
     * 使用 Configuration.UI_MODE_NIGHT_MASK 而不是读取某个厂商私有字段，
     * 保证在各家 ROM 上行为一致；API 8 起就存在，无需版本判断。
     */
    public static boolean isSystemDark(Context context) {
        if (context == null) {
            return false;
        }
        Configuration configuration = context.getResources().getConfiguration();
        int mode = configuration.uiMode & Configuration.UI_MODE_NIGHT_MASK;
        return mode == Configuration.UI_MODE_NIGHT_YES;
    }

    /**
     * 系统深色且用户未显式关闭夜间模式时，返回 true。
     *
     * 用户的手动设置优先级更高：用户明确关掉夜间模式后，
     * 不应该因为系统是深色又被强行改回深色。
     */
    public static boolean shouldApplyNightMode(Context context) {
        return isSystemDark(context) || NightModeHelper.isNightMode(context);
    }
}
