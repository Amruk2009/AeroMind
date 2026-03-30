"""
AeroMind — Win95 Style Splash Screen with Progress Bar
Loads model in background while showing retro tips
"""

import tkinter as tk
import threading
import time
import random
import sys

# Win95 Colors
BG_GRAY = "#C0C0C0"
DARK_GRAY = "#808080"
LIGHT_GRAY = "#DFDFDF"
TITLE_BAR = "#8B1A1A"
ACCENT_ORANGE = "#E87D2B"
CREAM = "#F5F0E8"
TEXT_DARK = "#1A1A1A"
TEXT_LIGHT = "#FFFFFF"

FONTS = {
    'title': ("Segoe UI", 14, "bold"),
    'subtitle': ("Segoe UI", 10),
    'tip': ("Segoe UI", 9, "italic"),
    'progress': ("Segoe UI", 8)
}

TIPS = [
    "Did you know? Cloud AI uses 500ml water per query.",
    "AeroMind runs entirely offline. No data leaves your device.",
    "Mistral 7B has 7 billion parameters.",
    "Your chats are stored locally on this USB.",
    "Zero Trace mode: leave no evidence behind.",
    "First load is slow. Next time will be faster.",
    "Tip: Double-click chat titles to rename them.",
    "AeroMind: Private. Portable. Powerful."
]


class SplashScreen:
    def __init__(self, on_complete_callback):
        self.on_complete = on_complete_callback
        self.progress = 0
        self.tip_index = 0
        
        self.root = tk.Tk()
        self.root.title("AeroMind")
        self.root.geometry("500x300")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_GRAY)
        self.root.overrideredirect(True)  # No window decorations
        
        # Center on screen
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - 250
        y = (self.root.winfo_screenheight() // 2) - 150
        self.root.geometry(f"+{x}+{y}")
        
        self._build_ui()
        
        # Start loading in background
        self.loading_thread = threading.Thread(target=self._load_model)
        self.loading_thread.daemon = True
        self.loading_thread.start()
        
        # Start UI updates
        self._update_progress()
        self._rotate_tips()
    
    def _build_ui(self):
        """Build Win95-style splash screen"""
        
        # Outer raised frame (Win95 dialog look)
        outer = tk.Frame(self.root, bg=DARK_GRAY, bd=2, relief="raised")
        outer.pack(fill="both", expand=True, padx=2, pady=2)
        
        inner = tk.Frame(outer, bg=BG_GRAY, bd=2, relief="sunken")
        inner.pack(fill="both", expand=True, padx=2, pady=2)
        
        # Title bar (deep red)
        title_bar = tk.Frame(inner, bg=TITLE_BAR, height=28)
        title_bar.pack(fill="x", side="top")
        title_bar.pack_propagate(False)
        
        tk.Label(
            title_bar,
            text="✦ AeroMind",
            font=("Segoe UI", 11, "bold"),
            bg=TITLE_BAR,
            fg=TEXT_LIGHT
        ).pack(side="left", padx=8, pady=3)
        
        # Main content area
        content = tk.Frame(inner, bg=BG_GRAY)
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Large logo text
        tk.Label(
            content,
            text="AEROMIND",
            font=("Segoe UI", 24, "bold"),
            bg=BG_GRAY,
            fg=TITLE_BAR
        ).pack(pady=(10, 0))
        
        # Subtitle
        tk.Label(
            content,
            text="Local AI • Private • Portable",
            font=FONTS['subtitle'],
            bg=BG_GRAY,
            fg=DARK_GRAY
        ).pack(pady=(0, 20))
        
        # Progress bar container (sunken)
        progress_frame = tk.Frame(content, bg=DARK_GRAY, bd=2, relief="sunken")
        progress_frame.pack(fill="x", padx=40, pady=10)
        
        # Progress bar fill (orange)
        self.progress_fill = tk.Frame(
            progress_frame,
            bg=ACCENT_ORANGE,
            height=16,
            width=0
        )
        self.progress_fill.pack(side="left")
        self.progress_fill.pack_propagate(False)
        
        # Progress text
        self.progress_text = tk.Label(
            content,
            text="Loading... 0%",
            font=FONTS['progress'],
            bg=BG_GRAY,
            fg=TEXT_DARK
        )
        self.progress_text.pack(pady=(5, 0))
        
        # Tip area (cream box, sunken)
        tip_frame = tk.Frame(content, bg=CREAM, bd=2, relief="sunken", height=60)
        tip_frame.pack(fill="x", padx=20, pady=15)
        tip_frame.pack_propagate(False)
        
        self.tip_label = tk.Label(
            tip_frame,
            text=TIPS[0],
            font=FONTS['tip'],
            bg=CREAM,
            fg=TEXT_DARK,
            wraplength=400,
            justify="center"
        )
        self.tip_label.pack(expand=True, pady=10)
        
        # Version info at bottom
        tk.Label(
            content,
            text="Mistral 7B • llama.cpp • v0.2",
            font=("Segoe UI", 7),
            bg=BG_GRAY,
            fg=DARK_GRAY
        ).pack(side="bottom", pady=(10, 0))
    
    def _update_progress(self):
        """Update progress bar display"""
        # Progress is set by loading thread
        max_width = 416  # progress_frame width minus borders
        fill_width = int((self.progress / 100) * max_width)
        
        self.progress_fill.config(width=fill_width)
        self.progress_text.config(text=f"Loading... {int(self.progress)}%")
        
        if self.progress >= 100:
            self.root.after(500, self._finish)
        else:
            self.root.after(50, self._update_progress)
    
    def _rotate_tips(self):
        """Rotate tips every 4 seconds"""
        if self.progress < 100:
            self.tip_index = (self.tip_index + 1) % len(TIPS)
            self.tip_label.config(text=TIPS[self.tip_index])
            self.root.after(4000, self._rotate_tips)
    
    def _load_model(self):
        """Background thread: actually load the model"""
        try:
            # Import here to avoid slow startup
            sys.path.insert(0, r"D:\AEROMIND\src")
            from engine.llama_core import MistralEngine
            
            # Simulate progress steps
            self.progress = 10  # Starting
            time.sleep(0.5)
            
            self.progress = 25  # Reading file
            # This is the slow part - actual model load
            self.engine = MistralEngine()
            
            self.progress = 90  # Initializing
            time.sleep(0.3)
            
            self.progress = 100  # Done
            
        except Exception as e:
            print(f"Failed to load model: {e}")
            self.engine = None
            self.progress = 100  # Continue anyway, show error in main window
    
    def _finish(self):
        """Close splash and open main window"""
        self.root.destroy()
        self.on_complete(self.engine)
    
    def run(self):
        """Start the splash screen"""
        self.root.mainloop()


def show_splash(on_complete):
    """Convenience function"""
    SplashScreen(on_complete).run()
