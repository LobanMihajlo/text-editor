class TextFormatter:
    def __init__(self, style_name):
        self.style_name = style_name
    
    def should_toggle(self, text_area, index):
        has_style = text_area._has_style_at(index, self.style_name)
        return not has_style
    
    def get_font_params(self, params):
        raise NotImplementedError("Subclasses must implement get_font_params")


class BoldFormatter(TextFormatter):
    def __init__(self):
        super().__init__("bold")
    
    def get_font_params(self, params):
        params["weight"] = "bold"
        return params


class ItalicFormatter(TextFormatter):
    def __init__(self):
        super().__init__("italic")
    
    def get_font_params(self, params):
        params["slant"] = "italic"
        return params


class UnderlineFormatter(TextFormatter):
    def __init__(self):
        super().__init__("underline")
    
    def get_font_params(self, params):
        params["underline"] = 1
        return params