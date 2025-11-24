import tkinter as tk
from tkinter import filedialog, font, messagebox
from formatters import BoldFormatter, ItalicFormatter, UnderlineFormatter


class TextArea:
    def __init__(self, parent):
        self.text_widget = tk.Text(parent, wrap="word", undo=True, padx=5, pady=5)
        self.default_font = font.Font(family="Arial", size=12)
        self.text_widget.configure(font=self.default_font)
        
        self.formatters = {
            "bold": BoldFormatter(),
            "italic": ItalicFormatter(),
            "underline": UnderlineFormatter()
        }
        
        self._make_tags()

    def _make_tags(self):
        self._style_tag_names = []
        styles = ["bold", "italic", "underline"]
        
        for n in range(1, 1 << len(styles)):
            combo = [s for i, s in enumerate(styles) if n & (1 << i)]
            tag_name = "_".join(combo)
            
            params = dict(self.default_font.actual())
            for style in combo:
                params = self.formatters[style].get_font_params(params)
            
            self.text_widget.tag_configure(tag_name, font=font.Font(**params))
            self._style_tag_names.append(tag_name)

    def is_modified(self):
        return self.text_widget.edit_modified()

    def _has_style_at(self, index, style):
        return any(style in t for t in self.text_widget.tag_names(index))

    def _apply_style_at(self, index, bold, italic, underline):
        for t in self._style_tag_names:
            self.text_widget.tag_remove(t, index, f"{index}+1c")
        
        tags = []
        if bold: tags.append("bold")
        if italic: tags.append("italic")
        if underline: tags.append("underline")
        
        if tags:
            tag = "_".join(sorted(tags, key=lambda s: ["bold","italic","underline"].index(s)))
            self.text_widget.tag_add(tag, index, f"{index}+1c")

    def toggle_style(self, formatter):
        try:
            start = self.text_widget.index("sel.first")
            end = self.text_widget.index("sel.last")
        except tk.TclError:
            return

        index = start
        while self.text_widget.compare(index, "<", end):
            has_b = self._has_style_at(index, "bold")
            has_i = self._has_style_at(index, "italic")
            has_u = self._has_style_at(index, "underline")

            if formatter.style_name == "bold":
                has_b = formatter.should_toggle(self, index)
            elif formatter.style_name == "italic":
                has_i = formatter.should_toggle(self, index)
            elif formatter.style_name == "underline":
                has_u = formatter.should_toggle(self, index)

            self._apply_style_at(index, has_b, has_i, has_u)
            index = self.text_widget.index(f"{index}+1c")

    def toggle_bold(self):
        self.toggle_style(self.formatters["bold"])
    
    def toggle_italic(self):
        self.toggle_style(self.formatters["italic"])
    
    def toggle_underline(self):
        self.toggle_style(self.formatters["underline"])

    def undo(self):
        try:
            self.text_widget.edit_undo()
        except tk.TclError:
            pass

    def redo(self):
        try:
            self.text_widget.edit_redo()
        except tk.TclError:
            pass

    def update_font(self, family, size):
        self.default_font.config(family=family, size=size)
        self.text_widget.configure(font=self.default_font)
        self._make_tags()

    def export_to_rtf(self, path):
        rtf = [
            r"{\rtf1\ansi",
            rf"{{\fonttbl\f0\fnil {self.default_font.actual('family')};}}",
            rf"\f0\fs{int(self.default_font.actual('size')) * 2} ",
        ]

        current_bold = current_italic = current_underline = False
        index = "1.0"
        
        while True:
            char = self.text_widget.get(index)
            if not char:
                break

            tags = self.text_widget.tag_names(index)
            is_bold = any("bold" in t for t in tags)
            is_italic = any("italic" in t for t in tags)
            is_underline = any("underline" in t for t in tags)

            if is_bold != current_bold:
                rtf.append(r"\b " if is_bold else r"\b0 ")
                current_bold = is_bold
            if is_italic != current_italic:
                rtf.append(r"\i " if is_italic else r"\i0 ")
                current_italic = is_italic
            if is_underline != current_underline:
                rtf.append(r"\ul " if is_underline else r"\ulnone ")
                current_underline = is_underline

            if char in ["\\", "{", "}"]:
                rtf.append("\\" + char)
            elif char == "\n":
                rtf.append(r"\par ")
            else:
                rtf.append(char)

            index = self.text_widget.index(f"{index}+1c")

        rtf.append("}")
        with open(path, "w", encoding="utf-8") as f:
            f.write("".join(rtf))

    def open_rtf(self):
        path = filedialog.askopenfilename(filetypes=[("Rich Text Format", "*.rtf")])
        if not path:
            return None
        
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()

            self.text_widget.delete("1.0", tk.END)
            self._make_tags()

            font_name, font_size = self._parse_rtf_header(content)
            if font_name or font_size:
                if font_name: self.default_font.config(family=font_name)
                if font_size: self.default_font.config(size=font_size)
                self.text_widget.configure(font=self.default_font)
                self._make_tags()

            self._parse_rtf_content(content)
            self.text_widget.edit_modified(False)
            return path
        except Exception as e:
            messagebox.showerror("Error", f"Could not open RTF:\n{e}")
            return None

    def _parse_rtf_header(self, content):
        font_name = None
        font_size = None

        ft_start = content.find(r"{\fonttbl")
        if ft_start != -1:
            ft_end = content.find("}", ft_start)
            if ft_end != -1:
                ft_block = content[ft_start:ft_end]
                semi_idx = ft_block.find(";")
                if semi_idx != -1:
                    last_ctrl = ft_block.rfind("\\", 0, semi_idx)
                    if last_ctrl != -1:
                        ctrl_end = last_ctrl + 1
                        while ctrl_end < semi_idx and ft_block[ctrl_end].isalpha():
                            ctrl_end += 1
                        font_name = ft_block[ctrl_end:semi_idx].strip().rstrip(";")

        fs_idx = content.find(r"\fs")
        if fs_idx != -1:
            j = fs_idx + 3
            while j < len(content) and content[j].isdigit():
                j += 1
            if j > fs_idx + 3:
                font_size = int(content[fs_idx+3:j]) // 2

        return font_name, font_size

    def _parse_rtf_content(self, content):
        content_start = 0
        fs_idx = content.find(r"\fs")
        if fs_idx != -1:
            j = fs_idx + 3
            while j < len(content) and content[j].isdigit():
                j += 1
            if j < len(content) and content[j] == " ":
                j += 1
            content_start = j

        i = content_start
        bold = italic = underline = False
        group_stack = []
        
        while i < len(content):
            if content[i] == "{":
                group_stack.append((bold, italic, underline))
                i += 1
            elif content[i] == "}":
                if group_stack:
                    bold, italic, underline = group_stack.pop()
                i += 1
            elif content[i] == "\\":
                i, bold, italic, underline = self._parse_control_word(content, i, bold, italic, underline)
            elif content[i] in "\n\r":
                i += 1
            else:
                insert_index = self.text_widget.index("insert")
                self.text_widget.insert("insert", content[i])
                
                tags = []
                if bold: tags.append("bold")
                if italic: tags.append("italic")
                if underline: tags.append("underline")
                
                if tags:
                    tagname = "_".join(tags)
                    if tagname not in self._style_tag_names:
                        params = dict(self.default_font.actual())
                        for style in tags:
                            params = self.formatters[style].get_font_params(params)
                        self.text_widget.tag_configure(tagname, font=font.Font(**params))
                        self._style_tag_names.append(tagname)
                    self.text_widget.tag_add(tagname, insert_index, "insert")
                i += 1

    def _parse_control_word(self, content, i, bold, italic, underline):
        j = i + 1
        while j < len(content) and content[j].isalpha():
            j += 1
        word = content[i+1:j]
        
        k = j
        param = None
        if k < len(content) and (content[k] == '-' or content[k].isdigit()):
            k_start = k
            k += 1
            while k < len(content) and content[k].isdigit():
                k += 1
            param = content[k_start:k]
        
        if k < len(content) and content[k] == " ":
            k += 1

        if word == "b":
            bold = (param != "0") if param is not None else True
        elif word == "i":
            italic = (param != "0") if param is not None else True
        elif word == "ul":
            underline = True
        elif word == "ulnone":
            underline = False
        elif word == "par":
            self.text_widget.insert(tk.END, "\n")
        
        return k, bold, italic, underline