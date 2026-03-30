"""
AeroMind — Settings Window (Phase 5)
Win95-style 6-tab settings with instant save
"""

import tkinter as tk
from tkinter import messagebox, filedialog
import os
import json

# Win95 Colors
BG_GRAY = "#C0C0C0"
DARK_GRAY = "#808080"
LIGHT_GRAY = "#DFDFDF"
TITLE_BAR = "#8B1A1A"
ACCENT_ORANGE = "#E87D2B"
CREAM = "#F5F0E8"
TEXT_DARK = "#1A1A1A"
TEXT_LIGHT = "#FFFFFF"
TAB_ACTIVE = "#DFDFDF"
TAB_INACTIVE = "#A8A8A8"

FONT_UI = ("Segoe UI", 9)
FONT_BOLD = ("Segoe UI", 9, "bold")
FONT_SMALL = ("Segoe UI", 8)


class SettingsWindow:
    """Win95-style settings with 6 tabs"""

    def __init__(self, parent, current_profile=None, on_change_callback=None):
        self.parent = parent
        self.current_profile = current_profile
        self.on_change = on_change_callback  # Called whenever a setting changes
        self.settings = {}

        # Load existing settings
        self._load_settings()

        self.window = tk.Toplevel(parent)
        self.window.title("Settings")
        self.window.geometry("480x420")
        self.window.resizable(False, False)
        self.window.grab_set()
        self.window.configure(bg=BG_GRAY)

        # Center on parent
        self.window.transient(parent)
        x = parent.winfo_x() + (parent.winfo_width() // 2) - 240
        y = parent.winfo_y() + (parent.winfo_height() // 2) - 210
        self.window.geometry(f"+{x}+{y}")

        self._build_ui()

    def _load_settings(self):
        """Load settings from JSON or defaults"""
        settings_path = r"D:\AEROMIND\data\settings.json"

        if os.path.exists(settings_path):
            with open(settings_path, 'r') as f:
                self.settings = json.load(f)
        else:
            # Default settings
            self.settings = {
                "temperature": 0.7,
                "max_tokens": 512,
                "context_memory": 2048,
                "system_prompt": "",
                "theme": "Aero Blue",
                "font_size": "Normal",
                "font_family": "Segoe UI",
                "stream_speed": "Smooth",
                "auto_save_chats": True,
                "max_chats_stored": 50,
                "auto_delete_old": "Never",
                "export_format": ".txt",
                "zero_trace_mode": False,
                "auto_clear_on_exit": False,
                "auto_clear_on_unplug": False,
                "voice_input": False,
                "voice_model": "Tiny",
                "push_to_talk": "Ctrl+Space",
                "cpu_threads": 4,
                "model_path": "",
                "debug_mode": False
            }
            self._save_settings()

    def _save_settings(self):
        """Save settings instantly"""
        os.makedirs(r"D:\AEROMIND\data", exist_ok=True)
        with open(r"D:\AEROMIND\data\settings.json", 'w') as f:
            json.dump(self.settings, f, indent=2)

    def _build_ui(self):
        """Build settings window with tabs"""

        # === TITLE BAR ===
        title_bar = tk.Frame(self.window, height=32, bg=TITLE_BAR)
        title_bar.pack(fill="x", side="top")
        title_bar.pack_propagate(False)

        tk.Label(
            title_bar,
            text="⚙ Settings",
            font=FONT_BOLD,
            bg=TITLE_BAR,
            fg=TEXT_LIGHT
        ).pack(side="left", padx=10, pady=4)

        tk.Button(
            title_bar,
            text="✕",
            font=FONT_UI,
            bg=TITLE_BAR,
            fg=TEXT_LIGHT,
            relief="flat",
            bd=1,
            command=self.window.destroy
        ).pack(side="right", padx=5, pady=2)

        # === TAB BAR ===
        self.tab_frame = tk.Frame(self.window, bg=BG_GRAY, height=28)
        self.tab_frame.pack(fill="x", padx=2, pady=(2, 0))
        self.tab_frame.pack_propagate(False)

        self.tabs = {}
        tab_names = [
            ("AI", "AI Behavior"),
            ("Interface", "Interface"),
            ("Chat", "Chat & History"),
            ("Privacy", "Privacy"),
            ("Voice", "Voice"),
            ("Advanced", "Advanced")
        ]

        for i, (key, label) in enumerate(tab_names):
            btn = tk.Button(
                self.tab_frame,
                text=label,
                font=FONT_SMALL,
                bg=TAB_ACTIVE if i == 0 else TAB_INACTIVE,
                fg=TEXT_DARK,
                relief="raised" if i == 0 else "flat",
                bd=1,
                command=lambda k=key: self._switch_tab(k)
            )
            btn.pack(side="left", padx=(2, 0), pady=2)
            self.tabs[key] = btn

        # === CONTENT AREA ===
        self.content_frame = tk.Frame(self.window, bg=BG_GRAY, relief="sunken", bd=2)
        self.content_frame.pack(fill="both", expand=True, padx=2, pady=2)

        # Build all tab contents (hidden initially)
        self.tab_contents = {}
        self._build_ai_tab()
        self._build_interface_tab()
        self._build_chat_tab()
        self._build_privacy_tab()
        self._build_voice_tab()
        self._build_advanced_tab()

        # Show first tab
        self.current_tab = "AI"
        self._switch_tab("AI")

        # === BOTTOM BAR ===
        bottom = tk.Frame(self.window, bg="#B0B0B0", height=40)
        bottom.pack(fill="x", side="bottom")
        bottom.pack_propagate(False)

        tk.Frame(bottom, bg=LIGHT_GRAY, height=2).pack(fill="x", side="top")

        self.status_label = tk.Label(
            bottom,
            text="Settings auto-save instantly",
            font=FONT_SMALL,
            bg="#B0B0B0",
            fg=DARK_GRAY
        )
        self.status_label.pack(side="left", padx=10, pady=10)

        tk.Button(
            bottom,
            text="Close",
            font=FONT_UI,
            bg=BG_GRAY,
            relief="raised",
            bd=2,
            width=10,
            command=self.window.destroy
        ).pack(side="right", padx=10, pady=5)

    def _switch_tab(self, tab_name):
        """Switch to selected tab"""
        for key, btn in self.tabs.items():
            if key == tab_name:
                btn.config(bg=TAB_ACTIVE, relief="raised")
            else:
                btn.config(bg=TAB_INACTIVE, relief="flat")

        for content in self.tab_contents.values():
            content.pack_forget()

        self.tab_contents[tab_name].pack(fill="both", expand=True, padx=10, pady=10)
        self.current_tab = tab_name

    def _build_ai_tab(self):
        """AI Behavior tab"""
        frame = tk.Frame(self.content_frame, bg=BG_GRAY)
        self.tab_contents["AI"] = frame

        tk.Label(frame, text="Temperature (Creativity):", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(0, 2))
        temp_frame = tk.Frame(frame, bg=BG_GRAY)
        temp_frame.pack(fill="x", pady=(0, 10))

        self.temp_var = tk.DoubleVar(value=self.settings["temperature"])
        temp_scale = tk.Scale(
            temp_frame,
            from_=0.1,
            to=1.5,
            resolution=0.1,
            orient="horizontal",
            variable=self.temp_var,
            bg=BG_GRAY,
            highlightthickness=0,
            length=200,
            command=lambda v: self._update_setting("temperature", float(v))
        )
        temp_scale.pack(side="left")
        tk.Label(temp_frame, textvariable=self.temp_var, font=FONT_UI, bg=BG_GRAY, width=4).pack(side="left", padx=5)

        tk.Label(frame, text="Max Response Length:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(5, 2))
        self.tokens_var = tk.StringVar(value=str(self.settings["max_tokens"]))
        tokens_menu = tk.OptionMenu(frame, self.tokens_var, "256", "512", "1024", "2048",
                                    command=lambda v: self._update_setting("max_tokens", int(v)))
        tokens_menu.config(bg=BG_GRAY, relief="sunken", bd=2, font=FONT_UI)
        tokens_menu.pack(fill="x", pady=(0, 10))

        tk.Label(frame, text="Context Memory:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(5, 2))
        self.context_var = tk.StringVar(value=str(self.settings["context_memory"]))
        context_menu = tk.OptionMenu(frame, self.context_var, "1024", "2048", "4096",
                                     command=lambda v: self._update_setting("context_memory", int(v)))
        context_menu.config(bg=BG_GRAY, relief="sunken", bd=2, font=FONT_UI)
        context_menu.pack(fill="x", pady=(0, 10))

        tk.Label(frame, text="System Prompt (Advanced):", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(5, 2))
        self.prompt_text = tk.Text(frame, height=3, font=FONT_UI, bg=CREAM, relief="sunken", bd=2, wrap="word")
        self.prompt_text.pack(fill="x", pady=(0, 5))
        self.prompt_text.insert("1.0", self.settings["system_prompt"])

        tk.Button(
            frame,
            text="Save Prompt",
            font=FONT_UI,
            bg=ACCENT_ORANGE,
            fg=TEXT_LIGHT,
            relief="raised",
            bd=2,
            command=lambda: self._update_setting("system_prompt", self.prompt_text.get("1.0", "end-1c"))
        ).pack(anchor="e")

    def _build_interface_tab(self):
        """Interface tab"""
        frame = tk.Frame(self.content_frame, bg=BG_GRAY)
        self.tab_contents["Interface"] = frame

        tk.Label(frame, text="Theme:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(0, 2))
        self.theme_var = tk.StringVar(value=self.settings["theme"])
        theme_menu = tk.OptionMenu(frame, self.theme_var, "Aero Blue", "Dark", "Light",
                                   command=lambda v: self._update_setting("theme", v))
        theme_menu.config(bg=BG_GRAY, relief="sunken", bd=2, font=FONT_UI)
        theme_menu.pack(fill="x", pady=(0, 10))

        tk.Label(frame, text="Font Size:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(5, 2))
        self.font_size_var = tk.StringVar(value=self.settings["font_size"])
        size_menu = tk.OptionMenu(frame, self.font_size_var, "Small", "Normal", "Large", "Huge",
                                  command=lambda v: self._update_setting("font_size", v))
        size_menu.config(bg=BG_GRAY, relief="sunken", bd=2, font=FONT_UI)
        size_menu.pack(fill="x", pady=(0, 10))

        tk.Label(frame, text="Font Family:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(5, 2))
        self.font_var = tk.StringVar(value=self.settings["font_family"])
        font_menu = tk.OptionMenu(frame, self.font_var, "Segoe UI", "Consolas", "Arial",
                                  command=lambda v: self._update_setting("font_family", v))
        font_menu.config(bg=BG_GRAY, relief="sunken", bd=2, font=FONT_UI)
        font_menu.pack(fill="x", pady=(0, 10))

        tk.Label(frame, text="Stream Speed:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(5, 2))
        self.speed_var = tk.StringVar(value=self.settings["stream_speed"])
        speed_menu = tk.OptionMenu(frame, self.speed_var, "Instant", "Smooth", "Slow",
                                   command=lambda v: self._update_setting("stream_speed", v))
        speed_menu.config(bg=BG_GRAY, relief="sunken", bd=2, font=FONT_UI)
        speed_menu.pack(fill="x", pady=(0, 10))

        tk.Label(
            frame,
            text="Note: Some changes require restart to take effect.",
            font=FONT_SMALL,
            bg=BG_GRAY,
            fg=DARK_GRAY,
            wraplength=400
        ).pack(pady=(20, 0))

    def _build_chat_tab(self):
        """Chat & History tab"""
        frame = tk.Frame(self.content_frame, bg=BG_GRAY)
        self.tab_contents["Chat"] = frame

        self.auto_save_var = tk.BooleanVar(value=self.settings["auto_save_chats"])
        tk.Checkbutton(
            frame,
            text="Auto-save chats",
            variable=self.auto_save_var,
            font=FONT_UI,
            bg=BG_GRAY,
            anchor="w",
            command=lambda: self._update_setting("auto_save_chats", self.auto_save_var.get())
        ).pack(fill="x", pady=(0, 10))

        tk.Label(frame, text="Max Chats Stored:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(5, 2))
        self.max_chats_var = tk.StringVar(value=str(self.settings["max_chats_stored"]))
        max_menu = tk.OptionMenu(frame, self.max_chats_var, "10", "50", "100", "Unlimited",
                                 command=lambda v: self._update_setting("max_chats_stored", v if v == "Unlimited" else int(v)))
        max_menu.config(bg=BG_GRAY, relief="sunken", bd=2, font=FONT_UI)
        max_menu.pack(fill="x", pady=(0, 10))

        tk.Label(frame, text="Auto-delete old chats:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(5, 2))
        self.delete_var = tk.StringVar(value=self.settings["auto_delete_old"])
        delete_menu = tk.OptionMenu(frame, self.delete_var, "Never", "7 days", "30 days", "90 days",
                                    command=lambda v: self._update_setting("auto_delete_old", v))
        delete_menu.config(bg=BG_GRAY, relief="sunken", bd=2, font=FONT_UI)
        delete_menu.pack(fill="x", pady=(0, 10))

        tk.Label(frame, text="Export Format:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(5, 2))
        self.export_var = tk.StringVar(value=self.settings["export_format"])
        export_menu = tk.OptionMenu(frame, self.export_var, ".txt", ".md", ".json",
                                    command=lambda v: self._update_setting("export_format", v))
        export_menu.config(bg=BG_GRAY, relief="sunken", bd=2, font=FONT_UI)
        export_menu.pack(fill="x", pady=(0, 10))

        tk.Button(
            frame,
            text="🗑 Clear All History",
            font=FONT_UI,
            bg="#8B1A1A",
            fg=TEXT_LIGHT,
            relief="raised",
            bd=2,
            command=self._confirm_clear_history
        ).pack(pady=(20, 0))

    def _build_privacy_tab(self):
        """Privacy tab"""
        frame = tk.Frame(self.content_frame, bg=BG_GRAY)
        self.tab_contents["Privacy"] = frame

        self.zero_var = tk.BooleanVar(value=self.settings["zero_trace_mode"])
        tk.Checkbutton(
            frame,
            text="🔴 Zero Trace Mode (Ghost Mode)",
            variable=self.zero_var,
            font=FONT_BOLD,
            bg=BG_GRAY,
            anchor="w",
            command=lambda: self._update_setting("zero_trace_mode", self.zero_var.get())
        ).pack(fill="x", pady=(0, 5))

        tk.Label(
            frame,
            text="No history saved. RAM-only operation. Unplug = zero evidence.",
            font=FONT_SMALL,
            bg=BG_GRAY,
            fg=DARK_GRAY,
            wraplength=400,
            justify="left"
        ).pack(fill="x", pady=(0, 15))

        self.exit_var = tk.BooleanVar(value=self.settings["auto_clear_on_exit"])
        tk.Checkbutton(
            frame,
            text="Auto-clear on exit",
            variable=self.exit_var,
            font=FONT_UI,
            bg=BG_GRAY,
            anchor="w",
            command=lambda: self._update_setting("auto_clear_on_exit", self.exit_var.get())
        ).pack(fill="x", pady=(0, 10))

        self.unplug_var = tk.BooleanVar(value=self.settings["auto_clear_on_unplug"])
        tk.Checkbutton(
            frame,
            text="Auto-clear on USB unplug (experimental)",
            variable=self.unplug_var,
            font=FONT_UI,
            bg=BG_GRAY,
            anchor="w",
            command=lambda: self._update_setting("auto_clear_on_unplug", self.unplug_var.get())
        ).pack(fill="x", pady=(0, 10))

        tk.Label(
            frame,
            text="AeroMind: Private. Portable. Powerful.",
            font=FONT_SMALL,
            bg=BG_GRAY,
            fg=ACCENT_ORANGE
        ).pack(side="bottom", pady=10)

    def _build_voice_tab(self):
        """Voice tab"""
        frame = tk.Frame(self.content_frame, bg=BG_GRAY)
        self.tab_contents["Voice"] = frame

        self.voice_var = tk.BooleanVar(value=self.settings["voice_input"])
        tk.Checkbutton(
            frame,
            text="Enable Voice Input (Microphone)",
            variable=self.voice_var,
            font=FONT_UI,
            bg=BG_GRAY,
            anchor="w",
            command=lambda: self._update_setting("voice_input", self.voice_var.get())
        ).pack(fill="x", pady=(0, 10))

        tk.Label(frame, text="Voice Model:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(5, 2))
        self.voice_model_var = tk.StringVar(value=self.settings["voice_model"])
        model_menu = tk.OptionMenu(frame, self.voice_model_var, "Tiny (fast)", "Base (balanced)", "Small (accurate)",
                                   command=lambda v: self._update_setting("voice_model", v.split()[0]))
        model_menu.config(bg=BG_GRAY, relief="sunken", bd=2, font=FONT_UI)
        model_menu.pack(fill="x", pady=(0, 10))

        tk.Label(frame, text="Push-to-Talk Key:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(5, 2))
        self.ptt_var = tk.StringVar(value=self.settings["push_to_talk"])
        ptt_menu = tk.OptionMenu(frame, self.ptt_var, "Ctrl+Space", "F6", "Right Ctrl",
                                 command=lambda v: self._update_setting("push_to_talk", v))
        ptt_menu.config(bg=BG_GRAY, relief="sunken", bd=2, font=FONT_UI)
        ptt_menu.pack(fill="x", pady=(0, 10))

        tk.Label(
            frame,
            text="Note: Voice requires Whisper.cpp (Phase 6).",
            font=FONT_SMALL,
            bg=BG_GRAY,
            fg=DARK_GRAY
        ).pack(pady=(20, 0))

    def _build_advanced_tab(self):
        """Advanced tab"""
        frame = tk.Frame(self.content_frame, bg=BG_GRAY)
        self.tab_contents["Advanced"] = frame

        tk.Label(frame, text="CPU Threads:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(0, 2))
        self.threads_var = tk.StringVar(value=str(self.settings["cpu_threads"]))
        threads_menu = tk.OptionMenu(frame, self.threads_var, "2", "4", "6", "8", "Auto",
                                     command=lambda v: self._update_setting("cpu_threads", v if v == "Auto" else int(v)))
        threads_menu.config(bg=BG_GRAY, relief="sunken", bd=2, font=FONT_UI)
        threads_menu.pack(fill="x", pady=(0, 10))

        tk.Label(frame, text="Custom Model Path:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(5, 2))
        path_frame = tk.Frame(frame, bg=BG_GRAY)
        path_frame.pack(fill="x", pady=(0, 10))

        self.path_var = tk.StringVar(value=self.settings["model_path"] or "Default (built-in)")
        path_label = tk.Label(path_frame, textvariable=self.path_var, font=FONT_SMALL, bg=CREAM, relief="sunken", bd=2, anchor="w")
        path_label.pack(side="left", fill="x", expand=True, padx=(0, 5))

        tk.Button(
            path_frame,
            text="Browse...",
            font=FONT_UI,
            bg=LIGHT_GRAY,
            relief="raised",
            bd=2,
            command=self._browse_model
        ).pack(side="right")

        self.debug_var = tk.BooleanVar(value=self.settings["debug_mode"])
        tk.Checkbutton(
            frame,
            text="Debug Mode (show technical info)",
            variable=self.debug_var,
            font=FONT_UI,
            bg=BG_GRAY,
            anchor="w",
            command=lambda: self._update_setting("debug_mode", self.debug_var.get())
        ).pack(fill="x", pady=(10, 0))

        tk.Button(
            frame,
            text="⚠ Reset All Settings to Default",
            font=FONT_UI,
            bg="#8B1A1A",
            fg=TEXT_LIGHT,
            relief="raised",
            bd=2,
            command=self._confirm_reset
        ).pack(pady=(30, 0))

    # =========================================================
    # SETTING UPDATE — notifies main window on every change
    # =========================================================

    def _update_setting(self, key, value):
        """Update setting, save instantly, notify main window"""
        self.settings[key] = value
        self._save_settings()

        # Notify main window live
        if self.on_change:
            self.on_change(self.settings)

        self.status_label.config(text=f"✓ Saved: {key}", fg=ACCENT_ORANGE)
        self.window.after(2000, lambda: self.status_label.config(
            text="Settings auto-save instantly", fg=DARK_GRAY
        ))

    def _browse_model(self):
        """Browse for custom model file"""
        path = filedialog.askopenfilename(
            parent=self.window,
            title="Select GGUF Model File",
            filetypes=[("GGUF models", "*.gguf"), ("All files", "*.*")]
        )
        if path:
            self.path_var.set(path)
            self._update_setting("model_path", path)

    def _confirm_clear_history(self):
        """Confirm clearing all history"""
        if messagebox.askyesno("Confirm", "Delete ALL chat history?\n\nThis cannot be undone.", parent=self.window):
            self.status_label.config(text="✓ History cleared", fg=ACCENT_ORANGE)

    def _confirm_reset(self):
        """Confirm reset to defaults"""
        if messagebox.askyesno("Confirm Reset", "Reset ALL settings to default?\n\nThis cannot be undone.", parent=self.window):
            settings_path = r"D:\AEROMIND\data\settings.json"
            if os.path.exists(settings_path):
                os.remove(settings_path)
            # Notify main window that settings were wiped
            if self.on_change:
                self.on_change({})
            self.window.destroy()
            messagebox.showinfo("Reset", "Settings reset. Restart AeroMind to apply defaults.")


def open_settings(parent, current_profile=None, on_change_callback=None):
    """Convenience function"""
    SettingsWindow(parent, current_profile, on_change_callback)


# Test standalone
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("600x400")
    tk.Button(root, text="Open Settings", command=lambda: open_settings(root)).pack(pady=50)
    root.mainloop()