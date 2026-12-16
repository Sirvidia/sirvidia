import ast
import math
import operator
import tkinter as tk
from tkinter import font as tkfont
from datetime import datetime


_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
}
_UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _evaluate_node(node):
    if isinstance(node, ast.Expression):
        return _evaluate_node(node.body)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPERATORS:
        left = _evaluate_node(node.left)
        right = _evaluate_node(node.right)
        return _BINARY_OPERATORS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPERATORS:
        return _UNARY_OPERATORS[type(node.op)](_evaluate_node(node.operand))
    raise ValueError("Unsupported expression")


def calculate(expression):
    if not expression or len(expression) > 200:
        raise ValueError("Invalid expression")
    tree = ast.parse(expression, mode="eval")
    result = _evaluate_node(tree)
    if isinstance(result, complex) or not math.isfinite(result):
        raise ValueError("Invalid result")
    return result


class Calculator:
    THEME = {
        "dark": {
            "bg": "#171719", "panel": "#222226", "panel2": "#2A2A2F",
            "display": "#1D1D21", "text": "#F7F7FA", "muted": "#9B9BA3",
            "accent": "#FF8A3D", "accent_text": "#171719", "key": "#303036",
            "key_hover": "#3A3A41", "danger": "#FF6B6B", "border": "#34343A",
        },
        "light": {
            "bg": "#EDEDF2", "panel": "#FAFAFC", "panel2": "#F1F1F5",
            "display": "#FFFFFF", "text": "#202126", "muted": "#777985",
            "accent": "#705CF6", "accent_text": "#FFFFFF", "key": "#ECECF2",
            "key_hover": "#DFDFE8", "danger": "#E85D75", "border": "#D9D9E2",
        },
    }

    def __init__(self, root):
        self.root = root
        self.theme_name = "dark"
        self.expression = ""
        self.just_evaluated = False
        self.history = []
        self.memory = 0
        self.display = tk.StringVar(value="0")
        self.preview = tk.StringVar(value="")

        self.root.title("Nova Calculator")
        self.root.geometry("820x620")
        self.root.minsize(720, 560)
        self.root.resizable(True, True)
        self._configure_fonts()
        self._build_ui()
        self.apply_theme()

        self.root.bind("<Key>", self.handle_key)
        self.root.bind("<Control-c>", lambda event: self.copy_result())
        self.root.bind("<Configure>", lambda event: self._fit_display())

    def _configure_fonts(self):
        self.font_family = "Segoe UI"
        self.display_font = tkfont.Font(family=self.font_family, size=38, weight="bold")
        self.preview_font = tkfont.Font(family=self.font_family, size=13)
        self.key_font = tkfont.Font(family=self.font_family, size=16, weight="bold")

    def _build_ui(self):
        self.root.grid_columnconfigure(0, weight=3)
        self.root.grid_columnconfigure(1, weight=2)
        self.root.grid_rowconfigure(0, weight=1)

        self.main = tk.Frame(self.root)
        self.main.grid(row=0, column=0, sticky="nsew", padx=(18, 9), pady=18)
        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_rowconfigure(1, weight=1)

        self.header = tk.Frame(self.main)
        self.header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        self.header.grid_columnconfigure(0, weight=1)

        self.brand = tk.Label(
            self.header, text="NOVA", anchor="w",
        )
        self.brand.grid(row=0, column=0, sticky="w")

        self.controls = tk.Frame(self.header)
        self.controls.grid(row=0, column=1)

        self.copy_button = tk.Button(
            self.controls, text="Copy", command=self.copy_result,
            relief="flat", cursor="hand2", bd=0, padx=12, pady=7,
        )
        self.copy_button.grid(row=0, column=0, padx=(0, 8))

        self.theme_button = tk.Button(
            self.controls, text="Light", command=self.toggle_theme,
            relief="flat", cursor="hand2", bd=0, padx=12, pady=7,
        )
        self.theme_button.grid(row=0, column=1)

        self.calculator = tk.Frame(self.main)
        self.calculator.grid(row=1, column=0, sticky="nsew")
        self.calculator.grid_rowconfigure(0, weight=0)
        self.calculator.grid_rowconfigure(1, weight=1)
        self.calculator.grid_columnconfigure(0, weight=1)

        self.display_frame = tk.Frame(self.calculator)
        self.display_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        self.display_frame.grid_columnconfigure(0, weight=1)

        self.preview_label = tk.Label(
            self.display_frame, textvariable=self.preview,
            anchor="e", justify="right",
        )
        self.preview_label.grid(row=0, column=0, sticky="ew", padx=18, pady=(14, 0))

        self.display_label = tk.Label(
            self.display_frame, textvariable=self.display,
            anchor="e", justify="right", font=self.display_font,
        )
        self.display_label.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 14))

        self.keypad = tk.Frame(self.calculator)
        self.keypad.grid(row=1, column=0, sticky="nsew")
        for column in range(4):
            self.keypad.grid_columnconfigure(column, weight=1)
        for row in range(5):
            self.keypad.grid_rowconfigure(row, weight=1)

        self.key_buttons = []
        labels = [
            ("AC", "±", "%", "⌫"),
            ("7", "8", "9", "÷"),
            ("4", "5", "6", "×"),
            ("1", "2", "3", "−"),
            ("0", ".", "=", "+"),
        ]
        for row, row_labels in enumerate(labels):
            for column, label in enumerate(row_labels):
                button = tk.Button(
                    self.keypad, text=label,
                    relief="flat", bd=0, cursor="hand2",
                    font=self.key_font,
                    command=lambda value=label: self.press(value),
                    takefocus=False,
                )
                button.grid(
                    row=row, column=column,
                    sticky="nsew", padx=4, pady=4,
                )
                self.key_buttons.append(button)

        self.history_panel = tk.Frame(self.root)
        self.history_panel.grid(row=0, column=1, sticky="nsew", padx=(9, 18), pady=18)
        self.history_panel.grid_rowconfigure(1, weight=1)
        self.history_panel.grid_columnconfigure(0, weight=1)

        self.history_header = tk.Frame(self.history_panel)
        self.history_header.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 8))
        self.history_header.grid_columnconfigure(0, weight=1)

        self.history_title = tk.Label(
            self.history_header, text="History", anchor="w",
        )
        self.history_title.grid(row=0, column=0, sticky="w")

        self.clear_history_button = tk.Button(
            self.history_header, text="Clear", relief="flat", bd=0,
            cursor="hand2", padx=8, pady=5,
            command=self.clear_history,
        )
        self.clear_history_button.grid(row=0, column=1)

        self.history_list = tk.Listbox(
            self.history_panel, relief="flat", bd=0,
            highlightthickness=0, activestyle="none",
            exportselection=False,
        )
        self.history_list.grid(row=1, column=0, sticky="nsew", padx=10, pady=(4, 10))
        self.history_list.bind("<Double-Button-1>", self.recall_history)
        self.history_list.bind("<Return>", self.recall_history)

        self.status = tk.Label(
            self.history_panel, text="Keyboard ready",
            anchor="w", padx=16, pady=10,
        )
        self.status.grid(row=2, column=0, sticky="ew")

    def apply_theme(self):
        colors = self.THEME[self.theme_name]
        self.root.configure(bg=colors["bg"])
        for frame in (self.main, self.header, self.controls, self.calculator, self.keypad,
                      self.history_panel, self.history_header):
            frame.configure(bg=colors["bg"])
        self.display_frame.configure(bg=colors["display"], highlightthickness=1,
                                      highlightbackground=colors["border"])
        self.history_panel.configure(bg=colors["panel"])
        self.history_header.configure(bg=colors["panel"])
        self.status.configure(bg=colors["panel"], fg=colors["muted"])

        self.brand.configure(bg=colors["bg"], fg=colors["text"],
                             font=("Segoe UI", 14, "bold"))
        self.history_title.configure(bg=colors["panel"], fg=colors["text"],
                                     font=("Segoe UI", 15, "bold"))
        self.preview_label.configure(bg=colors["display"], fg=colors["muted"],
                                     font=self.preview_font)
        self.display_label.configure(bg=colors["display"], fg=colors["text"],
                                     font=self.display_font)

        for button in (self.copy_button, self.theme_button, self.clear_history_button):
            button.configure(
                bg=colors["panel2"], fg=colors["text"],
                activebackground=colors["key_hover"], activeforeground=colors["text"],
            )

        self.history_list.configure(
            bg=colors["panel"], fg=colors["text"],
            selectbackground=colors["accent"], selectforeground=colors["accent_text"],
            font=("Segoe UI", 12),
        )

        operator_labels = {"÷", "×", "−", "+", "%"}
        for button in self.key_buttons:
            label = button.cget("text")
            if label == "=":
                bg, fg = colors["accent"], colors["accent_text"]
            elif label in operator_labels or label in ("AC", "±", "⌫"):
                bg, fg = colors["panel2"], colors["accent"]
            else:
                bg, fg = colors["key"], colors["text"]
            button.configure(
                bg=bg, fg=fg,
                activebackground=colors["key_hover"], activeforeground=fg,
            )

        self.theme_button.configure(text="Light" if self.theme_name == "dark" else "Dark")

    def toggle_theme(self):
        self.theme_name = "light" if self.theme_name == "dark" else "dark"
        self.apply_theme()

    def _fit_display(self):
        width = self.root.winfo_width()
        size = 38 if width > 750 else 30
        self.display_font.configure(size=size)

    def press(self, value):
        if value == "AC":
            self.clear()
        elif value == "⌫":
            if self.just_evaluated:
                self.clear()
            else:
                self.expression = self.expression[:-1]
                self.update_display()
        elif value == "±":
            if not self.expression:
                self.expression = "-"
            elif self.expression.startswith("-"):
                self.expression = self.expression[1:]
            else:
                self.expression = "-(" + self.expression + ")"
            self.update_display()
        elif value == "%":
            if self.expression:
                self.expression += "/100"
                self.update_display()
        elif value == "=":
            self.evaluate()
        else:
            if self.just_evaluated:
                if value in "0123456789.":
                    self.expression = ""
                self.just_evaluated = False
            symbol_map = {"÷": "/", "×": "*", "−": "-", "%": "/100"}
            self.expression += symbol_map.get(value, value)
            self.update_display()

    def evaluate(self):
        if not self.expression:
            return
        original = self.expression
        try:
            result = calculate(self.expression)
            formatted = self.format_result(result)
            display_expression = self.make_display_expression(original)
            self.history.insert(0, (display_expression, formatted))
            self.refresh_history()
            self.expression = format(result, ".12g")
            self.display.set(self.expression)
            self.preview.set(display_expression + " =")
            self.just_evaluated = True
            self.status.configure(text=f"Saved at {datetime.now().strftime('%H:%M')}")
        except (SyntaxError, ValueError, ZeroDivisionError, OverflowError):
            self.display.set("Error")
            self.preview.set("Check your expression")
            self.expression = ""
            self.just_evaluated = True
            self.status.configure(text="Unable to calculate")

    def format_result(self, result):
        if isinstance(result, float) and result.is_integer():
            return str(int(result))
        return format(result, ".12g")

    def make_display_expression(self, expression):
        return (
            expression.replace("*", " × ")
            .replace("/", " ÷ ")
            .replace("+", " + ")
            .replace("-", " − ")
        )

    def clear(self):
        self.expression = ""
        self.just_evaluated = False
        self.display.set("0")
        self.preview.set("")

    def update_display(self):
        self.display.set(self.make_display_expression(self.expression) or "0")
        if self.expression:
            try:
                result = calculate(self.expression)
                self.preview.set("= " + self.format_result(result))
            except (SyntaxError, ValueError, ZeroDivisionError, OverflowError):
                self.preview.set("")
        else:
            self.preview.set("")

    def refresh_history(self):
        self.history_list.delete(0, tk.END)
        for expression, result in self.history[:30]:
            self.history_list.insert(tk.END, f"{expression}  =  {result}")

    def recall_history(self, event=None):
        selection = self.history_list.curselection()
        if not selection:
            return
        expression, result = self.history[selection[0]]
        self.expression = result
        self.display.set(result)
        self.preview.set(expression + " =")
        self.just_evaluated = True

    def clear_history(self):
        self.history.clear()
        self.refresh_history()
        self.status.configure(text="History cleared")

    def copy_result(self):
        value = self.display.get()
        if value not in ("0", "Error"):
            self.root.clipboard_clear()
            self.root.clipboard_append(value)
            self.status.configure(text="Result copied")

    def handle_key(self, event):
        key = event.keysym
        char = event.char
        if key in ("Return", "KP_Enter", "equal"):
            self.evaluate()
        elif key == "BackSpace":
            self.press("⌫")
        elif key == "Escape":
            self.clear()
        elif char in "0123456789.+-*%/()":
            normalized = char
            self.press(normalized)


def main():
    root = tk.Tk()
    Calculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
