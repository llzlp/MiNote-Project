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

package net.micode.notes.ui;

import net.micode.notes.tool.SystemDarkModeUtils;
import android.net.Uri;
import net.micode.notes.tool.BackupUtils;
import android.content.ContentValues;
import android.database.Cursor;
import android.app.Activity;
import android.app.AlarmManager;
import android.app.AlertDialog;
import android.app.PendingIntent;
import android.app.SearchManager;
import android.appwidget.AppWidgetManager;
import android.content.ContentUris;
import android.content.Context;
import android.content.DialogInterface;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Paint;
import android.os.Bundle;
import android.preference.PreferenceManager;
import android.text.Editable;
import android.text.Spannable;
import android.text.SpannableString;
import android.text.TextUtils;
import android.text.TextWatcher;
import android.text.format.DateUtils;
import android.text.style.BackgroundColorSpan;
import android.util.Log;
import android.view.LayoutInflater;
import android.view.Menu;
import android.view.MenuItem;
import android.view.MotionEvent;
import android.view.View;
import android.view.View.OnClickListener;
import android.view.WindowManager;
import android.widget.CheckBox;
import android.widget.CompoundButton;
import android.widget.CompoundButton.OnCheckedChangeListener;
import android.widget.EditText;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;

import net.micode.notes.R;
import net.micode.notes.data.Notes;
import net.micode.notes.data.Notes.TextNote;
import net.micode.notes.model.WorkingNote;
import net.micode.notes.model.WorkingNote.NoteSettingChangedListener;
import net.micode.notes.tool.DataUtils;
import net.micode.notes.tool.NightModeHelper;
import net.micode.notes.tool.ResourceParser;
import net.micode.notes.tool.ResourceParser.TextAppearanceResources;
import net.micode.notes.ui.DateTimePickerDialog.OnDateTimeSetListener;
import net.micode.notes.ui.NoteEditText.OnTextViewChangeListener;
import net.micode.notes.widget.NoteWidgetProvider_2x;
import net.micode.notes.widget.NoteWidgetProvider_4x;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Locale;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;


/**
 * 便签编辑界面。
 *
 * 职责：承载单个便签的查看与编辑，包括正文输入、背景色切换、字号切换、清单模式、
 * 时间提醒设置、分享、发送到桌面等；退出时把修改写回数据库并刷新桌面小部件。
 *
 * 设计意图：以 WorkingNote 作为"编辑期的工作副本"，界面只操作这份副本，真正落库
 * 发生在 onPause/saveNote，这样既支持连续编辑又不频繁写库；界面的各种设置
 * （底色、字号、清单模式）都通过监听回调即时反映到 UI，而不必重建 Activity。
 */
