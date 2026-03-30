import customtkinter as ctk

class Win7Theme:
    """Windows 7 Aero color palette and styles"""
    
    # Aero colors
    AERO_BLUE = "#0078D7"
    AERO_LIGHT = "#E5F1FB"
    GLASS_WHITE = "#F0F0F0"
    SHADOW_GRAY = "#7D7D7D"
    BUTTON_FACE = "#E1E1E1"
    BUTTON_HOVER = "#C9E0F7"
    TEXT_DARK = "#000000"
    TEXT_GRAY = "#6D6D6D"
    
    @classmethod
    def apply(cls):
        """Apply theme to CustomTkinter"""
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
    
    @classmethod
    def button_style(cls, widget):
        """Style a button to look Win7-ish"""
        widget.configure(
            fg_color=cls.BUTTON_FACE,
            text_color=cls.TEXT_DARK,
            hover_color=cls.BUTTON_HOVER,
            border_color=cls.SHADOW_GRAY,
            border_width=1,
            corner_radius=3
        )
        return widget
    
    @classmethod
    def frame_style(cls, widget):
        """Style a frame with glass effect"""
        widget.configure(
            fg_color=cls.GLASS_WHITE,
            border_color=cls.AERO_LIGHT,
            border_width=1
        )
        return widget