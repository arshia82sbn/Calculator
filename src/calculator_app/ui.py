import re
import tkinter.filedialog as fd

import customtkinter as ctk
from PIL import Image, ImageTk

from .config import (
    APPEARANCE_MODE,
    COLOR_THEME,
    LOGO_PATH,
    MAX_HISTORY_ENTRIES,
    WINDOW_GEOMETRY,
    WINDOW_TITLE,
)
from .evaluator import EvaluationError, Evaluator
from .persistence import Persistence
from .utils import format_number


class CalculatorUI(ctk.CTk):
    """
    Main UI class for the Calculator application.
    """

    def __init__(self):
        super().__init__()

        # Basic window setup
        self.title(WINDOW_TITLE)
        self.geometry(WINDOW_GEOMETRY)
        self.resizable(False, False)

        ctk.set_appearance_mode(APPEARANCE_MODE)
        ctk.set_default_color_theme(COLOR_THEME)

        # Initialize services
        self.evaluator = Evaluator()
        self.persistence = Persistence()

        # State variables
        self.expression = ""
        self.equation = ctk.StringVar(value="0")

        # UI Components
        self._setup_ui()
        self._bind_keys()
        self._load_icon()

    def _setup_ui(self):
        """Creates and places UI components using grid layout."""
        self.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Entry field (read-only to prevent raw typing but allow programmatic updates)
        self.entry = ctk.CTkEntry(
            self,
            font=("Arial", 35),
            width=340,
            height=70,
            textvariable=self.equation,
            justify="right",
            state="readonly",
            fg_color="transparent",
            border_width=0,
        )
        self.entry.grid(
            row=0, column=0, columnspan=4, padx=10, pady=(20, 10), sticky="nsew"
        )

        # History button
        self.history_btn = ctk.CTkButton(
            self,
            font=("Arial", 18, "bold"),
            text="View History",
            command=self.show_history,
            fg_color="#214DBC",
            hover_color="#1a3a8f",
            height=40,
        )
        self.history_btn.grid(
            row=1, column=0, columnspan=4, padx=10, pady=(0, 20), sticky="nsew"
        )

        # Button definitions
        buttons = [
            ["C", "()", "%", "/"],
            ["7", "8", "9", "*"],
            ["4", "5", "6", "-"],
            ["1", "2", "3", "+"],
            ["+/-", "0", ".", "="],
        ]

        # Create buttons using grid
        for r, row in enumerate(buttons):
            for c, btn_text in enumerate(row):
                btn = ctk.CTkButton(
                    self,
                    text=btn_text,
                    width=75,
                    height=60,
                    corner_radius=15,
                    font=("Arial", 22, "bold"),
                    fg_color=(
                        "#214DBC"
                        if not btn_text.isdigit() and btn_text != "."
                        else "#333333"
                    ),
                    hover_color="#4B4B4B",
                    command=lambda x=btn_text: self._on_button_click(x),
                )
                # Highlight the "=" button
                if btn_text == "=":
                    btn.configure(fg_color="#FF9500", hover_color="#cc7a00")

                btn.grid(row=r + 2, column=c, padx=5, pady=5, sticky="nsew")

    def _on_button_click(self, char: str):
        """Handles button click events."""
        if char == "C":
            self.clear()
        elif char == "=":
            self.solve()
        elif char == "+/-":
            self.toggle_sign()
        elif char == "()":
            self._handle_parentheses()
        else:
            self.show(char)

    def _handle_parentheses(self):
        """Smart parentheses handling."""
        open_count = self.expression.count("(")
        close_count = self.expression.count(")")

        if (
            open_count > close_count
            and self.expression
            and self.expression[-1].isdigit()
        ):
            self.show(")")
        else:
            self.show("(")

    def show(self, value: str):
        """Adds a value to the current expression."""
        if self.equation.get() == "0" and value not in "+-*/%":
            self.expression = str(value)
        else:
            # Prevent multiple operators in a row (simple check)
            if self.expression and self.expression[-1] in "+-*/%" and value in "+-*/%":
                self.expression = self.expression[:-1] + value
            else:
                self.expression += str(value)

        self.equation.set(self.expression)

    def clear(self):
        """Clears the current expression."""
        self.expression = ""
        self.equation.set("0")

    def toggle_sign(self):
        """Toggles the sign of the current expression."""
        if not self.expression or self.expression == "0":
            return

        try:
            # If it's a simple number
            if re.match(r"^-?[\d\.]+$", self.expression):
                val = float(self.expression)
                self.expression = format_number(-val)
            else:
                # If it's a complex expression, wrap in parens and negate
                if self.expression.startswith("-(") and self.expression.endswith(")"):
                    self.expression = self.expression[2:-1]
                else:
                    self.expression = f"-({self.expression})"
        except ValueError:
            pass

        self.equation.set(self.expression)

    def solve(self):
        """Evaluates the expression and saves to history."""
        if not self.expression:
            return

        try:
            # Pre-process for history (trying to extract operands if simple)
            # Heuristic to satisfy the specific save_history signature
            clean_expr = self.expression.replace("×", "*").replace("÷", "/")

            # Simple binary operation match
            match = re.match(r"^([\d\.\-]+)\s*([\+\-\*/%])\s*([\d\.\-]+)$", clean_expr)

            result = self.evaluator.evaluate(self.expression)

            if match:
                op1 = float(match.group(1))
                op = match.group(2)
                op2 = float(match.group(3))
            else:
                # For complex expressions, we store the whole thing in 'operation'
                # and 0 in operands as a fallback.
                op1 = 0.0
                op = self.expression
                op2 = 0.0

            self.persistence.save_history(op1, op, op2, result)

            formatted_result = format_number(result)
            self.equation.set(formatted_result)
            self.expression = formatted_result
        except EvaluationError:
            self.equation.set("Error")
            self.expression = ""
        except Exception:
            self.equation.set("Error")
            self.expression = ""

    def show_history(self):
        """Displays the history window."""
        history_win = ctk.CTkToplevel(self)
        history_win.title("History")
        history_win.geometry("400x550")
        history_win.attributes("-topmost", True)

        label = ctk.CTkLabel(
            history_win, text="Calculation History", font=("Arial", 22, "bold")
        )
        label.pack(pady=15)

        # Scrollable frame for history entries
        scroll_frame = ctk.CTkScrollableFrame(history_win, width=360, height=380)
        scroll_frame.pack(padx=20, pady=10, fill="both", expand=True)

        history_data = self.persistence.get_history(limit=MAX_HISTORY_ENTRIES)

        if not history_data:
            ctk.CTkLabel(scroll_frame, text="No history yet", font=("Arial", 14)).pack(
                pady=20
            )
        else:
            for row in history_data:
                self._create_history_item(scroll_frame, row)

        # Export button
        export_btn = ctk.CTkButton(
            history_win,
            text="Export to CSV",
            font=("Arial", 14, "bold"),
            command=lambda: self._export_history(history_win),
            height=40,
        )
        export_btn.pack(pady=20, padx=20, fill="x")

    def _create_history_item(self, parent, row):
        """Creates a single history item widget."""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=5)

        if row["operand1"] == 0.0 and row["operand2"] == 0.0:
            expr_text = f"{row['operation']} ="
        else:
            op1 = format_number(row["operand1"])
            op2 = format_number(row["operand2"])
            expr_text = f"{op1} {row['operation']} {op2} ="

        result_text = format_number(row["result"])

        item_text = f"{expr_text} {result_text}"

        ts_label = ctk.CTkLabel(
            frame, text=row["timestamp"], font=("Arial", 10), text_color="gray"
        )
        ts_label.pack(anchor="w", padx=5)

        res_label = ctk.CTkLabel(
            frame,
            text=item_text,
            fg_color="#214DBC",
            font=("Arial", 13),
            anchor="w",
            corner_radius=10,
            padx=15,
            pady=8,
        )
        res_label.pack(fill="both", padx=5)

    def _export_history(self, parent):
        """Handles CSV export."""
        filename = fd.asksaveasfilename(
            parent=parent,
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="calculator_history.csv",
        )
        if filename:
            if self.persistence.export_to_csv(filename):
                # Could add a toast/notification here
                pass

    def _bind_keys(self):
        """Binds keyboard events to calculator functions."""
        self.bind("<Key>", self._on_key_press)

    def _on_key_press(self, event):
        """Handles physical keyboard input."""
        key = event.keysym
        char = event.char

        if char.isdigit() or char in "+-*/%.()":
            self.show(char)
        elif char == "*":
            self.show("*")
        elif char == "/":
            self.show("/")
        elif key == "Return" or key == "KP_Enter":
            self.solve()
        elif key == "BackSpace":
            self._handle_backspace()
        elif key == "Escape":
            self.clear()

    def _handle_backspace(self):
        """Removes the last character from the expression."""
        if self.expression:
            self.expression = self.expression[:-1]
            if not self.expression:
                self.equation.set("0")
            else:
                self.equation.set(self.expression)

    def _load_icon(self):
        """Loads the application icon."""
        try:
            if LOGO_PATH.exists():
                img = Image.open(LOGO_PATH)
                # Keep reference to avoid garbage collection
                self.icon_photo = ImageTk.PhotoImage(img)
                self.iconphoto(False, self.icon_photo)
                # For CustomTkinter top levels sometimes need extra call
                self.after(250, lambda: self.iconphoto(False, self.icon_photo))
        except Exception:
            pass

    def run(self):
        """Starts the application main loop."""
        self.mainloop()