public class NoteEditActivity extends Activity implements OnClickListener,
        NoteSettingChangedListener, OnTextViewChangeListener {
    private class HeadViewHolder {
        public TextView tvModified;

        public ImageView ivAlertIcon;

        public TextView tvAlertDate;

        public ImageView ibSetBgColor;
    }

    private static final Map<Integer, Integer> sBgSelectorBtnsMap = new HashMap<Integer, Integer>();
    static {
        sBgSelectorBtnsMap.put(R.id.iv_bg_yellow, ResourceParser.YELLOW);
        sBgSelectorBtnsMap.put(R.id.iv_bg_red, ResourceParser.RED);
        sBgSelectorBtnsMap.put(R.id.iv_bg_blue, ResourceParser.BLUE);
        sBgSelectorBtnsMap.put(R.id.iv_bg_green, ResourceParser.GREEN);
        sBgSelectorBtnsMap.put(R.id.iv_bg_white, ResourceParser.WHITE);
    }

    private static final Map<Integer, Integer> sBgSelectorSelectionMap = new HashMap<Integer, Integer>();
    static {
        sBgSelectorSelectionMap.put(ResourceParser.YELLOW, R.id.iv_bg_yellow_select);
        sBgSelectorSelectionMap.put(ResourceParser.RED, R.id.iv_bg_red_select);
        sBgSelectorSelectionMap.put(ResourceParser.BLUE, R.id.iv_bg_blue_select);
        sBgSelectorSelectionMap.put(ResourceParser.GREEN, R.id.iv_bg_green_select);
        sBgSelectorSelectionMap.put(ResourceParser.WHITE, R.id.iv_bg_white_select);
    }

    private static final Map<Integer, Integer> sFontSizeBtnsMap = new HashMap<Integer, Integer>();
    static {
        sFontSizeBtnsMap.put(R.id.ll_font_large, ResourceParser.TEXT_LARGE);
        sFontSizeBtnsMap.put(R.id.ll_font_small, ResourceParser.TEXT_SMALL);
        sFontSizeBtnsMap.put(R.id.ll_font_normal, ResourceParser.TEXT_MEDIUM);
        sFontSizeBtnsMap.put(R.id.ll_font_super, ResourceParser.TEXT_SUPER);
    }

    private static final Map<Integer, Integer> sFontSelectorSelectionMap = new HashMap<Integer, Integer>();
    static {
        sFontSelectorSelectionMap.put(ResourceParser.TEXT_LARGE, R.id.iv_large_select);
        sFontSelectorSelectionMap.put(ResourceParser.TEXT_SMALL, R.id.iv_small_select);
        sFontSelectorSelectionMap.put(ResourceParser.TEXT_MEDIUM, R.id.iv_medium_select);
        sFontSelectorSelectionMap.put(ResourceParser.TEXT_SUPER, R.id.iv_super_select);
    }

    private static final String TAG = "NoteEditActivity";

    private HeadViewHolder mNoteHeaderHolder;

    private View mHeadViewPanel;

    private View mNoteBgColorSelector;

    private View mFontSizeSelector;

    private EditText mNoteEditor;

    private View mNoteEditorPanel;

    private WorkingNote mWorkingNote;

    private SharedPreferences mSharedPrefs;
    private int mFontSizeId;

    private static final String PREFERENCE_FONT_SIZE = "pref_font_size";

    private static final int SHORTCUT_ICON_TITLE_MAX_LEN = 10;

    public static final String TAG_CHECKED = String.valueOf('\u221A');
    public static final String TAG_UNCHECKED = String.valueOf('\u25A1');

    private LinearLayout mEditTextList;

    private String mUserQuery;    private Pattern mPattern;

    /** 维护新增：编辑页底部状态栏中展示字数统计的控件 */
    private TextView mWordCount;

    /**
     * 当前便签的置顶状态。
     *
     * 置顶只影响列表排序、不影响正文，因此不需要经过 WorkingNote 的保存流程；
     * 打开菜单时读一次库，切换后同步更新内存值，避免菜单标题与数据库不一致。
     */
    private boolean mPinned;

    private static final String[] PINNED_PROJECTION = new String[] {
            Notes.NoteColumns.PINNED
    };

    /** 维护新增：插入时间所使用的格式，精确到分钟，符合用户快速记录时间点的习惯 */
    private static final String TIME_STAMP_PATTERN = "yyyy-MM-dd HH:mm";

    /**
     * 维护新增：监听编辑框内容变化，实时刷新底部状态栏的字数与行数。
     * 采用 TextWatcher 而不是在保存时统计，是为了让用户在输入过程中即时看到篇幅，
     * 便于控制便签长度（例如短信/微博字数限制场景）。
     */
    private final TextWatcher mWordCountWatcher = new TextWatcher() {
        public void beforeTextChanged(CharSequence s, int start, int count, int after) {
        }

        public void onTextChanged(CharSequence s, int start, int before, int count) {
    /**
     * 维护新增：刷新底部状态栏的字数/行数显示。字数口径忽略空格与换行，更贴近中文用户对"字数"的理解。
     */
            updateWordCount(s);
        }

        public void afterTextChanged(Editable s) {
        }
    };

    @Override
    /**
     * 加载便签数据并初始化界面；先根据 Intent 判断是新建还是打开已有便签，失败则直接结束页面。
     */
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        this.setContentView(R.layout.note_edit);

        if (savedInstanceState == null && !initActivityState(getIntent())) {
            finish();
            return;
        }
    /**
     * 集中查找并缓存界面控件、恢复字号偏好、注册监听；把控件初始化收敛到一处，便于维护时定位。
     */
        initResources();

        // 维护新增：编辑页同样遵循夜间模式开关
        // 维护新增：系统切到深色模式时自动套用深色配色，用户手动开关优先级更高
        if (SystemDarkModeUtils.shouldApplyNightMode(this)) {
            NightModeHelper.applyNightMode(getWindow().getDecorView());
            mNoteEditor.setTextColor(NightModeHelper.NIGHT_TEXT_PRIMARY);
        }
    }

    /**
     * Current activity may be killed when the memory is low. Once it is killed, for another time
     * user load this activity, we should restore the former state
     */
    @Override
    protected void onRestoreInstanceState(Bundle savedInstanceState) {
        super.onRestoreInstanceState(savedInstanceState);
        if (savedInstanceState != null && savedInstanceState.containsKey(Intent.EXTRA_UID)) {
            Intent intent = new Intent(Intent.ACTION_VIEW);
            intent.putExtra(Intent.EXTRA_UID, savedInstanceState.getLong(Intent.EXTRA_UID));
            if (!initActivityState(intent)) {
                finish();
                return;
            }
            Log.d(TAG, "Restoring from killed activity");
        }
    }

    private boolean initActivityState(Intent intent) {
        /**
         * If the user specified the {@link Intent#ACTION_VIEW} but not provided with id,
         * then jump to the NotesListActivity
         */
        mWorkingNote = null;
        if (TextUtils.equals(Intent.ACTION_VIEW, intent.getAction())) {
            long noteId = intent.getLongExtra(Intent.EXTRA_UID, 0);
            mUserQuery = "";

            /**
             * Starting from the searched result
             */
            if (intent.hasExtra(SearchManager.EXTRA_DATA_KEY)) {
                noteId = Long.parseLong(intent.getStringExtra(SearchManager.EXTRA_DATA_KEY));
                mUserQuery = intent.getStringExtra(SearchManager.USER_QUERY);
            }

            if (!DataUtils.visibleInNoteDatabase(getContentResolver(), noteId, Notes.TYPE_NOTE)) {
                Intent jump = new Intent(this, NotesListActivity.class);
                startActivity(jump);
                showToast(R.string.error_note_not_exist);
                finish();
                return false;
            } else {
                mWorkingNote = WorkingNote.load(this, noteId);
                if (mWorkingNote == null) {
                    Log.e(TAG, "load note failed with note id" + noteId);
                    finish();
                    return false;
                }
            }
            getWindow().setSoftInputMode(
                    WindowManager.LayoutParams.SOFT_INPUT_STATE_HIDDEN
                            | WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        } else if(TextUtils.equals(Intent.ACTION_INSERT_OR_EDIT, intent.getAction())) {
            // New note
            long folderId = intent.getLongExtra(Notes.INTENT_EXTRA_FOLDER_ID, 0);
            int widgetId = intent.getIntExtra(Notes.INTENT_EXTRA_WIDGET_ID,
                    AppWidgetManager.INVALID_APPWIDGET_ID);
            int widgetType = intent.getIntExtra(Notes.INTENT_EXTRA_WIDGET_TYPE,
                    Notes.TYPE_WIDGET_INVALIDE);
            int bgResId = intent.getIntExtra(Notes.INTENT_EXTRA_BACKGROUND_ID,
                    ResourceParser.getDefaultBgId(this));

            // Parse call-record note
            String phoneNumber = intent.getStringExtra(Intent.EXTRA_PHONE_NUMBER);
            long callDate = intent.getLongExtra(Notes.INTENT_EXTRA_CALL_DATE, 0);
            if (callDate != 0 && phoneNumber != null) {
                if (TextUtils.isEmpty(phoneNumber)) {
                    Log.w(TAG, "The call record number is null");
                }
                long noteId = 0;
                if ((noteId = DataUtils.getNoteIdByPhoneNumberAndCallDate(getContentResolver(),
                        phoneNumber, callDate)) > 0) {
                    mWorkingNote = WorkingNote.load(this, noteId);
                    if (mWorkingNote == null) {
                        Log.e(TAG, "load call note failed with note id" + noteId);
                        finish();
                        return false;
                    }
                } else {
                    mWorkingNote = WorkingNote.createEmptyNote(this, folderId, widgetId,
                            widgetType, bgResId);
                    mWorkingNote.convertToCallNote(phoneNumber, callDate);
                }
            } else {
                mWorkingNote = WorkingNote.createEmptyNote(this, folderId, widgetId, widgetType,
                        bgResId);
            }

            getWindow().setSoftInputMode(
                    WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE
                            | WindowManager.LayoutParams.SOFT_INPUT_STATE_VISIBLE);
        } else {
            Log.e(TAG, "Intent not specified action, should not support");
            finish();
            return false;
        }
        mWorkingNote.setOnSettingStatusChangedListener(this);
        return true;
    }

    @Override
    protected void onResume() {
        super.onResume();
        initNoteScreen();
    }

    private void initNoteScreen() {
        mNoteEditor.setTextAppearance(this, TextAppearanceResources
                .getTexAppearanceResource(mFontSizeId));
        if (mWorkingNote.getCheckListMode() == TextNote.MODE_CHECK_LIST) {
            switchToListMode(mWorkingNote.getContent());
        } else {
            mNoteEditor.setText(getHighlightQueryResult(mWorkingNote.getContent(), mUserQuery));
            mNoteEditor.setSelection(mNoteEditor.getText().length());
        }
        for (Integer id : sBgSelectorSelectionMap.keySet()) {
            findViewById(sBgSelectorSelectionMap.get(id)).setVisibility(View.GONE);
        }
        mHeadViewPanel.setBackgroundResource(mWorkingNote.getTitleBgResId());
        mNoteEditorPanel.setBackgroundResource(mWorkingNote.getBgColorResId());

        mNoteHeaderHolder.tvModified.setText(DateUtils.formatDateTime(this,
                mWorkingNote.getModifiedDate(), DateUtils.FORMAT_SHOW_DATE
                        | DateUtils.FORMAT_NUMERIC_DATE | DateUtils.FORMAT_SHOW_TIME
                        | DateUtils.FORMAT_SHOW_YEAR));

        /**
         * TODO: Add the menu for setting alert. Currently disable it because the DateTimePicker
         * is not ready
         */
        showAlertHeader();
    }

    private void showAlertHeader() {
        if (mWorkingNote.hasClockAlert()) {
            long time = System.currentTimeMillis();
            if (time > mWorkingNote.getAlertDate()) {
                mNoteHeaderHolder.tvAlertDate.setText(R.string.note_alert_expired);
            } else {
                mNoteHeaderHolder.tvAlertDate.setText(DateUtils.getRelativeTimeSpanString(
                        mWorkingNote.getAlertDate(), time, DateUtils.MINUTE_IN_MILLIS));
            }
            mNoteHeaderHolder.tvAlertDate.setVisibility(View.VISIBLE);
            mNoteHeaderHolder.ivAlertIcon.setVisibility(View.VISIBLE);
        } else {
            mNoteHeaderHolder.tvAlertDate.setVisibility(View.GONE);
            mNoteHeaderHolder.ivAlertIcon.setVisibility(View.GONE);
        };
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        initActivityState(intent);
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        /**
         * For new note without note id, we should firstly save it to
         * generate a id. If the editing note is not worth saving, there
         * is no id which is equivalent to create new note
         */
        if (!mWorkingNote.existInDatabase()) {
    /**
     * 把编辑结果写回数据库；内容为空时按空便签处理，避免留下空记录。
     */
            saveNote();
        }
        outState.putLong(Intent.EXTRA_UID, mWorkingNote.getNoteId());
        Log.d(TAG, "Save working note id: " + mWorkingNote.getNoteId() + " onSaveInstanceState");
    }

    @Override
    public boolean dispatchTouchEvent(MotionEvent ev) {
        if (mNoteBgColorSelector.getVisibility() == View.VISIBLE
                && !inRangeOfView(mNoteBgColorSelector, ev)) {
            mNoteBgColorSelector.setVisibility(View.GONE);
            return true;
        }

        if (mFontSizeSelector.getVisibility() == View.VISIBLE
                && !inRangeOfView(mFontSizeSelector, ev)) {
            mFontSizeSelector.setVisibility(View.GONE);
            return true;
        }
        return super.dispatchTouchEvent(ev);
    }

    private boolean inRangeOfView(View view, MotionEvent ev) {
        int []location = new int[2];
        view.getLocationOnScreen(location);
        int x = location[0];
        int y = location[1];
        if (ev.getX() < x
                || ev.getX() > (x + view.getWidth())
                || ev.getY() < y
                || ev.getY() > (y + view.getHeight())) {
                    return false;
                }
        return true;
    }

    private void initResources() {
        mHeadViewPanel = findViewById(R.id.note_title);
        mNoteHeaderHolder = new HeadViewHolder();
        mNoteHeaderHolder.tvModified = (TextView) findViewById(R.id.tv_modified_date);
        mNoteHeaderHolder.ivAlertIcon = (ImageView) findViewById(R.id.iv_alert_icon);
        mNoteHeaderHolder.tvAlertDate = (TextView) findViewById(R.id.tv_alert_date);
        mNoteHeaderHolder.ibSetBgColor = (ImageView) findViewById(R.id.btn_set_bg_color);
        mNoteHeaderHolder.ibSetBgColor.setOnClickListener(this);
        mNoteEditor = (EditText) findViewById(R.id.note_edit_view);
        mNoteEditorPanel = findViewById(R.id.sv_note_edit);
        mNoteBgColorSelector = findViewById(R.id.note_bg_color_selector);
        for (int id : sBgSelectorBtnsMap.keySet()) {
            ImageView iv = (ImageView) findViewById(id);
            iv.setOnClickListener(this);
        }

        mFontSizeSelector = findViewById(R.id.font_size_selector);
        for (int id : sFontSizeBtnsMap.keySet()) {
            View view = findViewById(id);
            view.setOnClickListener(this);
        };
        mSharedPrefs = PreferenceManager.getDefaultSharedPreferences(this);
        mFontSizeId = mSharedPrefs.getInt(PREFERENCE_FONT_SIZE, ResourceParser.BG_DEFAULT_FONT_SIZE);
        /**
         * HACKME: Fix bug of store the resource id in shared preference.
         * The id may larger than the length of resources, in this case,
         * return the {@link ResourceParser#BG_DEFAULT_FONT_SIZE}
         */
        if(mFontSizeId >= TextAppearanceResources.getResourcesSize()) {
            mFontSizeId = ResourceParser.BG_DEFAULT_FONT_SIZE;
        }
        mEditTextList = (LinearLayout) findViewById(R.id.note_edit_list);

        /**
         * 维护新增：初始化底部状态栏（字数统计 + 插入时间按钮）。
         * 放在 initResources 末尾，保证此时 mNoteEditor 已完成初始化，可以安全注册监听。
         */
        mWordCount = (TextView) findViewById(R.id.tv_word_count);
        findViewById(R.id.btn_insert_time).setOnClickListener(this);
        findViewById(R.id.btn_export_md).setOnClickListener(this);
        mNoteEditor.addTextChangedListener(mWordCountWatcher);
        updateWordCount(mNoteEditor.getText());
    }

    /**
     * 维护新增：刷新底部状态栏的字数/行数显示。
     *
     * @param text 当前编辑框中的文本，允许为 null（控件刚创建、尚未加载内容时）
     */
    private void updateWordCount(CharSequence text) {
        if (mWordCount == null) {
            return;
        }
        if (text == null || text.length() == 0) {
            mWordCount.setText(getString(R.string.word_count_empty));
            return;
        }
        // 字数口径：忽略空格与换行后的可见字符数，更贴近中文用户对“字数”的理解
        int charCount = 0;
        int lineCount = 1;
        for (int i = 0; i < text.length(); i++) {
            char c = text.charAt(i);
            if (c == '\n') {
                lineCount++;
            } else if (c != ' ' && c != '\t' && c != '\r') {
                charCount++;
            }
        }
        mWordCount.setText(getString(R.string.word_count_format, charCount, lineCount));
        // 维护新增：超长便签给出颜色提示
        applyWordCountLimitStyle(charCount);
    }

    /**
     * 维护新增：在光标处插入当前系统时间。
     * 使用插入而不是覆盖，是为了不破坏用户已输入的内容；插入后把光标移到时间串之后，
     * 方便用户紧接着继续输入。
     */
    private void insertTimestamp() {
        if (mWorkingNote == null) {
            return;
        }
        Editable editable = mNoteEditor.getText();
        if (editable == null) {
            return;
        }
        String stamp = new SimpleDateFormat(TIME_STAMP_PATTERN, Locale.getDefault())
                .format(new Date());
        int cursor = Math.max(mNoteEditor.getSelectionStart(), 0);
        editable.insert(cursor, stamp);
        mNoteEditor.setSelection(Math.min(cursor + stamp.length(), editable.length()));
        Toast.makeText(this, getString(R.string.insert_time_done, stamp), Toast.LENGTH_SHORT).show();
    }

    @Override
    protected void onPause() {
        super.onPause();
        if(saveNote()) {
            Log.d(TAG, "Note data was saved with length:" + mWorkingNote.getContent().length());
        }
        clearSettingState();
    }

    private void updateWidget() {
        Intent intent = new Intent(AppWidgetManager.ACTION_APPWIDGET_UPDATE);
        if (mWorkingNote.getWidgetType() == Notes.TYPE_WIDGET_2X) {
            intent.setClass(this, NoteWidgetProvider_2x.class);
        } else if (mWorkingNote.getWidgetType() == Notes.TYPE_WIDGET_4X) {
            intent.setClass(this, NoteWidgetProvider_4x.class);
        } else {
            Log.e(TAG, "Unspported widget type");
            return;
        }

        intent.putExtra(AppWidgetManager.EXTRA_APPWIDGET_IDS, new int[] {
            mWorkingNote.getWidgetId()
        });

        sendBroadcast(intent);
        setResult(RESULT_OK, intent);
    }

    public void onClick(View v) {
        int id = v.getId();
        if (id == R.id.btn_set_bg_color) {            mNoteBgColorSelector.setVisibility(View.VISIBLE);
            findViewById(sBgSelectorSelectionMap.get(mWorkingNote.getBgColorId())).setVisibility(View.VISIBLE);
        } else if (id == R.id.btn_insert_time) {
            insertTimestamp();
        } else if (id == R.id.btn_export_md) {
            exportMarkdown();
        } else if (sBgSelectorBtnsMap.containsKey(id)) {
            findViewById(sBgSelectorSelectionMap.get(mWorkingNote.getBgColorId())).setVisibility(
                    View.GONE);
            mWorkingNote.setBgColorId(sBgSelectorBtnsMap.get(id));
            mNoteBgColorSelector.setVisibility(View.GONE);
        } else if (sFontSizeBtnsMap.containsKey(id)) {
            findViewById(sFontSelectorSelectionMap.get(mFontSizeId)).setVisibility(View.GONE);
            mFontSizeId = sFontSizeBtnsMap.get(id);
            mSharedPrefs.edit().putInt(PREFERENCE_FONT_SIZE, mFontSizeId).apply();
            findViewById(sFontSelectorSelectionMap.get(mFontSizeId)).setVisibility(View.VISIBLE);
            if (mWorkingNote.getCheckListMode() == TextNote.MODE_CHECK_LIST) {
                getWorkingText();
                switchToListMode(mWorkingNote.getContent());
            } else {
                mNoteEditor.setTextAppearance(this,
                        TextAppearanceResources.getTexAppearanceResource(mFontSizeId));
            }
            mFontSizeSelector.setVisibility(View.GONE);
        }
    }

    @Override
    public void onBackPressed() {
        if(clearSettingState()) {
            return;
        }

        saveNote();
        super.onBackPressed();
    }

    private boolean clearSettingState() {
        if (mNoteBgColorSelector.getVisibility() == View.VISIBLE) {
            mNoteBgColorSelector.setVisibility(View.GONE);
            return true;
        } else if (mFontSizeSelector.getVisibility() == View.VISIBLE) {
            mFontSizeSelector.setVisibility(View.GONE);
            return true;
        }
        return false;
    }

    public void onBackgroundColorChanged() {
        findViewById(sBgSelectorSelectionMap.get(mWorkingNote.getBgColorId())).setVisibility(
                View.VISIBLE);
        mNoteEditorPanel.setBackgroundResource(mWorkingNote.getBgColorResId());
        mHeadViewPanel.setBackgroundResource(mWorkingNote.getTitleBgResId());
    }

    @Override
    public boolean onPrepareOptionsMenu(Menu menu) {
        if (isFinishing()) {
            return true;
        }
        clearSettingState();
        menu.clear();
        if (mWorkingNote.getFolderId() == Notes.ID_CALL_RECORD_FOLDER) {
            getMenuInflater().inflate(R.menu.call_note_edit, menu);
        } else {
            getMenuInflater().inflate(R.menu.note_edit, menu);
        }
        if (mWorkingNote.getCheckListMode() == TextNote.MODE_CHECK_LIST) {
            menu.findItem(R.id.menu_list_mode).setTitle(R.string.menu_normal_mode);
        } else {
            menu.findItem(R.id.menu_list_mode).setTitle(R.string.menu_list_mode);
        }
        if (mWorkingNote.hasClockAlert()) {
            menu.findItem(R.id.menu_alert).setVisible(false);
        } else {
            menu.findItem(R.id.menu_delete_remind).setVisible(false);
        }
        // 通话记录类型的便签没有置顶项，findItem 可能为空，必须先判空
        // 回收站里的便签只提供“恢复”，置顶与标签对它没有意义
        boolean inTrash = mWorkingNote.getFolderId() == Notes.ID_TRASH_FOLER;
        MenuItem restoreItem = menu.findItem(R.id.menu_restore);
        if (restoreItem != null) {
            restoreItem.setVisible(inTrash);
        }
        MenuItem tagItem = menu.findItem(R.id.menu_set_tag);
        if (tagItem != null) {
            tagItem.setVisible(!inTrash);
        }
        MenuItem pinItem = menu.findItem(R.id.menu_pin);
        if (pinItem != null) {
            refreshPinnedState();
            pinItem.setTitle(mPinned ? R.string.menu_unpin : R.string.menu_pin);
        }
        return true;
    }

    @Override
    public boolean onOptionsItemSelected(MenuItem item) {
        // AGP 9 起 R.id.* 不再是编译期常量，原 switch(item.getItemId()) 无法通过编译，
        // 这里等价改写为 if-else 分支链，行为与原实现完全一致。
        int itemId = item.getItemId();
        if (itemId == R.id.menu_new_note) {
            createNewNote();
        } else if (itemId == R.id.menu_delete) {
            AlertDialog.Builder builder = new AlertDialog.Builder(this);
            builder.setTitle(getString(R.string.alert_title_delete));
            builder.setIcon(android.R.drawable.ic_dialog_alert);
            builder.setMessage(getString(R.string.alert_message_delete_note));
            builder.setPositiveButton(android.R.string.ok,
                    new DialogInterface.OnClickListener() {
                        public void onClick(DialogInterface dialog, int which) {
                            deleteCurrentNote();
                            finish();
                        }
                    });
            builder.setNegativeButton(android.R.string.cancel, null);
            builder.show();
        } else if (itemId == R.id.menu_font_size) {
            mFontSizeSelector.setVisibility(View.VISIBLE);
            findViewById(sFontSelectorSelectionMap.get(mFontSizeId)).setVisibility(View.VISIBLE);
        } else if (itemId == R.id.menu_list_mode) {
            mWorkingNote.setCheckListMode(mWorkingNote.getCheckListMode() == 0 ?
                    TextNote.MODE_CHECK_LIST : 0);
        } else if (itemId == R.id.menu_share) {
            getWorkingText();
            sendTo(this, mWorkingNote.getContent());
        } else if (itemId == R.id.menu_send_to_desktop) {
            sendToDesktop();
        } else if (itemId == R.id.menu_alert) {
    /**
     * 弹出日期时间选择框设置提醒；提醒时间由 AlarmManager 在保存时注册，页面本身不持有定时器。
     */
            setReminder();
        } else if (itemId == R.id.menu_pin) {
            togglePin();
        } else if (itemId == R.id.menu_export_md) {
            exportMarkdown();
        } else if (itemId == R.id.menu_export_html) {
            exportHtml();
        } else if (itemId == R.id.menu_duplicate) {
            duplicateNote();
        } else if (itemId == R.id.menu_note_info) {
            showNoteInfo();
        } else if (itemId == R.id.menu_insert_date) {
            insertDate();
        } else if (itemId == R.id.menu_set_tag) {
            setTag();
        } else if (itemId == R.id.menu_clear_tag) {
            clearTag();
        } else if (itemId == R.id.menu_restore) {
            restoreFromTrash();
        } else if (itemId == R.id.menu_delete_remind) {
            mWorkingNote.setAlertDate(0, false);
        }
        return true;
    }

    private void setReminder() {
        DateTimePickerDialog d = new DateTimePickerDialog(this, System.currentTimeMillis());
        d.setOnDateTimeSetListener(new OnDateTimeSetListener() {
            public void OnDateTimeSet(AlertDialog dialog, long date) {
                mWorkingNote.setAlertDate(date	, true);
            }
        });
        d.show();
    }

    /**
     * Share note to apps that support {@link Intent#ACTION_SEND} action
     * and {@text/plain} type
     */
    private void sendTo(Context context, String info) {
        Intent intent = new Intent(Intent.ACTION_SEND);
        intent.putExtra(Intent.EXTRA_TEXT, info);
        intent.setType("text/plain");
        context.startActivity(intent);
    }

    private void createNewNote() {
        // Firstly, save current editing notes
        saveNote();

        // For safety, start a new NoteEditActivity
        finish();
        Intent intent = new Intent(this, NoteEditActivity.class);
        intent.setAction(Intent.ACTION_INSERT_OR_EDIT);
        intent.putExtra(Notes.INTENT_EXTRA_FOLDER_ID, mWorkingNote.getFolderId());
        startActivity(intent);
    }

    private void deleteCurrentNote() {
        if (mWorkingNote.existInDatabase()) {
            HashSet<Long> ids = new HashSet<Long>();
            long id = mWorkingNote.getNoteId();
            if (id != Notes.ID_ROOT_FOLDER) {
                ids.add(id);
            } else {
                Log.d(TAG, "Wrong note id, should not happen");
            }
            if (!isSyncMode()) {
                if (!DataUtils.batchDeleteNotes(getContentResolver(), ids)) {
                    Log.e(TAG, "Delete Note error");
                }
            } else {
                if (!DataUtils.batchMoveToFolder(getContentResolver(), ids, Notes.ID_TRASH_FOLER)) {
                    Log.e(TAG, "Move notes to trash folder error, should not happens");
                }
            }
        }
        mWorkingNote.markDeleted(true);
    }

    private boolean isSyncMode() {
        return NotesPreferenceActivity.getSyncAccountName(this).trim().length() > 0;
    }

    public void onClockAlertChanged(long date, boolean set) {
        /**
         * User could set clock to an unsaved note, so before setting the
         * alert clock, we should save the note first
         */
        if (!mWorkingNote.existInDatabase()) {
            saveNote();
        }
        if (mWorkingNote.getNoteId() > 0) {
            Intent intent = new Intent(this, AlarmReceiver.class);
            intent.setData(ContentUris.withAppendedId(Notes.CONTENT_NOTE_URI, mWorkingNote.getNoteId()));
            PendingIntent pendingIntent = PendingIntent.getBroadcast(this, 0, intent,
                    PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
            AlarmManager alarmManager = ((AlarmManager) getSystemService(ALARM_SERVICE));
            showAlertHeader();
            if(!set) {
                alarmManager.cancel(pendingIntent);
            } else {
                alarmManager.set(AlarmManager.RTC_WAKEUP, date, pendingIntent);
            }
        } else {
            /**
             * There is the condition that user has input nothing (the note is
             * not worthy saving), we have no note id, remind the user that he
             * should input something
             */
            Log.e(TAG, "Clock alert setting error");
            showToast(R.string.error_note_empty_for_clock);
        }
    }

    public void onWidgetChanged() {
        updateWidget();
    }

    public void onEditTextDelete(int index, String text) {
        int childCount = mEditTextList.getChildCount();
        if (childCount == 1) {
            return;
        }

        for (int i = index + 1; i < childCount; i++) {
            ((NoteEditText) mEditTextList.getChildAt(i).findViewById(R.id.et_edit_text))
                    .setIndex(i - 1);
        }

        mEditTextList.removeViewAt(index);
        NoteEditText edit = null;
        if(index == 0) {
            edit = (NoteEditText) mEditTextList.getChildAt(0).findViewById(
                    R.id.et_edit_text);
        } else {
            edit = (NoteEditText) mEditTextList.getChildAt(index - 1).findViewById(
                    R.id.et_edit_text);
        }
        int length = edit.length();
        edit.append(text);
        edit.requestFocus();
        edit.setSelection(length);
    }

    public void onEditTextEnter(int index, String text) {
        /**
         * Should not happen, check for debug
         */
        if(index > mEditTextList.getChildCount()) {
            Log.e(TAG, "Index out of mEditTextList boundrary, should not happen");
        }

        View view = getListItem(text, index);
        mEditTextList.addView(view, index);
        NoteEditText edit = (NoteEditText) view.findViewById(R.id.et_edit_text);
        edit.requestFocus();
        edit.setSelection(0);
        for (int i = index + 1; i < mEditTextList.getChildCount(); i++) {
            ((NoteEditText) mEditTextList.getChildAt(i).findViewById(R.id.et_edit_text))
                    .setIndex(i);
        }
    }

    private void switchToListMode(String text) {
        mEditTextList.removeAllViews();
        String[] items = text.split("\n");
        int index = 0;
        for (String item : items) {
            if(!TextUtils.isEmpty(item)) {
                mEditTextList.addView(getListItem(item, index));
                index++;
            }
        }
        mEditTextList.addView(getListItem("", index));
        mEditTextList.getChildAt(index).findViewById(R.id.et_edit_text).requestFocus();

        mNoteEditor.setVisibility(View.GONE);
        mEditTextList.setVisibility(View.VISIBLE);
    }

    private Spannable getHighlightQueryResult(String fullText, String userQuery) {
        SpannableString spannable = new SpannableString(fullText == null ? "" : fullText);
        if (!TextUtils.isEmpty(userQuery)) {
            mPattern = Pattern.compile(userQuery);
            Matcher m = mPattern.matcher(fullText);
            int start = 0;
            while (m.find(start)) {
                spannable.setSpan(
                        new BackgroundColorSpan(this.getResources().getColor(
                                R.color.user_query_highlight)), m.start(), m.end(),
                        Spannable.SPAN_INCLUSIVE_EXCLUSIVE);
                start = m.end();
            }
        }
        return spannable;
    }

    private View getListItem(String item, int index) {
        View view = LayoutInflater.from(this).inflate(R.layout.note_edit_list_item, null);
        final NoteEditText edit = (NoteEditText) view.findViewById(R.id.et_edit_text);
        edit.setTextAppearance(this, TextAppearanceResources.getTexAppearanceResource(mFontSizeId));
        CheckBox cb = ((CheckBox) view.findViewById(R.id.cb_edit_item));
        cb.setOnCheckedChangeListener(new OnCheckedChangeListener() {
            public void onCheckedChanged(CompoundButton buttonView, boolean isChecked) {
                if (isChecked) {
                    edit.setPaintFlags(edit.getPaintFlags() | Paint.STRIKE_THRU_TEXT_FLAG);
                } else {
                    edit.setPaintFlags(Paint.ANTI_ALIAS_FLAG | Paint.DEV_KERN_TEXT_FLAG);
                }
            }
        });

        if (item.startsWith(TAG_CHECKED)) {
            cb.setChecked(true);
            edit.setPaintFlags(edit.getPaintFlags() | Paint.STRIKE_THRU_TEXT_FLAG);
            item = item.substring(TAG_CHECKED.length(), item.length()).trim();
        } else if (item.startsWith(TAG_UNCHECKED)) {
            cb.setChecked(false);
            edit.setPaintFlags(Paint.ANTI_ALIAS_FLAG | Paint.DEV_KERN_TEXT_FLAG);
            item = item.substring(TAG_UNCHECKED.length(), item.length()).trim();
        }

        edit.setOnTextViewChangeListener(this);
        edit.setIndex(index);
        edit.setText(getHighlightQueryResult(item, mUserQuery));
        return view;
    }

    public void onTextChange(int index, boolean hasText) {
        if (index >= mEditTextList.getChildCount()) {
            Log.e(TAG, "Wrong index, should not happen");
            return;
        }
        if(hasText) {
            mEditTextList.getChildAt(index).findViewById(R.id.cb_edit_item).setVisibility(View.VISIBLE);
        } else {
            mEditTextList.getChildAt(index).findViewById(R.id.cb_edit_item).setVisibility(View.GONE);
        }
    }

    public void onCheckListModeChanged(int oldMode, int newMode) {
        if (newMode == TextNote.MODE_CHECK_LIST) {
            switchToListMode(mNoteEditor.getText().toString());
        } else {
            if (!getWorkingText()) {
                mWorkingNote.setWorkingText(mWorkingNote.getContent().replace(TAG_UNCHECKED + " ",
                        ""));
            }
            mNoteEditor.setText(getHighlightQueryResult(mWorkingNote.getContent(), mUserQuery));
            mEditTextList.setVisibility(View.GONE);
            mNoteEditor.setVisibility(View.VISIBLE);
        }
    }

    private boolean getWorkingText() {
        boolean hasChecked = false;
        if (mWorkingNote.getCheckListMode() == TextNote.MODE_CHECK_LIST) {
            StringBuilder sb = new StringBuilder();
            for (int i = 0; i < mEditTextList.getChildCount(); i++) {
                View view = mEditTextList.getChildAt(i);
                NoteEditText edit = (NoteEditText) view.findViewById(R.id.et_edit_text);
                if (!TextUtils.isEmpty(edit.getText())) {
                    if (((CheckBox) view.findViewById(R.id.cb_edit_item)).isChecked()) {
                        sb.append(TAG_CHECKED).append(" ").append(edit.getText()).append("\n");
                        hasChecked = true;
                    } else {
                        sb.append(TAG_UNCHECKED).append(" ").append(edit.getText()).append("\n");
                    }
                }
            }
            mWorkingNote.setWorkingText(sb.toString());
        } else {
            mWorkingNote.setWorkingText(mNoteEditor.getText().toString());
        }
        return hasChecked;
    }

    private boolean saveNote() {
        getWorkingText();
        boolean saved = mWorkingNote.saveNote();
        if (saved) {
            /**
             * There are two modes from List view to edit view, open one note,
             * create/edit a node. Opening node requires to the original
             * position in the list when back from edit view, while creating a
             * new node requires to the top of the list. This code
             * {@link #RESULT_OK} is used to identify the create/edit state
             */
            setResult(RESULT_OK);
        }
        return saved;
    }

    private void sendToDesktop() {
        /**
         * Before send message to home, we should make sure that current
         * editing note is exists in databases. So, for new note, firstly
         * save it
         */
        if (!mWorkingNote.existInDatabase()) {
            saveNote();
        }

        if (mWorkingNote.getNoteId() > 0) {
            Intent sender = new Intent();
            Intent shortcutIntent = new Intent(this, NoteEditActivity.class);
            shortcutIntent.setAction(Intent.ACTION_VIEW);
            shortcutIntent.putExtra(Intent.EXTRA_UID, mWorkingNote.getNoteId());
            sender.putExtra(Intent.EXTRA_SHORTCUT_INTENT, shortcutIntent);
            sender.putExtra(Intent.EXTRA_SHORTCUT_NAME,
                    makeShortcutIconTitle(mWorkingNote.getContent()));
            sender.putExtra(Intent.EXTRA_SHORTCUT_ICON_RESOURCE,
                    Intent.ShortcutIconResource.fromContext(this, R.drawable.icon_app));
            sender.putExtra("duplicate", true);
            sender.setAction("com.android.launcher.action.INSTALL_SHORTCUT");
            showToast(R.string.info_note_enter_desktop);
            sendBroadcast(sender);
        } else {
            /**
             * There is the condition that user has input nothing (the note is
             * not worthy saving), we have no note id, remind the user that he
             * should input something
             */
            Log.e(TAG, "Send to desktop error");
            showToast(R.string.error_note_empty_for_send_to_desktop);
        }
    }

    private String makeShortcutIconTitle(String content) {
        content = content.replace(TAG_CHECKED, "");
        content = content.replace(TAG_UNCHECKED, "");
        return content.length() > SHORTCUT_ICON_TITLE_MAX_LEN ? content.substring(0,
                SHORTCUT_ICON_TITLE_MAX_LEN) : content;
    }

    private void showToast(int resId) {
        showToast(resId, Toast.LENGTH_SHORT);
    }

    private void showToast(int resId, int duration) {
        Toast.makeText(this, resId, duration).show();
    }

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
        String snippet = content.replace("\n", " ").trim();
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

    private static final String[] NOTE_INFO_PROJECTION = new String[] {
            Notes.NoteColumns.CREATED_DATE, Notes.NoteColumns.MODIFIED_DATE, Notes.NoteColumns.PINNED
    };

    /**
     * 弹出“便签信息”对话框：字数、行数、段落数、字符数、预计阅读时长、创建与修改时间、置顶状态。
     *
     * 统计在内存里遍历一次正文完成，不查 data 表——正文此时已经在 WorkingNote 中，
     * 再查一次库只会产生一次多余的 IPC。元信息（时间与置顶）才走一次轻量投影查询。
     */
    private void showNoteInfo() {
        getWorkingText();
        String content = mWorkingNote.getContent();
        if (content == null) {
            content = "";
        }
        int chars = content.length();
        int words = 0;
        int lines = 1;
        int paragraphs = 0;
        boolean lastIsBlank = true;
        for (int i = 0; i < chars; i++) {
            char c = content.charAt(i);
            if (c == '\n') {
                lines++;
            }
            if (!Character.isWhitespace(c)) {
                words++;
                lastIsBlank = false;
            } else if (c == '\n' && !lastIsBlank) {
                paragraphs++;
                lastIsBlank = true;
            }
        }
        if (!lastIsBlank) {
            paragraphs++;
        }
        // 按成人阅读约每分钟 300 字估算，至少显示 1 分钟
        int minutes = Math.max(1, (int) Math.ceil(words / 300.0));

        String created = "-";
        String modified = "-";
        Cursor cursor = null;
        try {
            cursor = getContentResolver().query(
                    ContentUris.withAppendedId(Notes.CONTENT_NOTE_URI, mWorkingNote.getNoteId()),
                    NOTE_INFO_PROJECTION, null, null, null);
            if (cursor != null && cursor.moveToFirst()) {
                created = formatDateTime(cursor.getLong(0));
                modified = formatDateTime(cursor.getLong(1));
                mPinned = cursor.getInt(2) == 1;
            }
        } finally {
            if (cursor != null) {
                cursor.close();
            }
        }

        String message = getString(R.string.note_info_format, words, lines, paragraphs, chars, minutes,
                created, modified,
                getString(mPinned ? R.string.note_info_pinned : R.string.note_info_unpinned));
        new AlertDialog.Builder(this)
                .setTitle(R.string.menu_note_info)
                .setMessage(message)
                .setPositiveButton(android.R.string.ok, null)
                .show();
    }

    /**
     * 把毫秒时间戳格式化为 yyyy-MM-dd HH:mm，非法值统一显示为短横线。
     */
    private String formatDateTime(long millis) {
        if (millis <= 0) {
            return "-";
        }
        SimpleDateFormat format = new SimpleDateFormat("yyyy-MM-dd HH:mm", Locale.getDefault());
        return format.format(new Date(millis));
    }

    private static final String[] TAG_PROJECTION = new String[] {
            Notes.NoteColumns.TAG
    };

    private static final String[] ORIGIN_PROJECTION = new String[] {
            Notes.NoteColumns.ORIGIN_PARENT_ID
    };

    /**
     * 弹出设置标签的对话框，输入框预填当前标签，便于在原标签上修改。
     */
    private void setTag() {
        final EditText input = new EditText(this);
        input.setSingleLine(true);
        input.setHint(R.string.tag_hint);
        String current = queryTag();
        if (current != null) {
            input.setText(current);
            input.setSelection(current.length());
        }
        new AlertDialog.Builder(this)
                .setTitle(R.string.menu_set_tag)
                .setView(input)
                .setPositiveButton(android.R.string.ok, new DialogInterface.OnClickListener() {
                    public void onClick(DialogInterface dialog, int which) {
                        saveTag(input.getText().toString());
                    }
                })
                .setNegativeButton(android.R.string.cancel, null)
                .show();
    }

    /**
     * 清除标签：与设置标签共用写入逻辑，传空串即清除。
     */
    private void clearTag() {
        saveTag("");
    }

    /**
     * 写入标签并给出提示。
     *
     * 这里做了三件轻量的规范化：去掉首尾空白、剥掉用户自己输入的 # 前缀、
     * 截断到 12 个字符。规范化的理由是标签要显示在列表与信息框里，
     * 过长会挤掉正文摘要，重复的 # 则会让显示出现“##标签”。
     */
    private void saveTag(String tag) {
        if (mWorkingNote == null || mWorkingNote.getNoteId() <= 0) {
            return;
        }
        String normalized = (tag == null) ? "" : tag.trim();
        if (normalized.startsWith("#")) {
            normalized = normalized.substring(1).trim();
        }
        if (normalized.length() > 12) {
            normalized = normalized.substring(0, 12);
        }
        ContentValues values = new ContentValues();
        values.put(Notes.NoteColumns.TAG, normalized);
        getContentResolver().update(
                ContentUris.withAppendedId(Notes.CONTENT_NOTE_URI, mWorkingNote.getNoteId()),
                values, null, null);
        Toast.makeText(this, normalized.length() == 0 ? getString(R.string.tag_cleared)
                : getString(R.string.tag_saved, normalized), Toast.LENGTH_SHORT).show();
    }

    /**
     * 读取当前便签的标签，只投影一列。
     */
    private String queryTag() {
        if (mWorkingNote == null || mWorkingNote.getNoteId() <= 0) {
            return null;
        }
        Cursor cursor = null;
        try {
            cursor = getContentResolver().query(
                    ContentUris.withAppendedId(Notes.CONTENT_NOTE_URI, mWorkingNote.getNoteId()),
                    TAG_PROJECTION, null, null, null);
            if (cursor != null && cursor.moveToFirst()) {
                return cursor.getString(0);
            }
        } finally {
            if (cursor != null) {
                cursor.close();
            }
        }
        return null;
    }

    /**
     * 把回收站中的便签恢复到它被删除前所在的文件夹。
     *
     * 恢复依据是 origin_parent_id：便签移入回收站时原文件夹会被记录在这里，
     * 因此不需要用户再选一次目标文件夹；如果该字段缺失（历史数据），
     * 退化为恢复到根目录，保证一定能恢复而不是失败。
     */
    private void restoreFromTrash() {
        if (mWorkingNote == null || mWorkingNote.getNoteId() <= 0) {
            return;
        }
        long originParentId = 0;
        Cursor cursor = null;
        try {
            cursor = getContentResolver().query(
                    ContentUris.withAppendedId(Notes.CONTENT_NOTE_URI, mWorkingNote.getNoteId()),
                    ORIGIN_PROJECTION, null, null, null);
            if (cursor != null && cursor.moveToFirst()) {
                originParentId = cursor.getLong(0);
            }
        } finally {
            if (cursor != null) {
                cursor.close();
            }
        }
        if (originParentId <= 0) {
            originParentId = Notes.ID_ROOT_FOLDER;
        }
        ContentValues values = new ContentValues();
        values.put(Notes.NoteColumns.PARENT_ID, originParentId);
        getContentResolver().update(
                ContentUris.withAppendedId(Notes.CONTENT_NOTE_URI, mWorkingNote.getNoteId()),
                values, null, null);
        Toast.makeText(this, R.string.restore_success, Toast.LENGTH_SHORT).show();
        finish();
    }

    private static final int WORD_COUNT_LIMIT = 500;

    /**
     * 字数超过上限时把状态栏文字改为警示色，超过越多颜色越深。
     *
     * 只提示不拦截：便签是随手记录的工具，强行阻止输入会让用户丢内容，
     * 因此这里仅做视觉提醒，输入照常进行。
     */
    private void applyWordCountLimitStyle(int wordCount) {
        if (mWordCount == null) {
            return;
        }
        if (wordCount > WORD_COUNT_LIMIT * 2) {
            mWordCount.setTextColor(0xFFFF3B30);
        } else if (wordCount > WORD_COUNT_LIMIT) {
            mWordCount.setTextColor(0xFFFF9500);
        } else {
            mWordCount.setTextColor(NightModeHelper.isNightMode(this)
                    ? NightModeHelper.NIGHT_TEXT_PRIMARY : 0xFF666666);
        }
    }

    /**
     * 在光标处插入当前日期（yyyy-MM-dd，不带时间）。
     *
     * 与“插入时间”共用 insertTimestamp 的编辑器操作思路：
     * 都通过 Selection 取光标位置后插入字符串，再把光标移到插入内容之后，
     * 保证用户可以继续接着写；区别只是格式粒度不同。
     */
    private void insertDate() {
        if (mNoteEditor == null) {
            return;
        }
        int start = mNoteEditor.getSelectionStart();
        String date = new SimpleDateFormat("yyyy-MM-dd", Locale.getDefault())
                .format(new Date());
        Editable editable = mNoteEditor.getText();
        editable.insert(start, date);
        mNoteEditor.setSelection(start + date.length());
        Toast.makeText(this, getString(R.string.date_inserted, date),
                Toast.LENGTH_SHORT).show();
    }
}
