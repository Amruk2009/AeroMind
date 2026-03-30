"""
AeroMind — Main Window with Real Mistral 7B (Phase 3 — Profile Chat Storage)
"""

import tkinter as tk
from tkinter import messagebox
import os
import sys
import threading
import json
import time

# Add parent to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Colors
BG_GRAY = "#C0C0C0"
DARK_GRAY = "#808080"
LIGHT_GRAY = "#DFDFDF"
TITLE_BAR = "#8B1A1A"
ACCENT_ORANGE = "#E87D2B"
CREAM = "#F5F0E8"
TEXT_DARK = "#1A1A1A"
TEXT_LIGHT = "#FFFFFF"
SIDEBAR_GRAY = "#A8A8A8"

# Fonts
FONT_UI = ("Segoe UI", 9)
FONT_CHAT = ("Segoe UI", 10)
FONT_TITLE = ("Segoe UI", 11, "bold")
FONT_SMALL = ("Segoe UI", 8)


class AeroMindMainWindow:
    def __init__(self, root, engine=None):
        self.root = root
        self.root.title("AeroMind")
        self.root.geometry("900x650")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_GRAY)

        # State
        self.sidebar_expanded = True
        self.sidebar_width = 200
        self.collapsed_width = 28
        self.current_profile = "Default"
        self.current_mode = "Personal"
        self.is_generating = False
        self.current_chat_id = None
        self.chat_ids = []  # Parallel list to track IDs alongside chat_list

        # Load settings from disk
        self.settings = self._load_settings()

        # Engine passed from splash screen
        self.engine = engine
        self.model_ready = engine is not None

        self._build_ui()

    def _build_ui(self):
        """Build complete Win95-style interface"""

        # === CUSTOM TITLE BAR ===
        self.title_bar = tk.Frame(self.root, height=32, bg=TITLE_BAR)
        self.title_bar.pack(fill="x", side="top")
        self.title_bar.pack_propagate(False)

        # Left: Logo + AeroMind
        self.logo_label = tk.Label(
            self.title_bar,
            text="✦ AeroMind",
            font=FONT_TITLE,
            bg=TITLE_BAR,
            fg=TEXT_LIGHT
        )
        self.logo_label.pack(side="left", padx=10, pady=4)

        # Center: Profile name
        self.profile_label = tk.Label(
            self.title_bar,
            text=f"{self.current_profile} — {self.current_mode} Mode",
            font=FONT_UI,
            bg=TITLE_BAR,
            fg=CREAM
        )
        self.profile_label.pack(side="left", padx=20, pady=4)

        # Right: Export button + window controls
        self.export_btn = tk.Button(
            self.title_bar,
            text="💾",
            font=FONT_UI,
            bg=ACCENT_ORANGE,
            fg=TEXT_LIGHT,
            relief="raised",
            bd=2,
            command=self._export_chat
        )
        self.export_btn.pack(side="right", padx=2, pady=3)

        # Minimize/Maximize/Close
        for symbol in ["—", "□", "✕"]:
            btn = tk.Button(
                self.title_bar,
                text=symbol,
                font=FONT_UI,
                bg=TITLE_BAR,
                fg=TEXT_LIGHT,
                relief="flat",
                bd=1,
                width=3
            )
            btn.pack(side="right", padx=1, pady=3)
            if symbol == "✕":
                btn.config(command=self.root.quit)

        # === MAIN CONTENT AREA ===
        self.content_frame = tk.Frame(self.root, bg=BG_GRAY)
        self.content_frame.pack(fill="both", expand=True)

        # === LEFT SIDEBAR ===
        self.sidebar = tk.Frame(
            self.content_frame,
            width=self.sidebar_width,
            bg=SIDEBAR_GRAY
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.sidebar_inner = tk.Frame(self.sidebar, bg=SIDEBAR_GRAY)
        self.sidebar_inner.pack(fill="both", expand=True, padx=2, pady=2)

        # Sidebar header
        self.sidebar_header = tk.Frame(self.sidebar_inner, bg=SIDEBAR_GRAY, height=30)
        self.sidebar_header.pack(fill="x", pady=(0, 5))
        self.sidebar_header.pack_propagate(False)

        self.collapse_btn = tk.Button(
            self.sidebar_header,
            text="◀",
            font=FONT_SMALL,
            bg=SIDEBAR_GRAY,
            fg=TEXT_DARK,
            relief="raised",
            bd=1,
            width=3,
            command=self._toggle_sidebar
        )
        self.collapse_btn.pack(side="right", padx=2, pady=2)

        self.chats_label = tk.Label(
            self.sidebar_header,
            text="☰ Chats",
            font=FONT_UI,
            bg=SIDEBAR_GRAY,
            fg=TEXT_DARK,
            anchor="w"
        )
        self.chats_label.pack(side="left", padx=5, pady=4)

        # New Chat button
        self.new_chat_btn = tk.Button(
            self.sidebar_inner,
            text="+ New Chat",
            font=FONT_UI,
            bg=ACCENT_ORANGE,
            fg=TEXT_LIGHT,
            relief="raised",
            bd=2,
            command=self._new_chat
        )
        self.new_chat_btn.pack(fill="x", padx=5, pady=5)

        # Chat history list
        self.chat_list_frame = tk.Frame(self.sidebar_inner, bg=SIDEBAR_GRAY)
        self.chat_list_frame.pack(fill="both", expand=True, padx=5, pady=5)

        self.chat_scroll = tk.Scrollbar(self.chat_list_frame)
        self.chat_scroll.pack(side="right", fill="y")

        self.chat_list = tk.Listbox(
            self.chat_list_frame,
            bg=SIDEBAR_GRAY,
            fg=TEXT_DARK,
            font=FONT_UI,
            relief="sunken",
            bd=2,
            highlightthickness=0,
            selectbackground=ACCENT_ORANGE,
            selectforeground=TEXT_LIGHT,
            yscrollcommand=self.chat_scroll.set
        )
        self.chat_list.pack(fill="both", expand=True)
        self.chat_scroll.config(command=self.chat_list.yview)

        self.chat_list.bind("<Double-Button-1>", self._rename_chat)
        self.chat_list.bind("<<ListboxSelect>>", self._on_chat_selected)

        # Load chats for current profile (empty on first launch)
        self.chat_ids = []
        self._load_chat_list()

        # === MAIN CHAT AREA ===
        self.chat_area = tk.Frame(self.content_frame, bg=BG_GRAY)
        self.chat_area.pack(side="left", fill="both", expand=True)

        # Chat canvas
        self.chat_canvas_frame = tk.Frame(self.chat_area, bg=BG_GRAY)
        self.chat_canvas_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.chat_canvas = tk.Canvas(
            self.chat_canvas_frame,
            bg=BG_GRAY,
            highlightthickness=0
        )
        self.chat_canvas.pack(side="left", fill="both", expand=True)

        self.chat_scrollbar = tk.Scrollbar(
            self.chat_canvas_frame,
            command=self.chat_canvas.yview
        )
        self.chat_scrollbar.pack(side="right", fill="y")
        self.chat_canvas.config(yscrollcommand=self.chat_scrollbar.set)

        # Messages frame
        self.messages_frame = tk.Frame(self.chat_canvas, bg=BG_GRAY)
        self.canvas_window = self.chat_canvas.create_window(
            (0, 0),
            window=self.messages_frame,
            anchor="nw",
            width=680
        )

        self.messages_frame.bind("<Configure>", self._on_frame_configure)

        # === BOTTOM INPUT AREA ===
        self.input_frame = tk.Frame(self.chat_area, height=60, bg=BG_GRAY)
        self.input_frame.pack(fill="x", side="bottom", padx=10, pady=(0, 10))
        self.input_frame.pack_propagate(False)

        self.input_inner = tk.Frame(self.input_frame, bg=BG_GRAY)
        self.input_inner.pack(fill="both", expand=True, padx=2, pady=2)
        self._apply_bevel(self.input_inner, "raised")

        # Toolbar buttons
        self.toolbar_frame = tk.Frame(self.input_inner, bg=BG_GRAY)
        self.toolbar_frame.pack(side="left", padx=5, pady=5)

        self.settings_btn = tk.Button(
            self.toolbar_frame,
            text="⚙️",
            font=("Segoe UI", 12),
            bg=BG_GRAY,
            relief="raised",
            bd=2,
            command=self._open_settings
        )
        self.settings_btn.pack(side="left", padx=2)

        self.profile_btn = tk.Button(
            self.toolbar_frame,
            text="👤",
            font=("Segoe UI", 12),
            bg=BG_GRAY,
            relief="raised",
            bd=2,
            command=self._open_profile_selector
        )
        self.profile_btn.pack(side="left", padx=2)

        self.wipe_btn = tk.Button(
            self.toolbar_frame,
            text="☠️",
            font=("Segoe UI", 12),
            bg=DARK_GRAY,
            fg=TEXT_LIGHT,
            relief="raised",
            bd=2,
            command=self._wipe_all
        )
        self.wipe_btn.pack(side="left", padx=2)

        # Input field
        self.input_field = tk.Text(
            self.input_inner,
            height=2,
            font=FONT_CHAT,
            bg=CREAM,
            fg=TEXT_DARK,
            relief="sunken",
            bd=2,
            wrap="word"
        )
        self.input_field.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        self.input_field.bind("<Return>", self._on_enter)
        self.input_field.bind("<Shift-Return>", lambda e: None)

        # Mic button (disabled)
        self.mic_btn = tk.Button(
            self.input_inner,
            text="🎤",
            font=("Segoe UI", 12),
            bg=BG_GRAY,
            relief="raised",
            bd=2,
            state="disabled"
        )
        self.mic_btn.pack(side="left", padx=2, pady=5)

        # Send button
        self.send_btn = tk.Button(
            self.input_inner,
            text="Send ▶",
            font=FONT_UI,
            bg=ACCENT_ORANGE,
            fg=TEXT_LIGHT,
            relief="raised",
            bd=2,
            width=10,
            command=self._send_message
        )
        self.send_btn.pack(side="right", padx=5, pady=5)

        # Stop button (hidden initially)
        self.stop_btn = tk.Button(
            self.input_inner,
            text="⏹ Stop",
            font=FONT_UI,
            bg="#8B1A1A",
            fg=TEXT_LIGHT,
            relief="raised",
            bd=2,
            width=10,
            command=self._stop_generation
        )

        # Model error warning
        if not self.model_ready:
            self._add_system_message("⚠ AI Model not loaded. Check console for errors.")

    # =========================================================
    # BEVEL + FRAME HELPERS
    # =========================================================

    def _load_settings(self):
        """Load settings from JSON"""
        settings_path = r"D:\AEROMIND\data\settings.json"
        if os.path.exists(settings_path):
            try:
                with open(settings_path, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def _apply_bevel(self, widget, style="raised", bg=BG_GRAY):
        """Apply Win95 bevel effect"""
        widget.configure(
            bg=bg,
            relief=style,
            bd=2,
            highlightbackground=LIGHT_GRAY if style == "raised" else DARK_GRAY,
            highlightcolor=DARK_GRAY if style == "raised" else LIGHT_GRAY
        )
        return widget

    def _on_frame_configure(self, event=None):
        self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all"))

    # =========================================================
    # SIDEBAR
    # =========================================================

    def _toggle_sidebar(self):
        if self.sidebar_expanded:
            self.sidebar.config(width=self.collapsed_width)
            self.collapse_btn.config(text="▶")
            self.chats_label.pack_forget()
            self.new_chat_btn.pack_forget()
            self.chat_list_frame.pack_forget()
        else:
            self.sidebar.config(width=self.sidebar_width)
            self.collapse_btn.config(text="◀")
            self.chats_label.pack(side="left", padx=5, pady=4)
            self.new_chat_btn.pack(fill="x", padx=5, pady=5)
            self.chat_list_frame.pack(fill="both", expand=True, padx=5, pady=5)

        self.sidebar_expanded = not self.sidebar_expanded

    def _on_chat_selected(self, event):
        """Load selected chat on listbox selection"""
        selection = self.chat_list.curselection()
        if not selection:
            return
        index = selection[0]
        if index < len(self.chat_ids):
            chat_id = self.chat_ids[index]
            if chat_id != self.current_chat_id:
                self._load_chat_messages(chat_id)

    # =========================================================
    # INPUT / SEND
    # =========================================================

    def _on_enter(self, event):
        if not event.state & 0x1:
            self._send_message()
            return "break"
        return None

    def _send_message(self):
        """Send message to REAL Mistral 7B"""
        if self.is_generating or not self.model_ready:
            return

        text = self.input_field.get("1.0", "end-1c").strip()
        if not text:
            return

        self.input_field.delete("1.0", "end")
        self._add_user_bubble(text)

        # Auto-create chat and title from first message
        if not hasattr(self, 'current_chat_id') or not self.current_chat_id:
            self._new_chat()
            preview = text[:30] + "..." if len(text) > 30 else text
            self.chat_list.delete(0)
            self.chat_list.insert(0, preview)
            if self.chat_ids:
                self.chat_ids[0] = self.current_chat_id
                self._save_chat(self.chat_ids[0], preview, [])

        # Save user message to disk
        self._append_message_to_chat("user", text)

        # Switch to Stop button
        self._show_stop_button()

        # Start generation
        self.is_generating = True
        self.engine.reset_stop()
        self.current_ai_bubble = self._create_ai_bubble_placeholder()

        thread = threading.Thread(target=self._generate_stream, args=(text,))
        thread.daemon = True
        thread.start()

    def _show_stop_button(self):
        """Show Stop button, hide Send"""
        self.send_btn.pack_forget()
        self.stop_btn.pack(side="right", padx=5, pady=5)

    def _show_send_button(self):
        """Show Send button, hide Stop"""
        self.stop_btn.pack_forget()
        self.send_btn.pack(side="right", padx=5, pady=5)

    # =========================================================
    # AI STREAMING
    # =========================================================

    def _generate_stream(self, message):
        """Stream AI response with live settings"""
        full_text = ""
        try:
            for token_text, is_done in self.engine.chat_stream(
                message,
                max_tokens=self.settings.get("max_tokens", 512),
                temperature=self.settings.get("temperature", 0.7),
                system_prompt=self.settings.get("system_prompt", "")
            ):
                full_text = token_text
                self.root.after(0, lambda t=full_text: self._update_ai_bubble(t))
                if is_done:
                    break
        except Exception as e:
            self.root.after(0, lambda: self._add_system_message(f"Error: {str(e)}"))
        finally:
            # Save completed AI response to disk
            if full_text:
                self._append_message_to_chat("ai", full_text)

            self.is_generating = False
            self.root.after(0, self._show_send_button)

    def _create_ai_bubble_placeholder(self):
        """Create empty AI bubble for streaming"""
        bubble_frame = tk.Frame(self.messages_frame, bg=BG_GRAY)
        bubble_frame.pack(fill="x", padx=10, pady=5, anchor="w")

        label = tk.Label(
            bubble_frame,
            text="AeroMind ✦",
            font=FONT_SMALL,
            bg=BG_GRAY,
            fg=TITLE_BAR
        )
        label.pack(anchor="w", padx=5)

        bubble = tk.Label(
            bubble_frame,
            text="Thinking...",
            font=FONT_CHAT,
            bg=CREAM,
            fg=TEXT_DARK,
            relief="sunken",
            bd=2,
            padx=8,
            pady=8,
            wraplength=500,
            justify="left"
        )
        bubble.pack(anchor="w")

        self._scroll_to_bottom()
        return bubble

    def _update_ai_bubble(self, text):
        """Update AI bubble during streaming"""
        if hasattr(self, 'current_ai_bubble'):
            self.current_ai_bubble.config(text=text)
            self._scroll_to_bottom()

    def _stop_generation(self):
        """Stop AI generation"""
        if self.is_generating and self.engine:
            self.engine.stop()
            self._add_system_message("⏹ Generation stopped by user.")

    # =========================================================
    # CHAT BUBBLES
    # =========================================================

    def _add_user_bubble(self, text):
        """Add user message bubble"""
        bubble_frame = tk.Frame(self.messages_frame, bg=BG_GRAY)
        bubble_frame.pack(fill="x", padx=10, pady=5, anchor="e")

        label = tk.Label(
            bubble_frame,
            text="You",
            font=FONT_SMALL,
            bg=BG_GRAY,
            fg=ACCENT_ORANGE
        )
        label.pack(anchor="e", padx=5)

        bubble = tk.Label(
            bubble_frame,
            text=text,
            font=FONT_CHAT,
            bg="#E8D5BC",
            fg=TEXT_DARK,
            relief="solid",
            bd=2,
            padx=8,
            pady=8,
            wraplength=500,
            justify="left"
        )
        bubble.pack(anchor="e")
        self._scroll_to_bottom()

    def _add_ai_bubble_static(self, text):
        """Add AI bubble without streaming (for loading history)"""
        bubble_frame = tk.Frame(self.messages_frame, bg=BG_GRAY)
        bubble_frame.pack(fill="x", padx=10, pady=5, anchor="w")

        label = tk.Label(
            bubble_frame,
            text="AeroMind ✦",
            font=FONT_SMALL,
            bg=BG_GRAY,
            fg=TITLE_BAR
        )
        label.pack(anchor="w", padx=5)

        bubble = tk.Label(
            bubble_frame,
            text=text,
            font=FONT_CHAT,
            bg=CREAM,
            fg=TEXT_DARK,
            relief="sunken",
            bd=2,
            padx=8,
            pady=8,
            wraplength=500,
            justify="left"
        )
        bubble.pack(anchor="w")
        self._scroll_to_bottom()

    def _add_system_message(self, text):
        """Add gray system message"""
        label = tk.Label(
            self.messages_frame,
            text=text,
            font=("Segoe UI", 8, "italic"),
            bg=BG_GRAY,
            fg=DARK_GRAY,
        )
        label.pack(fill="x", padx=10, pady=2)
        self._scroll_to_bottom()

    def _scroll_to_bottom(self):
        """Scroll chat to bottom"""
        self.messages_frame.update_idletasks()
        self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all"))
        self.chat_canvas.yview_moveto(1.0)

    # =========================================================
    # PROFILE-SPECIFIC CHAT STORAGE
    # =========================================================

    def _get_profile_chats_dir(self):
        """Get chat directory for current profile"""
        safe_name = "".join(
            c for c in self.current_profile if c.isalnum() or c in (' ', '-', '_')
        ).rstrip()
        safe_name = safe_name.replace(' ', '_')
        return os.path.join(r"D:\AEROMIND\data\chats", safe_name)

    def _save_chat(self, chat_id, title, messages):
        """Save chat to JSON file"""
        chats_dir = self._get_profile_chats_dir()
        os.makedirs(chats_dir, exist_ok=True)

        chat_data = {
            "id": chat_id,
            "title": title,
            "profile": self.current_profile,
            "created": time.strftime("%Y-%m-%d %H:%M"),
            "messages": messages
        }

        filepath = os.path.join(chats_dir, f"{chat_id}.json")
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(chat_data, f, indent=2, ensure_ascii=False)

    def _append_message_to_chat(self, role, content):
        """Append message to current chat file"""
        if not hasattr(self, 'current_chat_id') or not self.current_chat_id:
            self._new_chat()

        chats_dir = self._get_profile_chats_dir()
        filepath = os.path.join(chats_dir, f"{self.current_chat_id}.json")

        # Load existing or create skeleton
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                chat_data = json.load(f)
        else:
            chat_data = {
                "id": self.current_chat_id,
                "title": "Chat",
                "profile": self.current_profile,
                "created": time.strftime("%Y-%m-%d %H:%M"),
                "messages": []
            }

        chat_data["messages"].append({
            "role": role,
            "content": content,
            "time": time.strftime("%H:%M")
        })

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(chat_data, f, indent=2, ensure_ascii=False)

    def _load_chat_list(self):
        """Load chat list for current profile"""
        self.chat_list.delete(0, 'end')
        self.chat_ids = []

        chats_dir = self._get_profile_chats_dir()
        if not os.path.exists(chats_dir):
            return

        # Collect all chat files
        chat_files = []
        for filename in os.listdir(chats_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(chats_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        chat_data = json.load(f)
                    chat_files.append((filepath, chat_data))
                except Exception:
                    continue  # Skip corrupted files silently

        # Sort newest first by file modification time
        chat_files.sort(key=lambda x: os.path.getmtime(x[0]), reverse=True)

        for filepath, chat_data in chat_files:
            title = chat_data.get('title', 'Untitled')
            chat_id = chat_data.get('id', os.path.basename(filepath)[:-5])
            self.chat_list.insert('end', title)
            self.chat_ids.append(chat_id)

    def _load_chat_messages(self, chat_id):
        """Load and display messages from a saved chat"""
        chats_dir = self._get_profile_chats_dir()
        filepath = os.path.join(chats_dir, f"{chat_id}.json")

        if not os.path.exists(filepath):
            return

        # Clear current display
        for widget in self.messages_frame.winfo_children():
            widget.destroy()

        with open(filepath, 'r', encoding='utf-8') as f:
            chat_data = json.load(f)

        for msg in chat_data.get('messages', []):
            if msg['role'] == 'user':
                self._add_user_bubble(msg['content'])
            elif msg['role'] == 'ai':
                self._add_ai_bubble_static(msg['content'])

        self.current_chat_id = chat_id

    # =========================================================
    # CHAT MANAGEMENT
    # =========================================================

    def _new_chat(self):
        """Create new chat for current profile"""
        chat_id = f"chat_{int(time.time())}"
        chat_title = "New Chat [Today]"

        # Save empty chat file to disk
        self._save_chat(chat_id, chat_title, [])

        # Add to sidebar at top
        self.chat_list.insert(0, chat_title)
        self.chat_ids.insert(0, chat_id)

        # Clear chat display
        for widget in self.messages_frame.winfo_children():
            widget.destroy()

        self.current_chat_id = chat_id

    def _rename_chat(self, event):
        """Rename chat on double-click"""
        selection = self.chat_list.curselection()
        if not selection:
            return

        index = selection[0]
        current_name = self.chat_list.get(index)

        dialog = tk.Toplevel(self.root)
        dialog.title("Rename Chat")
        dialog.geometry("300x100")
        dialog.resizable(False, False)
        dialog.grab_set()

        tk.Label(dialog, text="New name:", font=FONT_UI).pack(pady=5)
        entry = tk.Entry(dialog, font=FONT_UI, width=30)
        entry.pack(pady=5)
        entry.insert(0, current_name)
        entry.select_range(0, "end")
        entry.focus()

        def save():
            new_name = entry.get().strip()
            if new_name and index < len(self.chat_ids):
                self.chat_list.delete(index)
                self.chat_list.insert(index, new_name)

                # Update title in JSON file too
                chat_id = self.chat_ids[index]
                chats_dir = self._get_profile_chats_dir()
                filepath = os.path.join(chats_dir, f"{chat_id}.json")
                if os.path.exists(filepath):
                    try:
                        with open(filepath, 'r', encoding='utf-8') as f:
                            chat_data = json.load(f)
                        chat_data['title'] = new_name
                        with open(filepath, 'w', encoding='utf-8') as f:
                            json.dump(chat_data, f, indent=2, ensure_ascii=False)
                    except Exception:
                        pass

            dialog.destroy()

        tk.Button(dialog, text="Save", command=save, bg=ACCENT_ORANGE, fg=TEXT_LIGHT).pack(pady=5)

    def _export_chat(self):
        messagebox.showinfo("Export", "Chat exported to Desktop (placeholder)")

    def _wipe_all(self):
        if messagebox.askyesno("Confirm Delete", "Delete ALL chat history? This cannot be undone."):
            self.chat_list.delete(0, "end")
            self.chat_ids = []
            self.current_chat_id = None
            for widget in self.messages_frame.winfo_children():
                widget.destroy()
            messagebox.showinfo("Deleted", "All history wiped.")

    # =========================================================
    # SETTINGS
    # =========================================================

    def _open_settings(self):
        """Open settings window"""
        try:
            from gui.settings_window import open_settings
        except ImportError:
            from settings_window import open_settings

        def on_settings_change(new_settings):
            self.settings = new_settings
            # Push new settings to engine live if it supports it
            if self.engine and hasattr(self.engine, 'settings'):
                self.engine.settings = new_settings

        open_settings(self.root, self.current_profile, on_settings_change)

    # =========================================================
    # PROFILE SELECTOR
    # =========================================================

    def _open_profile_selector(self):
        """Open profile selector popup"""
        from gui.profile_selector import open_profile_selector
        open_profile_selector(self.root, self._on_profile_selected)

    def _on_profile_selected(self, profile):
        """Handle profile selection — load their chats and clear screen"""
        self.current_profile = profile['name']
        self.current_mode = profile['mode']

        # Update title bar
        self.profile_label.config(
            text=f"{profile['name']} — {profile['mode']} Mode"
        )

        # Reset current chat
        self.current_chat_id = None

        # Load this profile's chat list from disk
        self._load_chat_list()

        # Clear chat display
        for widget in self.messages_frame.winfo_children():
            widget.destroy()

        self._add_system_message(
            f"👤 Switched to {profile['name']} ({profile['mode']} Mode)"
        )

        # Show hint if no chats yet
        if self.chat_list.size() == 0:
            self._add_system_message("No chats yet. Click '+ New Chat' to start.")

        # TODO: Load profile memory into AI context (Phase 4)


def main():
    """Entry point — shows splash first, then main window"""
    import sys
    sys.path.insert(0, r"D:\AEROMIND\src")

    loaded_engine = [None]

    def on_splash_complete(engine):
        loaded_engine[0] = engine

    from gui.splash_screen import show_splash
    show_splash(on_splash_complete)

    root = tk.Tk()
    app = AeroMindMainWindow(root, loaded_engine[0])
    root.mainloop()


if __name__ == "__main__":
    main()