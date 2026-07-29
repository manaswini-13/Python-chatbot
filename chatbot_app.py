"""
Brutalist Desktop Chatbot with local system actions.
Requires: customtkinter (pip install customtkinter)
Run: python chatbot_app.py
"""

import os
import platform
import subprocess
import webbrowser
from datetime import datetime
from tkinter import filedialog

import customtkinter as ctk

ctk.set_appearance_mode("dark")

# ----------------------------- System actions -----------------------------

KNOWN_FOLDERS = {
    "downloads": "Downloads",
    "documents": "Documents",
    "desktop": "Desktop",
    "pictures": "Pictures",
    "music": "Music",
    "videos": "Videos",
}


def open_path_in_explorer(path: str) -> str:
    """Open a folder path in the OS's native file explorer."""
    if not os.path.isdir(path):
        return f"[ERR] FOLDER NOT FOUND: {path}"
    try:
        system = platform.system()
        if system == "Windows":
            os.startfile(path)  # type: ignore[attr-defined]
        elif system == "Darwin":
            subprocess.run(["open", path], check=False)
        else:
            subprocess.run(["xdg-open", path], check=False)
        return f"[SUCCESS] OPENED: {path}"
    except Exception as e:
        return f"[FAIL] COULD NOT OPEN FOLDER ({e})"


def open_folder_via_picker() -> str:
    """Show a native folder picker, then open the chosen folder."""
    folder = filedialog.askdirectory(title="Select a folder to open")
    if not folder:
        return "[CANCELLED] NO FOLDER SELECTED."
    return open_path_in_explorer(folder)


def open_known_folder(keyword: str) -> str:
    home = os.path.expanduser("~")
    target = os.path.join(home, KNOWN_FOLDERS[keyword])
    return open_path_in_explorer(target)


def get_time_string() -> str:
    return "TIME: " + datetime.now().strftime("%H:%M:%S | %A, %B %d, %Y")


def open_google() -> str:
    webbrowser.open("https://www.google.com")
    return "[EXEC] LAUNCHING GOOGLE..."


# ----------------------------- Command router -----------------------------

def handle_command(raw_text: str) -> str:
    text = raw_text.lower().strip()

    if any(p in text for p in ["browse folder", "choose folder", "select folder", "pick a folder", "open folder"]):
        return open_folder_via_picker()

    if text.startswith("open") or "folder" in text:
        for keyword in KNOWN_FOLDERS:
            if keyword in text:
                return open_known_folder(keyword)

    if any(p in text for p in ["time", "what time is it", "current time"]):
        return get_time_string()

    if "google" in text and ("open" in text or "search" in text or "browser" in text):
        return open_google()

    if text in ("hi", "hello", "hey"):
        return "SYSTEM READY. TYPE 'HELP' FOR COMMAND LIST."

    if text in ("help", "what can you do", "commands"):
        return (
            "AVAILABLE COMMANDS:\n"
            "• 'open folder'  -> Trigger Folder Picker\n"
            "• 'open downloads' / 'documents' / 'desktop'\n"
            "• 'time'         -> Print System Time\n"
            "• 'open google'   -> Launch Web Browser"
        )

    return "COMMAND UNKNOWN. TYPE 'HELP' FOR OPTIONS."


# ----------------------------- Neo-Brutalist UI -----------------------------

class ChatBotApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SYSTEM_ASSISTANT // V1.0")
        self.geometry("560x680")
        self.minsize(450, 520)
        
        # Stark brutalist background
        self.configure(fg_color="#000000")

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Header Bar
        header = ctk.CTkFrame(self, fg_color="#CCFF00", corner_radius=0, height=45)
        header.grid(row=0, column=0, sticky="ew")
        header_label = ctk.CTkLabel(
            header, 
            text="/// TERMINAL_BOT", 
            text_color="#000000", 
            font=ctk.CTkFont(family="Courier", size=16, weight="bold")
        )
        header_label.pack(side="left", padx=15, pady=8)

        # Chat display area
        self.chat_frame = ctk.CTkScrollableFrame(
            self, 
            fg_color="#000000", 
            corner_radius=0,
            border_width=2,
            border_color="#FFFFFF"
        )
        self.chat_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=15)
        self.chat_frame.grid_columnconfigure(0, weight=1)
        self.msg_row = 0

        # Input area container
        input_container = ctk.CTkFrame(self, fg_color="#000000", corner_radius=0)
        input_container.grid(row=2, column=0, sticky="ew", padx=15, pady=(0, 15))
        input_container.grid_columnconfigure(0, weight=1)

        self.entry = ctk.CTkEntry(
            input_container,
            placeholder_text="TYPE COMMAND HERE...",
            height=48,
            corner_radius=0,
            fg_color="#121212",
            border_width=2,
            border_color="#FFFFFF",
            text_color="#FFFFFF",
            placeholder_text_color="#666666",
            font=ctk.CTkFont(family="Courier", size=13, weight="bold")
        )
        self.entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.entry.bind("<Return>", lambda event: self.send_message())

        send_btn = ctk.CTkButton(
            input_container,
            text="SEND",
            width=90,
            height=48,
            corner_radius=0,
            fg_color="#CCFF00",
            hover_color="#A3CC00",
            text_color="#000000",
            border_width=2,
            border_color="#FFFFFF",
            font=ctk.CTkFont(family="Courier", size=13, weight="bold"),
            command=self.send_message,
        )
        send_btn.grid(row=0, column=1, padx=(0, 8))

        folder_btn = ctk.CTkButton(
            input_container,
            text="DIR",
            width=70,
            height=48,
            corner_radius=0,
            fg_color="#FFFFFF",
            hover_color="#CCCCCC",
            text_color="#000000",
            border_width=2,
            border_color="#FFFFFF",
            font=ctk.CTkFont(family="Courier", size=13, weight="bold"),
            command=self.quick_open_folder,
        )
        folder_btn.grid(row=0, column=2)

        self.add_message("Assistant", "SYSTEM INITIALIZED. TYPE 'HELP' FOR COMMANDS.")

    def add_message(self, sender: str, message: str):
        is_user = sender == "You"
        
        # Brutalist Color Palette
        bubble_bg = "#121212" if is_user else "#000000"
        border_col = "#CCFF00" if is_user else "#FFFFFF"
        text_col = "#CCFF00" if is_user else "#FFFFFF"
        anchor = "e" if is_user else "w"

        # Message Container Frame for crisp borders
        msg_box = ctk.CTkFrame(
            self.chat_frame,
            fg_color=bubble_bg,
            corner_radius=0,
            border_width=2,
            border_color=border_col
        )
        
        lbl = ctk.CTkLabel(
            msg_box,
            text=f"[{sender.upper()}]\n{message}",
            justify="left",
            wraplength=360,
            text_color=text_col,
            font=ctk.CTkFont(family="Courier", size=12, weight="bold"),
            padx=12,
            pady=10,
        )
        lbl.pack()

        msg_box.grid(row=self.msg_row, column=0, sticky=anchor, padx=5, pady=6)
        self.msg_row += 1

        # Auto-scroll
        self.after(50, lambda: self.chat_frame._parent_canvas.yview_moveto(1.0))

    def send_message(self):
        text = self.entry.get().strip()
        if not text:
            return
        self.entry.delete(0, "end")
        self.add_message("You", text)
        response = handle_command(text)
        self.add_message("Assistant", response)

    def quick_open_folder(self):
        response = open_folder_via_picker()
        self.add_message("Assistant", response)


if __name__ == "__main__":
    app = ChatBotApp()
    app.mainloop()