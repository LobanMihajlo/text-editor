import tkinter as tk
from tkinter import font, ttk


class Toolbar:
    def __init__(self, parent, text_area):
        self.text_area = text_area
        self.frame = tk.Frame(parent, bg="#ececec", padx=5, pady=3)

        self.font_families = sorted(font.families())
        self.font_family = tk.StringVar(value="Arial")
        self.family_box = ttk.Combobox(
            self.frame, textvariable=self.font_family, values=self.font_families,
            width=25, state="readonly"
        )
        self.family_box.pack(side="left", padx=5)
        self.family_box.bind("<<ComboboxSelected>>", self.update_font)

        self.font_size = tk.IntVar(value=12)
        self.size_box = ttk.Combobox(
            self.frame, textvariable=self.font_size,
            values=[8, 10, 12, 14, 16, 18, 20, 24, 28, 32],
            width=5, state="readonly"
        )
        self.size_box.pack(side="left", padx=5)
        self.size_box.bind("<<ComboboxSelected>>", self.update_font)

        ttk.Separator(self.frame, orient="vertical").pack(side="left", fill="y", padx=10)

        self.bold_btn = tk.Button(self.frame, text="B", font=("Arial", 10, "bold"),
                                  command=self.text_area.toggle_bold, width=3)
        self.bold_btn.pack(side="left", padx=2)

        self.italic_btn = tk.Button(self.frame, text="I", font=("Arial", 10, "italic"),
                                    command=self.text_area.toggle_italic, width=3)
        self.italic_btn.pack(side="left", padx=2)

        self.underline_btn = tk.Button(self.frame, text="U", font=("Arial", 10, "underline"),
                                       command=self.text_area.toggle_underline, width=3)
        self.underline_btn.pack(side="left", padx=2)

    def update_font(self, event=None):
        self.text_area.update_font(self.font_family.get(), self.font_size.get())