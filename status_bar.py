import tkinter as tk


class StatusBar:
    def __init__(self, parent, text_area):
        self.label = tk.Label(parent, anchor="e", bg="#f0f0f0", bd=1, relief="sunken", padx=5, pady=2)
        self.text_area = text_area
        self.update_status()

    def update_status(self):
        text = self.text_area.text_widget.get("1.0", "end-1c")
        words = len(text.split())
        chars = len(text)
        line, col = self.text_area.text_widget.index("insert").split(".")
        self.label.config(text=f"Words: {words} | Chars: {chars} | Line {line}, Col {int(col)+1}")