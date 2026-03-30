"""
AeroMind — Profile Selector (Phase 3)
Win95-style profile grid with create/edit/delete
"""

import tkinter as tk
from tkinter import filedialog, messagebox
import os
import json
import time

# Win95 Colors
BG_GRAY = "#C0C0C0"
DARK_GRAY = "#808080"
LIGHT_GRAY = "#DFDFDF"
TITLE_BAR = "#8B1A1A"
ACCENT_ORANGE = "#E87D2B"
CREAM = "#F5F0E8"
TEXT_DARK = "#1A1A1A"
TEXT_LIGHT = "#FFFFFF"
CARD_DEFAULT = "#C0C0C0"
CARD_SELECTED = "#DFDFDF"

FONT_UI = ("Segoe UI", 9)
FONT_BOLD = ("Segoe UI", 9, "bold")
FONT_NAME = ("Segoe UI", 10, "bold")
FONT_AVATAR = ("Segoe UI", 28)
FONT_SMALL = ("Segoe UI", 8)

# Default profiles
DEFAULT_PROFILES = [
    {
        "id": "default_human",
        "name": "Human",
        "avatar_emoji": "👤",
        "avatar_image": None,
        "mode": "Personal",
        "deletable": False,
        "memory": {}
    }
]


class ProfileSelector:
    def __init__(self, parent, on_select_callback):
        self.parent = parent
        self.on_select = on_select_callback
        self.selected_profile_id = None
        self.profiles = []
        self.profile_frames = {}

        self.window = tk.Toplevel(parent)
        self.window.title("Select Profile")
        self.window.geometry("520x420")
        self.window.resizable(False, False)
        self.window.grab_set()
        self.window.configure(bg=BG_GRAY)

        # Center on parent
        self.window.transient(parent)
        self.window.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - 260
        y = parent.winfo_y() + (parent.winfo_height() // 2) - 210
        self.window.geometry(f"+{x}+{y}")

        self._load_profiles()
        self._build_ui()

    def _load_profiles(self):
        """Load profiles from JSON or create defaults"""
        profiles_path = r"D:\AEROMIND\data\profiles.json"

        if os.path.exists(profiles_path):
            with open(profiles_path, 'r') as f:
                self.profiles = json.load(f)
        else:
            self.profiles = DEFAULT_PROFILES.copy()
            self._save_profiles()

    def _save_profiles(self):
        """Save profiles to JSON"""
        os.makedirs(r"D:\AEROMIND\data", exist_ok=True)
        with open(r"D:\AEROMIND\data\profiles.json", 'w') as f:
            json.dump(self.profiles, f, indent=2)

    def _build_ui(self):
        """Build profile selector window"""

        # === TITLE BAR ===
        title_bar = tk.Frame(self.window, height=30, bg=TITLE_BAR)
        title_bar.pack(fill="x", side="top")
        title_bar.pack_propagate(False)

        tk.Label(
            title_bar,
            text="👤 Select Profile",
            font=FONT_BOLD,
            bg=TITLE_BAR,
            fg=TEXT_LIGHT
        ).pack(side="left", padx=8, pady=3)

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

        # === HEADER ===
        header = tk.Frame(self.window, bg=BG_GRAY, height=60)
        header.pack(fill="x", padx=20, pady=10)
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Who's using AeroMind?",
            font=("Segoe UI", 12, "bold"),
            bg=BG_GRAY,
            fg=TEXT_DARK
        ).pack(pady=(5, 0))

        tk.Label(
            header,
            text="Select a profile or create a new one",
            font=FONT_UI,
            bg=BG_GRAY,
            fg=DARK_GRAY
        ).pack()

        # === PROFILE GRID ===
        self.grid_frame = tk.Frame(self.window, bg=BG_GRAY)
        self.grid_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self._render_profile_grid()

        # === BOTTOM BAR ===
        bottom = tk.Frame(self.window, bg="#B0B0B0", height=40)
        bottom.pack(fill="x", side="bottom")
        bottom.pack_propagate(False)
        bottom.configure(relief="raised", bd=2)

        # Selected label
        self.selected_label = tk.Label(
            bottom,
            text="Selected: Human",
            font=("Segoe UI", 8, "italic"),
            bg="#B0B0B0",
            fg=DARK_GRAY
        )
        self.selected_label.pack(side="left", padx=10, pady=8)

        # Cancel button
        tk.Button(
            bottom,
            text="✕ Cancel",
            font=FONT_UI,
            bg=BG_GRAY,
            relief="raised",
            bd=2,
            command=self.window.destroy
        ).pack(side="right", padx=5, pady=5)

        # Select button
        self.select_btn = tk.Button(
            bottom,
            text="✓ Select",
            font=FONT_UI,
            bg=ACCENT_ORANGE,
            fg=TEXT_LIGHT,
            relief="raised",
            bd=2,
            command=self._confirm_select
        )
        self.select_btn.pack(side="right", padx=5, pady=5)

    def _render_profile_grid(self):
        """Render all profile cards in 3-column grid"""
        # Clear existing widgets AND image references
        for widget in self.grid_frame.winfo_children():
            widget.destroy()
        self.profile_frames.clear()  # Clear old references

        col, row = 0, 0

        for profile in self.profiles:
            card = self._create_profile_card(profile, col, row)
            self.profile_frames[profile['id']] = card

            col += 1
            if col >= 3:
                col = 0
                row += 1

        # Add "New Profile" card
        self._create_new_card(col, row)

    def _create_profile_card(self, profile, col, row):
        """Create a single profile card with image or emoji avatar"""
        is_default = not profile.get('deletable', True)
        is_selected = self.selected_profile_id == profile['id']

        # Border wrapper for selection highlight
        if is_selected:
            wrapper = tk.Frame(
                self.grid_frame,
                bg=ACCENT_ORANGE,
                bd=2,
                relief="solid"
            )
        else:
            wrapper = tk.Frame(self.grid_frame, bg=BG_GRAY)

        wrapper.grid(row=row, column=col, padx=5, pady=5)

        # Inner card
        card_bg = CREAM if is_default else (CARD_SELECTED if is_selected else CARD_DEFAULT)
        relief = "sunken" if is_selected else "raised"

        card = tk.Frame(wrapper, bg=card_bg, width=100, height=115, relief=relief, bd=2)
        card.pack(padx=2, pady=2)
        card.pack_propagate(False)

        # Click to select
        card.bind("<Button-1>", lambda e, pid=profile['id']: self._select_profile(pid))

        # === AVATAR: Image or Emoji ===
        avatar_container = tk.Frame(card, bg=card_bg, width=40, height=40)
        avatar_container.pack(pady=(5, 0))
        avatar_container.pack_propagate(False)

        # Try to load image first
        image_loaded = False
        if profile.get('avatar_image') and os.path.exists(profile['avatar_image']):
            try:
                from PIL import Image, ImageTk
                img = Image.open(profile['avatar_image'])
                img = img.resize((36, 36), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)

                avatar_label = tk.Label(avatar_container, image=photo, bg=card_bg)
                avatar_label.image = photo  # Keep reference!
                avatar_label.pack(expand=True)
                avatar_label.bind("<Button-1>", lambda e, pid=profile['id']: self._select_profile(pid))
                image_loaded = True
            except Exception as e:
                print(f"Failed to load image for {profile['name']}: {e}")

        # Fallback to emoji if image failed or not set
        if not image_loaded:
            avatar_label = tk.Label(
                avatar_container,
                text=profile.get('avatar_emoji', '👤'),
                font=FONT_AVATAR,
                bg=card_bg
            )
            avatar_label.pack(expand=True)
            avatar_label.bind("<Button-1>", lambda e, pid=profile['id']: self._select_profile(pid))

        # Name
        name = tk.Label(card, text=profile['name'], font=FONT_NAME, bg=card_bg, fg=TEXT_DARK)
        name.pack()
        name.bind("<Button-1>", lambda e, pid=profile['id']: self._select_profile(pid))

        # Mode tag
        mode = tk.Label(
            card,
            text=profile['mode'],
            font=FONT_SMALL,
            bg=ACCENT_ORANGE,
            fg=TEXT_LIGHT,
            padx=4,
            pady=1
        )
        mode.pack(pady=(2, 0))
        mode.bind("<Button-1>", lambda e, pid=profile['id']: self._select_profile(pid))

        # Three-dot menu (only for deletable profiles)
        if profile.get('deletable', True):
            menu_btn = tk.Button(
                card,
                text="⋮",
                font=("Segoe UI", 7),
                bg=DARK_GRAY,
                fg=TEXT_LIGHT,
                relief="raised",
                bd=1,
                width=2,
                command=lambda p=profile: self._show_profile_menu(p)
            )
            menu_btn.place(relx=1.0, x=-2, y=2, anchor="ne")

        return wrapper

    def _create_new_card(self, col, row):
        """Create the + New Profile card"""
        wrapper = tk.Frame(self.grid_frame, bg=BG_GRAY)
        wrapper.grid(row=row, column=col, padx=5, pady=5)

        card = tk.Frame(
            wrapper,
            bg=BG_GRAY,
            width=100,
            height=115,
            relief="groove",
            bd=2
        )
        card.pack(padx=2, pady=2)
        card.pack_propagate(False)

        plus = tk.Label(card, text="+", font=("Segoe UI", 32), bg=BG_GRAY, fg=ACCENT_ORANGE)
        plus.pack(expand=True)

        text = tk.Label(card, text="New Profile", font=FONT_SMALL, bg=BG_GRAY, fg=DARK_GRAY)
        text.pack(pady=(0, 10))

        card.bind("<Button-1>", lambda e: self._open_create_dialog())
        plus.bind("<Button-1>", lambda e: self._open_create_dialog())
        text.bind("<Button-1>", lambda e: self._open_create_dialog())

    def _select_profile(self, profile_id):
        """Select a profile"""
        self.selected_profile_id = profile_id

        name = "Unknown"
        for p in self.profiles:
            if p['id'] == profile_id:
                name = p['name']
                break

        self.selected_label.config(text=f"Selected: {name}")
        self._render_profile_grid()

    def _show_profile_menu(self, profile):
        """Show edit/delete menu for profile"""
        menu = tk.Toplevel(self.window)
        menu.title("Profile Options")
        menu.geometry("120x80")
        menu.resizable(False, False)
        menu.grab_set()
        menu.configure(bg=BG_GRAY)

        menu.geometry(f"+{self.window.winfo_x() + 300}+{self.window.winfo_y() + 200}")

        tk.Button(
            menu,
            text="✎ Edit",
            font=FONT_UI,
            bg=BG_GRAY,
            relief="raised",
            bd=2,
            command=lambda: [menu.destroy(), self._open_edit_dialog(profile)]
        ).pack(fill="x", padx=5, pady=2)

        tk.Button(
            menu,
            text="🗑 Delete",
            font=FONT_UI,
            bg="#8B1A1A",
            fg=TEXT_LIGHT,
            relief="raised",
            bd=2,
            command=lambda: [menu.destroy(), self._delete_profile(profile)]
        ).pack(fill="x", padx=5, pady=2)

    def _open_create_dialog(self):
        """Open dialog to create new profile"""
        dialog = tk.Toplevel(self.window)
        dialog.title("New Profile")
        dialog.geometry("360x340")
        dialog.resizable(False, False)
        dialog.grab_set()
        dialog.configure(bg=BG_GRAY)

        dialog.transient(self.window)
        x = self.window.winfo_x() + (self.window.winfo_width() // 2) - 180
        y = self.window.winfo_y() + (self.window.winfo_height() // 2) - 170
        dialog.geometry(f"+{x}+{y}")

        # Title bar
        title = tk.Frame(dialog, bg=TITLE_BAR, height=32)
        title.pack(fill="x")
        title.pack_propagate(False)
        tk.Label(title, text="✦ New Profile", font=FONT_BOLD, bg=TITLE_BAR, fg=TEXT_LIGHT).pack(side="left", padx=10, pady=4)

        content = tk.Frame(dialog, bg=BG_GRAY)
        content.pack(fill="both", expand=True, padx=20, pady=20)

        # Name field
        tk.Label(content, text="Name:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(0, 3))
        name_entry = tk.Entry(content, font=FONT_UI, bg=CREAM, relief="sunken", bd=2, width=35)
        name_entry.pack(fill="x", pady=(0, 15))
        name_entry.focus()

        # Avatar / image selection
        tk.Label(content, text="Profile Picture:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(5, 3))

        avatar_path = [None]

        def pick_image():
            path = filedialog.askopenfilename(
                parent=dialog,
                title="Select Profile Picture",
                filetypes=[("Images", "*.png *.jpg *.jpeg *.gif *.bmp"), ("All files", "*.*")]
            )
            if path:
                avatar_path[0] = path
                preview.config(text="✓ Image selected", fg=ACCENT_ORANGE)

        preview = tk.Label(content, text="No image selected", font=FONT_SMALL, bg=BG_GRAY, fg=DARK_GRAY)
        preview.pack(pady=8)

        tk.Button(
            content,
            text="📁 Browse for Image...",
            font=FONT_UI,
            bg=LIGHT_GRAY,
            relief="raised",
            bd=2,
            height=1,
            command=pick_image
        ).pack(pady=5, fill="x")

        # Mode selection
        tk.Label(content, text="Mode:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(15, 3))
        mode_var = tk.StringVar(value="Personal")
        mode_menu = tk.OptionMenu(content, mode_var, "Personal", "Student", "Researcher", "Problem Solver", "Creative")
        mode_menu.config(bg=BG_GRAY, relief="sunken", bd=2, font=FONT_UI, height=1)
        mode_menu.pack(fill="x", pady=(0, 10))

        # Buttons
        btn_frame = tk.Frame(content, bg=BG_GRAY)
        btn_frame.pack(fill="x", pady=(20, 0))

        def create():
            name = name_entry.get().strip()
            if not name:
                messagebox.showerror("Error", "Name cannot be empty", parent=dialog)
                return

            for p in self.profiles:
                if p['name'].lower() == name.lower():
                    messagebox.showerror("Error", "Profile name already exists", parent=dialog)
                    return

            new_profile = {
                "id": f"{name.lower().replace(' ', '_')}_{int(time.time())}",
                "name": name,
                "avatar_emoji": "👤",
                "avatar_image": avatar_path[0],
                "mode": mode_var.get(),
                "deletable": True,
                "memory": {}
            }

            self.profiles.append(new_profile)
            self._save_profiles()
            self._render_profile_grid()
            dialog.destroy()

        tk.Button(
            btn_frame,
            text="Cancel",
            font=FONT_UI,
            bg=BG_GRAY,
            relief="raised",
            bd=2,
            width=10,
            height=1,
            command=dialog.destroy
        ).pack(side="left", padx=5)

        tk.Button(
            btn_frame,
            text="Create Profile",
            font=FONT_UI,
            bg=ACCENT_ORANGE,
            fg=TEXT_LIGHT,
            relief="raised",
            bd=2,
            width=14,
            height=1,
            command=create
        ).pack(side="right", padx=5)

    def _open_edit_dialog(self, profile):
        """Edit existing profile"""
        dialog = tk.Toplevel(self.window)
        dialog.title("Edit Profile")
        dialog.geometry("360x280")
        dialog.resizable(False, False)
        dialog.grab_set()
        dialog.configure(bg=BG_GRAY)

        dialog.transient(self.window)
        x = self.window.winfo_x() + (self.window.winfo_width() // 2) - 180
        y = self.window.winfo_y() + (self.window.winfo_height() // 2) - 140
        dialog.geometry(f"+{x}+{y}")

        # Title bar
        title = tk.Frame(dialog, bg=TITLE_BAR, height=32)
        title.pack(fill="x")
        title.pack_propagate(False)
        tk.Label(title, text="✎ Edit Profile", font=FONT_BOLD, bg=TITLE_BAR, fg=TEXT_LIGHT).pack(side="left", padx=10, pady=4)

        content = tk.Frame(dialog, bg=BG_GRAY)
        content.pack(fill="both", expand=True, padx=20, pady=20)

        # Name
        tk.Label(content, text="Name:", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(0, 3))
        name_entry = tk.Entry(content, font=FONT_UI, bg=CREAM, relief="sunken", bd=2, width=35)
        name_entry.pack(fill="x", pady=(0, 15))
        name_entry.insert(0, profile['name'])

        # New image
        tk.Label(content, text="New Picture (optional):", font=FONT_UI, bg=BG_GRAY, anchor="w").pack(fill="x", pady=(5, 3))

        avatar_path = [profile.get('avatar_image')]

        def pick_image():
            path = filedialog.askopenfilename(
                parent=dialog,
                title="Select New Picture",
                filetypes=[("Images", "*.png *.jpg *.jpeg *.gif *.bmp"), ("All files", "*.*")]
            )
            if path:
                avatar_path[0] = path
                preview.config(text="✓ New image selected", fg=ACCENT_ORANGE)

        current_text = "Current: " + (os.path.basename(avatar_path[0]) if avatar_path[0] else "None")
        preview = tk.Label(content, text=current_text, font=FONT_SMALL, bg=BG_GRAY, fg=DARK_GRAY)
        preview.pack(pady=8)

        tk.Button(
            content,
            text="📁 Change Picture...",
            font=FONT_UI,
            bg=LIGHT_GRAY,
            relief="raised",
            bd=2,
            height=1,
            command=pick_image
        ).pack(pady=5, fill="x")

        # Buttons
        btn_frame = tk.Frame(content, bg=BG_GRAY)
        btn_frame.pack(fill="x", pady=(20, 0))

        def save():
            new_name = name_entry.get().strip()
            if not new_name:
                messagebox.showerror("Error", "Name cannot be empty", parent=dialog)
                return

            for p in self.profiles:
                if p['id'] != profile['id'] and p['name'].lower() == new_name.lower():
                    messagebox.showerror("Error", "Profile name already exists", parent=dialog)
                    return

            profile['name'] = new_name
            if avatar_path[0]:
                profile['avatar_image'] = avatar_path[0]

            self._save_profiles()
            self._render_profile_grid()
            dialog.destroy()

        tk.Button(
            btn_frame,
            text="Cancel",
            font=FONT_UI,
            bg=BG_GRAY,
            relief="raised",
            bd=2,
            width=10,
            height=1,
            command=dialog.destroy
        ).pack(side="left", padx=5)

        tk.Button(
            btn_frame,
            text="Save Changes",
            font=FONT_UI,
            bg=ACCENT_ORANGE,
            fg=TEXT_LIGHT,
            relief="raised",
            bd=2,
            width=14,
            height=1,
            command=save
        ).pack(side="right", padx=5)

    def _delete_profile(self, profile):
        """Delete profile after confirmation"""
        if messagebox.askyesno(
            "Confirm Delete",
            f"Delete profile '{profile['name']}'?\n\nThis cannot be undone.",
            parent=self.window
        ):
            self.profiles = [p for p in self.profiles if p['id'] != profile['id']]

            if self.selected_profile_id == profile['id']:
                self.selected_profile_id = None
                self.selected_label.config(text="Selected: None")

            self._save_profiles()
            self._render_profile_grid()

    def _confirm_select(self):
        """Confirm profile selection"""
        if not self.selected_profile_id:
            messagebox.showwarning("No Selection", "Please select a profile first.", parent=self.window)
            return

        selected = None
        for p in self.profiles:
            if p['id'] == self.selected_profile_id:
                selected = p
                break

        if selected:
            self.on_select(selected)
            self.window.destroy()


def open_profile_selector(parent, on_select_callback):
    """Convenience function called from main window"""
    ProfileSelector(parent, on_select_callback)