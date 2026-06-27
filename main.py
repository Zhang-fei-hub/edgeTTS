"""
AI配音工坊 — 主程序
===================
跨平台桌面配音工具，基于微软 Edge TTS 免费接口。
支持 Windows / Mac / Linux / Android / iOS。

技术栈: Kivy + KivyMD (Material Design)
"""

from __future__ import annotations

import os
import sys
import subprocess
import platform
import webbrowser
import shutil
from pathlib import Path

# ── Kivy 配置（必须在导入 kivy 之前） ──────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from kivy.config import Config
Config.set("kivy", "window_icon", os.path.join(SCRIPT_DIR, "assets", "icon.png"))
Config.set("graphics", "width", "520")
Config.set("graphics", "height", "800")
Config.set("graphics", "minimum_width", "400")
Config.set("graphics", "minimum_height", "600")
Config.set("kivy", "exit_on_escape", "0")

# ── 中文字体设置（必须在 Kivy widget 创建之前） ─────────
def _find_cjk_font() -> str | None:
    """查找系统上的中文字体（跨平台）。"""
    system = platform.system()
    if system == "Windows":
        candidates = [
            r"C:\Windows\Fonts\simhei.ttf",     # 黑体 (TTF，兼容性最好)
            r"C:\Windows\Fonts\simkai.ttf",     # 楷体 (TTF)
            r"C:\Windows\Fonts\STKAITI.TTF",   # 华文楷体 (TTF)
            r"C:\Windows\Fonts\simsun.ttc",     # 宋体 (TTC 备选)
            r"C:\Windows\Fonts\msyh.ttc",      # 微软雅黑 (TTC 备选)
        ]
    elif system == "Darwin":
        candidates = [
            "/System/Library/Fonts/PingFang.ttc",
            "/System/Library/Fonts/STHeiti Light.ttc",
            "/System/Library/Fonts/Hiragino Sans GB.ttc",
        ]
    else:  # Linux / Android
        candidates = [
            "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
            "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
        ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None

_CJK_FONT_PATH = _find_cjk_font()

from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.utils import get_color_from_hex

from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton, MDFillRoundFlatButton, MDTextButton
from kivymd.uix.card import MDCard
from kivymd.uix.chip import MDChip
from kivymd.uix.label import MDLabel
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.progressbar import MDProgressBar
from kivymd.uix.slider import MDSlider
from kivymd.uix.textfield import MDTextField
from kivymd.uix.toolbar import MDTopAppBar
# ── 中文字体注册（必须在 KivyMD 导入之后，覆盖其默认字体） ─
if _CJK_FONT_PATH:
    from kivy.core.text import LabelBase
    from kivy.logger import Logger
    # KivyMD 注册了 5 个 Roboto 字体族，必须全部覆盖
    for font_name in ("Roboto", "RobotoThin", "RobotoLight", "RobotoMedium", "RobotoBlack"):
        LabelBase.register(
            name=font_name,
            fn_regular=_CJK_FONT_PATH,
            fn_bold=_CJK_FONT_PATH,
            fn_italic=_CJK_FONT_PATH,
            fn_bolditalic=_CJK_FONT_PATH,
        )
    Logger.info(f"Font: CJK font loaded: {_CJK_FONT_PATH} (5 families)")
else:
    from kivy.logger import Logger
    Logger.warning("Font: No CJK font found, Chinese may display as tofu")

from voice_library import (
    VOICES, LANGUAGES, get_voices, get_voice_display_names,
    get_default_voice, get_voice_short_name, find_voice,
)
from tts_engine import SynthesisThread, get_audio_duration

# ─────────────────────────────────────────────────────
# 颜色常量
# ─────────────────────────────────────────────────────
BG_DARK = get_color_from_hex("#1E1E24")
BG_CARD = get_color_from_hex("#282830")
BG_INPUT = get_color_from_hex("#1A1A1E")
PRIMARY = get_color_from_hex("#009688")
ACCENT = get_color_from_hex("#4DB6AC")
TEXT_PRIMARY = (1, 1, 1, 0.87)
TEXT_SECONDARY = (1, 1, 1, 0.54)
CHIP_BG = (0, 0.6, 0.6, 0.3)

# ─────────────────────────────────────────────────────
# 输出目录
# ─────────────────────────────────────────────────────
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ─────────────────────────────────────────────────────
# 主界面
# ─────────────────────────────────────────────────────
class VoiceForgeApp(MDApp):
    """AI 配音工坊 主应用"""

    _current_voice = None
    _output_file = None
    _synth_thread = None
    _progress_event = None
    _lang_menu = None
    _voice_menu = None
    # ── 构建界面 ───────────────────────────────────
    def build(self):
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Teal"
        self.title = "AI 智能配音工坊"

        # 根布局
        root = MDBoxLayout(orientation="vertical", md_bg_color=BG_DARK)

        # ── 顶部工具栏 ─────────────────────────────
        toolbar = MDTopAppBar(title="AI 智能配音工坊")
        toolbar.md_bg_color = get_color_from_hex("#1A1A1E")
        toolbar.specific_text_color = TEXT_PRIMARY
        toolbar.right_action_items = []
        root.add_widget(toolbar)

        # ── 可滚动内容 ─────────────────────────────
        scroll = ScrollView(do_scroll_x=False, bar_width=4)
        self.content = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            padding=[dp(16), dp(8), dp(16), dp(24)],
            spacing=dp(16),
        )
        scroll.add_widget(self.content)
        root.add_widget(scroll)

        # ── 1. 输入文本卡片 ──────────────────────────
        self._build_input_card()
        # ── 2. 选择人声卡片 ──────────────────────────
        self._build_voice_card()
        # ── 3. 声音参数卡片 ──────────────────────────
        self._build_params_card()
        # ── 4. 生成按钮 ─────────────────────────────
        self._build_generate_button()
        # ── 进度条 ─────────────────────────────────
        self._build_progress()
        # ── 5. 结果卡片 ─────────────────────────────
        self._build_result_card()
        # ── 状态栏 ─────────────────────────────────
        self._build_status()

        # 初始化
        self._current_voice = get_default_voice()
        self._update_voice_display()
        self._build_lang_menu()
        self._build_voice_menu("中文")

        return root

    # ── 子组件构建 ────────────────────────────────
    def _section_title(self, text: str) -> MDLabel:
        return MDLabel(
            text=text,
            font_style="H6",
            theme_text_color="Primary",
            adaptive_height=True,
            size_hint_y=None,
            height=dp(32),
        )

    def _build_input_card(self):
        card = MDCard(
            md_bg_color=BG_CARD,
            radius=[16],
            padding=[dp(16), dp(12), dp(16), dp(16)],
            size_hint_y=None,
            height=dp(150),
        )
        box = MDBoxLayout(orientation="vertical", spacing=dp(8))
        box.add_widget(self._section_title("📝 输入文本"))

        self.text_input = MDTextField(
            hint_text="请输入或粘贴要配音的文字...",
            multiline=True,
            max_height=dp(210),
            fill_color_normal=BG_INPUT,
            line_color_focus=PRIMARY,
        )
        box.add_widget(self.text_input)

        # 底部行：字数 + 按钮
        bottom = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing=dp(12),
            padding=[0, dp(8), 0, 0],
        )
        self.char_label = MDLabel(
            text="字数: 0",
            theme_text_color="Secondary",
            font_style="Caption",
            adaptive_width=True,
        )
        bottom.add_widget(self.char_label)
        bottom.add_widget(Widget())  # spacer

        clear_btn = MDTextButton(text="清空", theme_text_color="Secondary")
        clear_btn.bind(on_release=lambda _: self.clear_text())
        bottom.add_widget(clear_btn)

        import_btn = MDTextButton(text="导入文件", theme_text_color="Secondary")
        import_btn.bind(on_release=lambda _: self.import_file())
        bottom.add_widget(import_btn)

        box.add_widget(bottom)

        card.add_widget(box)
        self.content.add_widget(card)

        # 绑定文本变化
        self.text_input.bind(text=self._on_text_change)

    def _build_voice_card(self):
        card = MDCard(
            md_bg_color=BG_CARD,
            radius=[16],
            padding=[dp(16), dp(12), dp(16), dp(16)],
            size_hint_y=None,
            height=dp(200),
        )
        box = MDBoxLayout(orientation="vertical", spacing=dp(8))
        box.add_widget(self._section_title("🎤 选择人声"))

        # ── 语言选择器（用按钮代替 TextField，避免弹出键盘） ──
        self.lang_selector = MDRaisedButton(
            text="中文  ▾",
            md_bg_color=BG_INPUT,
            theme_text_color="Primary",
            size_hint=(1, None),
            height=dp(48),
            elevation=0,
            _radius=dp(8),
        )
        self.lang_selector.bind(on_release=self._on_lang_selector_press)
        box.add_widget(self.lang_selector)

        # ── 人声选择器（用按钮代替 TextField，避免弹出键盘） ──
        self.voice_selector = MDRaisedButton(
            text="晓晓 · 温柔女声  ▾",
            md_bg_color=BG_INPUT,
            theme_text_color="Primary",
            size_hint=(1, None),
            height=dp(48),
            elevation=0,
            _radius=dp(8),
        )
        self.voice_selector.bind(on_release=self._on_voice_selector_press)
        box.add_widget(self.voice_selector)

        # 风格标签容器
        self.tags_box = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing=dp(8),
            padding=[0, dp(4), 0, 0],
        )
        box.add_widget(self.tags_box)

        # 描述
        self.voice_desc = MDLabel(
            text="",
            theme_text_color="Secondary",
            font_style="Caption",
            adaptive_height=True,
            size_hint_y=None,
            height=dp(36),
        )
        box.add_widget(self.voice_desc)

        card.add_widget(box)
        self.content.add_widget(card)

    def _build_params_card(self):
        card = MDCard(
            md_bg_color=BG_CARD,
            radius=[16],
            padding=[dp(16), dp(16), dp(16), dp(16)],
            size_hint_y=None,
            height=dp(180),
        )
        box = MDBoxLayout(orientation="vertical", spacing=dp(20))
        box.add_widget(self._section_title("⚙️ 声音参数"))

        # ── 语速行：标签 [-] 滑块 [+] 数值 ──
        rate_row = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing=dp(6),
        )
        rate_row.add_widget(MDLabel(
            text="语速", theme_text_color="Primary",
            adaptive_width=True, size_hint_x=None, width=dp(36),
        ))
        rate_minus = MDIconButton(icon="minus", theme_text_color="Secondary", icon_size=dp(18))
        rate_minus.bind(on_release=lambda _: self._adjust_rate(-1))
        rate_row.add_widget(rate_minus)
        self.rate_slider = MDSlider(value=0, min=-50, max=50, step=1, hint=True)
        self.rate_slider.bind(value=self._on_rate_change)
        rate_row.add_widget(self.rate_slider)
        rate_plus = MDIconButton(icon="plus", theme_text_color="Secondary", icon_size=dp(18))
        rate_plus.bind(on_release=lambda _: self._adjust_rate(1))
        rate_row.add_widget(rate_plus)
        self.rate_label = MDLabel(
            text="+0%", theme_text_color="Secondary",
            adaptive_width=True, size_hint_x=None, halign="right",
        )
        rate_row.add_widget(self.rate_label)
        box.add_widget(rate_row)

        # ── 音调行：标签 [-] 滑块 [+] 数值 ──
        pitch_row = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing=dp(6),
        )
        pitch_row.add_widget(MDLabel(
            text="音调", theme_text_color="Primary",
            adaptive_width=True, size_hint_x=None, width=dp(36),
        ))
        pitch_minus = MDIconButton(icon="minus", theme_text_color="Secondary", icon_size=dp(18))
        pitch_minus.bind(on_release=lambda _: self._adjust_pitch(-1))
        pitch_row.add_widget(pitch_minus)
        self.pitch_slider = MDSlider(value=0, min=-20, max=20, step=1, hint=True)
        self.pitch_slider.bind(value=self._on_pitch_change)
        pitch_row.add_widget(self.pitch_slider)
        pitch_plus = MDIconButton(icon="plus", theme_text_color="Secondary", icon_size=dp(18))
        pitch_plus.bind(on_release=lambda _: self._adjust_pitch(1))
        pitch_row.add_widget(pitch_plus)
        self.pitch_label = MDLabel(
            text="+0Hz", theme_text_color="Secondary",
            adaptive_width=True, size_hint_x=None, halign="right",
        )
        pitch_row.add_widget(self.pitch_label)
        box.add_widget(pitch_row)

        card.add_widget(box)
        self.content.add_widget(card)

    def _build_generate_button(self):
        self.generate_btn = MDFillRoundFlatButton(
            text="🎬 生成配音",
            font_style="Button",
            md_bg_color=PRIMARY,
            size_hint=(1, None),
            height=dp(56),
        )
        self.generate_btn.bind(on_release=lambda _: self.generate_audio())
        self.content.add_widget(self.generate_btn)

    def _build_progress(self):
        self.progress_bar = MDProgressBar(value=0, size_hint_y=None, height=dp(4))
        self.content.add_widget(self.progress_bar)

    def _build_result_card(self):
        card = MDCard(
            md_bg_color=BG_CARD,
            radius=[16],
            padding=[dp(16), dp(12), dp(16), dp(16)],
            size_hint_y=None,
            height=dp(200),
        )
        box = MDBoxLayout(orientation="vertical", spacing=dp(8))
        box.add_widget(self._section_title("📁 生成结果"))

        btn_row = MDBoxLayout(orientation="horizontal", spacing=dp(12), adaptive_height=True)

        self.play_btn = MDRaisedButton(text="▶ 试听", md_bg_color=PRIMARY)
        self.play_btn.bind(on_release=lambda _: self.play_audio())
        self.play_btn.disabled = True
        btn_row.add_widget(self.play_btn)

        self.export_btn = MDFlatButton(text="💾 导出MP3", text_color=PRIMARY)
        self.export_btn.bind(on_release=lambda _: self.export_audio())
        self.export_btn.disabled = True
        btn_row.add_widget(self.export_btn)

        btn_row.add_widget(Widget())  # spacer

        self.duration_label = MDLabel(
            text="--:--",
            theme_text_color="Secondary",
            font_style="H6",
            adaptive_width=True,
        )
        btn_row.add_widget(self.duration_label)
        box.add_widget(btn_row)

        self.output_path_label = MDLabel(
            text="",
            theme_text_color="Secondary",
            font_style="Caption",
            adaptive_height=True,
            text_color=ACCENT,
        )
        box.add_widget(self.output_path_label)

        card.add_widget(box)
        self.content.add_widget(card)

    def _build_status(self):
        self.status_label = MDLabel(
            text="就绪",
            theme_text_color="Secondary",
            font_style="Caption",
            adaptive_height=True,
            halign="center",
        )
        self.content.add_widget(self.status_label)

    # ── 语言/人声菜单 ─────────────────────────────
    def _build_lang_menu(self):
        menu_items = []
        for lang in ["全部"] + LANGUAGES:
            menu_items.append({
                "text": lang,
                "viewclass": "OneLineListItem",
                "on_release": lambda x=lang: self._on_lang_select(x),
            })
        self._lang_menu = MDDropdownMenu(
            caller=self.lang_selector,
            items=menu_items,
            width_mult=4,
        )

    def _build_voice_menu(self, language: str):
        voices = get_voices(language)
        menu_items = []
        for v in voices:
            text = v["display_name"]
            secondary = f"{v['gender']} · {' · '.join(v['style_tags'][:2])}"
            menu_items.append({
                "text": text,
                "secondary_text": secondary,
                "viewclass": "OneLineListItem",
                "on_release": lambda x=v["display_name"]: self._on_voice_select(x),
            })
        self._voice_menu = MDDropdownMenu(
            caller=self.voice_selector,
            items=menu_items,
            width_mult=5,
        )

    def _on_lang_selector_press(self, instance):
        if self._lang_menu:
            self._lang_menu.open()

    def _on_voice_selector_press(self, instance):
        if self._voice_menu:
            self._voice_menu.open()

    def _on_lang_select(self, lang: str):
        self.lang_selector.text = f"{lang}  ▾"
        if self._lang_menu:
            self._lang_menu.dismiss()
        self._build_voice_menu(lang)
        voices = get_voices(lang)
        if voices:
            current = self.voice_selector.text.replace("  ▾", "")
            if not any(v["display_name"] == current for v in voices):
                self.voice_selector.text = f"{voices[0]['display_name']}  ▾"
                self._current_voice = voices[0]
                self._update_voice_display()

    def _on_voice_select(self, display_name: str):
        self.voice_selector.text = f"{display_name}  ▾"
        if self._voice_menu:
            self._voice_menu.dismiss()
        voice = find_voice(display_name)
        if voice:
            self._current_voice = voice
            self._update_voice_display()

    def _update_voice_display(self):
        if not self._current_voice:
            return
        v = self._current_voice
        self.voice_desc.text = v["description"]
        self.tags_box.clear_widgets()
        for tag in v["style_tags"]:
            chip = MDChip(md_bg_color=CHIP_BG, radius=[8])
            chip.text = tag
            self.tags_box.add_widget(chip)

    # ── 文本操作 ──────────────────────────────────
    def clear_text(self):
        self.text_input.text = ""
        self.char_label.text = "字数: 0"

    def import_file(self):
        # 跨平台文件选择：优先 tkinter，其次 plyer，最后手动输入
        try:
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk()
            root.withdraw()
            root.attributes("-topmost", True)
            file_path = filedialog.askopenfilename(
                title="选择文本文件",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            )
            root.destroy()
            if file_path:
                self._load_file(file_path)
        except Exception:
            try:
                # 尝试 plyer 文件选择器（Android / iOS / Linux）
                from plyer import filechooser
                result = filechooser.open_file(
                    title="选择文本文件",
                    filters=[("Text files", "*.txt")],
                )
                if result and len(result) > 0:
                    self._load_file(result[0])
            except Exception:
                # 最后的回退：提示用户手动输入
                self._set_status("文件选择不可用，请直接粘贴文本")

    def _load_file(self, file_path: str):
        try:
            with open(file_path, encoding="utf-8") as f:
                content = f.read()
            content = content[:10000]
            self.text_input.text = content
            self._set_status(f"已导入: {os.path.basename(file_path)}")
        except Exception as e:
            self._set_status(f"读取文件失败: {e}")

    def _on_text_change(self, instance, value):
        self.char_label.text = f"字数: {len(value)}"

    # ── 参数 ──────────────────────────────────────
    def _on_rate_change(self, instance, value):
        v = int(value)
        sign = "+" if v >= 0 else ""
        self.rate_label.text = f"{sign}{v}%"

    def _on_pitch_change(self, instance, value):
        v = int(value)
        sign = "+" if v >= 0 else ""
        self.pitch_label.text = f"{sign}{v}Hz"

    def _adjust_rate(self, delta: int):
        """通过 +/- 按钮微调语速。"""
        new_val = max(-50, min(50, int(self.rate_slider.value) + delta))
        self.rate_slider.value = new_val

    def _adjust_pitch(self, delta: int):
        """通过 +/- 按钮微调音调。"""
        new_val = max(-20, min(20, int(self.pitch_slider.value) + delta))
        self.pitch_slider.value = new_val

    # ── 合成 ──────────────────────────────────────
    def generate_audio(self):
        text = self.text_input.text.strip()
        if not text:
            self._set_status("请先输入文本！")
            return

        voice = self._current_voice["short_name"] if self._current_voice else "zh-CN-XiaoxiaoNeural"
        rate_val = int(self.rate_slider.value)
        pitch_val = int(self.pitch_slider.value)
        rate = f"{'+' if rate_val >= 0 else ''}{rate_val}%"
        pitch = f"{'+' if pitch_val >= 0 else ''}{pitch_val}Hz"

        output_filename = f"voiceforge_{abs(hash(text)) % 99999}.mp3"
        output_path = os.path.join(OUTPUT_DIR, output_filename)

        self.generate_btn.disabled = True
        self.play_btn.disabled = True
        self.export_btn.disabled = True
        self.progress_bar.value = 0
        self._set_status("正在合成中...")

        self._synth_thread = SynthesisThread(text, voice, rate, pitch, output_path)
        self._synth_thread.start()

        # 轮询进度
        self._progress_event = Clock.schedule_interval(self._check_progress, 0.3)

    def _check_progress(self, dt):
        if self._synth_thread is None:
            return False

        t = self._synth_thread
        self.progress_bar.value = int(t.progress * 100)
        self._set_status(t.status_text)

        if t.error:
            self._set_status(f"合成失败: {t.error}")
            self.generate_btn.disabled = False
            self._synth_thread = None
            return False

        if t.finished:
            self._output_file = t.output_path
            self.generate_btn.disabled = False
            self.play_btn.disabled = False
            self.export_btn.disabled = False
            self.progress_bar.value = 100

            try:
                duration = get_audio_duration(self._output_file)
                mins = int(duration // 60)
                secs = int(duration % 60)
                self.duration_label.text = f"{mins}:{secs:02d}"
                self._set_status(f"合成完成！时长 {mins}分{secs}秒")
            except Exception:
                self.duration_label.text = "--:--"
                self._set_status("合成完成！")

            self.output_path_label.text = self._output_file
            self._synth_thread = None
            return False

        return True

    # ── 试听/导出 ─────────────────────────────────
    def play_audio(self):
        if not self._output_file or not os.path.exists(self._output_file):
            self._set_status("没有可试听的音频，请先生成")
            return
        self._set_status("正在播放...")
        try:
            system = platform.system()
            if system == "Windows":
                os.startfile(self._output_file)
            elif system == "Darwin":
                subprocess.run(["open", self._output_file], check=False)
            else:
                subprocess.run(["xdg-open", self._output_file], check=False)
        except Exception as e:
            try:
                webbrowser.open(f"file://{self._output_file}")
            except Exception:
                self._set_status(f"无法播放: {e}")

    def export_audio(self):
        if not self._output_file or not os.path.exists(self._output_file):
            self._set_status("没有可导出的音频，请先生成")
            return
        try:
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk()
            root.withdraw()
            root.attributes("-topmost", True)
            dest = filedialog.asksaveasfilename(
                title="导出 MP3",
                defaultextension=".mp3",
                filetypes=[("MP3 Audio", "*.mp3")],
                initialfile="配音.mp3",
            )
            root.destroy()
            if dest:
                shutil.copy2(self._output_file, dest)
                self._set_status(f"已导出到: {dest}")
        except Exception:
            try:
                from plyer import filechooser
                dest = filechooser.save_file(
                    title="导出 MP3",
                    filename="配音.mp3",
                    filters=[("MP3 Audio", "*.mp3")],
                )
                if dest and len(dest) > 0:
                    shutil.copy2(self._output_file, dest[0])
                    self._set_status(f"已导出到: {dest[0]}")
            except Exception:
                try:
                    # 回退：直接打开输出目录
                    system = platform.system()
                    if system == "Windows":
                        os.startfile(OUTPUT_DIR)
                    elif system == "Darwin":
                        subprocess.run(["open", OUTPUT_DIR], check=False)
                    else:
                        subprocess.run(["xdg-open", OUTPUT_DIR], check=False)
                    self._set_status(f"导出对话框不可用，已打开输出文件夹: {OUTPUT_DIR}")
                except Exception:
                    self._set_status(f"导出失败，文件位于: {self._output_file}")

    # ── 状态栏 ────────────────────────────────────
    def _set_status(self, text: str):
        self.status_label.text = text


# ─────────────────────────────────────────────────────
# 入口
# ─────────────────────────────────────────────────────
if __name__ == "__main__":
    VoiceForgeApp().run()
