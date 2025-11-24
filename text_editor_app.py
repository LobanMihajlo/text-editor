import tkinter as tk
from tkinter import filedialog, messagebox
import os
from text_area import TextArea
from toolbar import Toolbar
from status_bar import StatusBar


class TextEditorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("My Text Editor")
        self.root.geometry("900x600")
        self.current_file = None

        self.text_area = TextArea(self.root)
        self.status_bar = StatusBar(self.root, self.text_area)
        self.toolbar = Toolbar(self.root, self.text_area)

        self.toolbar.frame.pack(fill="x")
        self.status_bar.label.pack(side="bottom", fill="x")
        self.text_area.text_widget.pack(expand=True, fill="both")

        self.create_menu()
        self.bind_shortcuts()

        for event in ("<KeyRelease>", "<ButtonRelease-1>", "<<Selection>>"):
            self.text_area.text_widget.bind(event, lambda e: self.status_bar.update_status())

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def create_menu(self):
        menu_bar = tk.Menu(self.root)

        file_menu = tk.Menu(menu_bar, tearoff=0)
        file_menu.add_command(label="Open", command=self.open_rtf, accelerator="Ctrl+O")
        file_menu.add_command(label="Save", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_close, accelerator="Ctrl+E")
        menu_bar.add_cascade(label="File", menu=file_menu)

        edit_menu = tk.Menu(menu_bar, tearoff=0)
        edit_menu.add_command(label="Undo", command=self.text_area.undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Redo", command=self.text_area.redo, accelerator="Ctrl+Y")
        menu_bar.add_cascade(label="Edit", menu=edit_menu)

        self.root.config(menu=menu_bar)

    def bind_shortcuts(self):
        widget = self.text_area.text_widget

        def _wrap(cmd):
            def _handler(event):
                cmd()
                return "break"
            return _handler

        widget.bind("<Control-b>", _wrap(self.text_area.toggle_bold))
        widget.bind("<Control-i>", _wrap(self.text_area.toggle_italic))
        widget.bind("<Control-u>", _wrap(self.text_area.toggle_underline))
        widget.bind("<Control-z>", _wrap(self.text_area.undo))
        widget.bind("<Control-y>", _wrap(self.text_area.redo))
        widget.bind("<Control-s>", _wrap(self.save_file))
        widget.bind("<Control-o>", _wrap(self.open_rtf))
        widget.bind("<Control-e>", _wrap(self.on_close))

    def on_close(self):
        if self.text_area.is_modified():
            if not messagebox.askyesno("Confirm Exit", "You have unsaved changes. Exit anyway?"):
                return
        self.root.destroy()

    def open_rtf(self):
        if self.text_area.is_modified():
            response = messagebox.askyesnocancel("Unsaved Changes", 
                                                 "Do you want to save changes before opening?")
            if response is None:
                return
            elif response:
                self.save_file()
        
        path = self.text_area.open_rtf()
        if path:
            self.current_file = path
            self.root.title(f"My Text Editor - {os.path.basename(path)}")

    def save_file(self):
        if self.current_file:
            try:
                self.text_area.export_to_rtf(path=self.current_file)
                self.text_area.text_widget.edit_modified(False)
                messagebox.showinfo("Saved", f"Saved to {self.current_file}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save:\n{e}")
        else:
            path = filedialog.asksaveasfilename(defaultextension=".rtf", 
                                               filetypes=[("Rich Text Format", "*.rtf")])
            if path:
                self.current_file = path
                self.text_area.export_to_rtf(path=path)
                self.text_area.text_widget.edit_modified(False)
                self.root.title(f"My Text Editor - {os.path.basename(path)}")
                messagebox.showinfo("Saved", f"Saved to {path}")