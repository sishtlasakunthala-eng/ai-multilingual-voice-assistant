"""Tkinter GUI for the voice assistant."""

import threading
import tkinter as tk
from tkinter import scrolledtext


class AssistantGUI:
    """Desktop interface that connects voice input to command handling."""

    def __init__(self, voice_engine, command_handler, memory_manager):
        self.voice_engine = voice_engine
        self.command_handler = command_handler
        self.memory_manager = memory_manager

        self.colors = {
            "page": "#07111f",
            "panel": "#0f1b2d",
            "panel_alt": "#12233d",
            "accent": "#f97316",
            "accent_soft": "#fb923c",
            "mint": "#34d399",
            "sky": "#38bdf8",
            "text": "#f8fafc",
            "muted": "#bfd4ea",
            "danger": "#fb7185",
            "ink": "#04101d",
        }

        self.root = tk.Tk()
        self.root.title("AI Voice Assistant")
        self.root.geometry("920x600")
        self.root.minsize(760, 520)
        self.root.configure(bg=self.colors["page"])

        self.is_listening = False
        self.listen_session = 0
        self.entry_placeholder = "Type command here... ex: what is my name"
        self.voice_reply_var = tk.BooleanVar(value=False)
        self._build_ui()
        self._show_welcome_message()
        self._refresh_side_panel()

    def _build_ui(self):
        """Create the GUI widgets."""
        self.root.bind("<Control-l>", lambda _event: self.start_listening())

        shell = tk.Frame(self.root, bg=self.colors["page"])
        shell.pack(fill="both", expand=True, padx=22, pady=20)

        hero = tk.Frame(shell, bg=self.colors["page"])
        hero.pack(fill="x", pady=(0, 16))

        badge = tk.Label(
            hero,
            text="VOICE-FIRST | MEMORY | MULTILINGUAL",
            font=("Trebuchet MS", 10, "bold"),
            fg=self.colors["accent_soft"],
            bg=self.colors["page"],
        )
        badge.pack(anchor="w")

        title = tk.Label(
            hero,
            text="AI-Powered Multilingual Voice Assistant",
            font=("Georgia", 24, "bold"),
            fg=self.colors["text"],
            bg=self.colors["page"],
        )
        title.pack(anchor="w", pady=(6, 2))

        subtitle = tk.Label(
            hero,
            text=(
                "Built for natural English, Telugu, and mixed speech with memory, humor mode, "
                "and an accessibility-first voice workflow."
            ),
            font=("Trebuchet MS", 11),
            fg=self.colors["muted"],
            bg=self.colors["page"],
        )
        subtitle.pack(anchor="w")

        content = tk.Frame(shell, bg=self.colors["page"])
        content.pack(fill="both", expand=True)

        chat_panel = tk.Frame(content, bg=self.colors["panel"], highlightthickness=1, highlightbackground="#1f3a57")
        chat_panel.pack(side="left", fill="both", expand=True, padx=(0, 14))

        side_panel = tk.Frame(content, bg=self.colors["panel_alt"], width=250, highlightthickness=1, highlightbackground="#27415f")
        side_panel.pack(side="right", fill="y")
        side_panel.pack_propagate(False)

        status_row = tk.Frame(chat_panel, bg=self.colors["panel"])
        status_row.pack(fill="x", padx=20, pady=(18, 10))

        self.orb = tk.Canvas(
            status_row,
            width=26,
            height=26,
            bg=self.colors["panel"],
            highlightthickness=0,
            bd=0,
        )
        self.orb.pack(side="left")
        self._draw_orb(self.colors["mint"])

        self.status_label = tk.Label(
            status_row,
            text="Status: Ready",
            font=("Trebuchet MS", 12, "bold"),
            fg=self.colors["sky"],
            bg=self.colors["panel"],
            anchor="w",
        )
        self.status_label.pack(side="left", padx=(10, 0))

        self.output_box = scrolledtext.ScrolledText(
            chat_panel,
            wrap=tk.WORD,
            font=("Consolas", 11),
            bg=self.colors["ink"],
            fg=self.colors["text"],
            insertbackground=self.colors["text"],
            relief="flat",
            padx=14,
            pady=14,
            height=20,
        )
        self.output_box.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        self.output_box.configure(state="disabled")

        control_bar = tk.Frame(chat_panel, bg=self.colors["panel"])
        control_bar.pack(fill="x", padx=20, pady=(0, 12))

        self.mic_button = tk.Button(
            control_bar,
            text="Start Listening",
            command=self.start_listening,
            font=("Trebuchet MS", 13, "bold"),
            bg=self.colors["accent"],
            fg=self.colors["ink"],
            activebackground=self.colors["accent_soft"],
            activeforeground=self.colors["ink"],
            relief="flat",
            padx=18,
            pady=12,
            cursor="hand2",
        )
        self.mic_button.pack(side="left")

        self.tip_label = tk.Label(
            control_bar,
            text="Ctrl+L for the mic. Voice replies are off by default for speed.",
            font=("Trebuchet MS", 10),
            fg=self.colors["muted"],
            bg=self.colors["panel"],
        )
        self.tip_label.pack(side="left", padx=16)

        voice_toggle = tk.Checkbutton(
            control_bar,
            text="Speak Replies",
            variable=self.voice_reply_var,
            font=("Trebuchet MS", 10, "bold"),
            fg=self.colors["text"],
            bg=self.colors["panel"],
            activebackground=self.colors["panel"],
            activeforeground=self.colors["text"],
            selectcolor="#17304f",
            relief="flat",
            cursor="hand2",
        )
        voice_toggle.pack(side="right")

        entry_title = tk.Label(
            chat_panel,
            text="Type Command",
            font=("Trebuchet MS", 11, "bold"),
            fg=self.colors["accent_soft"],
            bg=self.colors["panel"],
        )
        entry_title.pack(anchor="w", padx=20, pady=(0, 8))

        input_bar = tk.Frame(chat_panel, bg=self.colors["panel"])
        input_bar.pack(fill="x", padx=20, pady=(0, 14))

        self.text_entry = tk.Entry(
            input_bar,
            font=("Trebuchet MS", 12),
            bg="#ecfeff",
            fg="#64748b",
            relief="flat",
        )
        self.text_entry.pack(side="left", fill="x", expand=True, ipady=11)
        self.text_entry.insert(0, self.entry_placeholder)
        self.text_entry.bind("<Return>", self.submit_typed_command)
        self.text_entry.bind("<FocusIn>", self._clear_placeholder)
        self.text_entry.bind("<FocusOut>", self._restore_placeholder)

        self.send_button = tk.Button(
            input_bar,
            text="Send",
            command=self.submit_typed_command,
            font=("Trebuchet MS", 12, "bold"),
            bg=self.colors["mint"],
            fg=self.colors["ink"],
            activebackground="#6ee7b7",
            activeforeground=self.colors["ink"],
            relief="flat",
            padx=18,
            pady=10,
            cursor="hand2",
        )
        self.send_button.pack(side="left", padx=(12, 0))

        quick_bar = tk.Frame(chat_panel, bg=self.colors["panel"])
        quick_bar.pack(fill="x", padx=20, pady=(0, 12))

        quick_examples = [
            "remember my favorite color is blue",
            "what do you remember about me",
            "funny mode",
            "youtube open cheyyi",
        ]
        for index, example in enumerate(quick_examples):
            button = tk.Button(
                quick_bar,
                text=example,
                command=lambda value=example: self._fill_example(value),
                font=("Trebuchet MS", 9),
                bg="#17304f",
                fg=self.colors["text"],
                activebackground="#21466f",
                activeforeground=self.colors["text"],
                relief="flat",
                padx=10,
                pady=7,
                cursor="hand2",
            )
            button.grid(row=index // 2, column=index % 2, padx=4, pady=4, sticky="ew")

        quick_bar.grid_columnconfigure(0, weight=1)
        quick_bar.grid_columnconfigure(1, weight=1)

        self._build_side_panel(side_panel)
        self.root.after(200, self._focus_text_entry)

    def _build_side_panel(self, side_panel):
        tk.Label(
            side_panel,
            text="Assistant Snapshot",
            font=("Georgia", 18, "bold"),
            fg=self.colors["text"],
            bg=self.colors["panel_alt"],
        ).pack(anchor="w", padx=18, pady=(18, 6))

        tk.Label(
            side_panel,
            text="Made for fast access when the screen is hard to use.",
            font=("Trebuchet MS", 10),
            fg=self.colors["muted"],
            bg=self.colors["panel_alt"],
            wraplength=240,
            justify="left",
        ).pack(anchor="w", padx=18)

        info_card = tk.Frame(side_panel, bg="#17304f")
        info_card.pack(fill="x", padx=18, pady=16)

        self.mode_value = self._info_row(info_card, "Mode")
        self.memory_count_value = self._info_row(info_card, "Saved memories")
        self.last_command_value = self._info_row(info_card, "Last command")

        memory_card = tk.Frame(side_panel, bg="#102640")
        memory_card.pack(fill="both", expand=True, padx=18, pady=(0, 16))

        tk.Label(
            memory_card,
            text="Last Remembered",
            font=("Trebuchet MS", 11, "bold"),
            fg=self.colors["accent_soft"],
            bg="#102640",
        ).pack(anchor="w", padx=14, pady=(14, 8))

        self.last_memory_label = tk.Label(
            memory_card,
            text="Nothing stored yet.",
            font=("Trebuchet MS", 10),
            fg=self.colors["text"],
            bg="#102640",
            wraplength=235,
            justify="left",
        )
        self.last_memory_label.pack(anchor="w", padx=14)

        tk.Label(
            memory_card,
            text="Suggestions",
            font=("Trebuchet MS", 11, "bold"),
            fg=self.colors["accent_soft"],
            bg="#102640",
        ).pack(anchor="w", padx=14, pady=(16, 8))

        self.suggestions_label = tk.Label(
            memory_card,
            text=(
                "Try saying:\n"
                "remember my college is ...\n"
                "what is my name\n"
                "i am feeling sad\n"
                "humor mode"
            ),
            font=("Trebuchet MS", 10),
            fg=self.colors["muted"],
            bg="#102640",
            wraplength=235,
            justify="left",
        )
        self.suggestions_label.pack(anchor="w", padx=14, pady=(0, 16))

    def _info_row(self, parent, title):
        row = tk.Frame(parent, bg="#17304f")
        row.pack(fill="x", padx=12, pady=10)

        tk.Label(
            row,
            text=title,
            font=("Trebuchet MS", 10),
            fg=self.colors["muted"],
            bg="#17304f",
        ).pack(anchor="w")

        value = tk.Label(
            row,
            text="--",
            font=("Trebuchet MS", 12, "bold"),
            fg=self.colors["text"],
            bg="#17304f",
        )
        value.pack(anchor="w", pady=(4, 0))
        return value

    def _draw_orb(self, color):
        self.orb.delete("all")
        self.orb.create_oval(4, 4, 22, 22, fill=color, outline="")

    def _fill_example(self, value):
        self.text_entry.delete(0, tk.END)
        self.text_entry.insert(0, value)
        self.text_entry.config(fg=self.colors["ink"])
        self.text_entry.focus_set()

    def _focus_text_entry(self):
        self.text_entry.focus_set()
        self._clear_placeholder()

    def _clear_placeholder(self, event=None):
        if self.text_entry.get() == self.entry_placeholder:
            self.text_entry.delete(0, tk.END)
            self.text_entry.config(fg=self.colors["ink"])

    def _restore_placeholder(self, event=None):
        if self.text_entry.get().strip():
            return
        self.text_entry.insert(0, self.entry_placeholder)
        self.text_entry.config(fg="#64748b")

    def _show_welcome_message(self):
        """Display a greeting when the app starts."""
        greeting = self.command_handler.get_personal_greeting()
        self._append_message("Assistant", greeting)

    def _append_message(self, speaker, message):
        """Add a message to the conversation area."""
        self.output_box.configure(state="normal")
        self.output_box.insert(tk.END, f"{speaker}: {message}\n\n")
        self.output_box.see(tk.END)
        self.output_box.configure(state="disabled")

    def _set_status(self, text, color=None):
        accent = color or self.colors["sky"]
        self.status_label.config(text=f"Status: {text}", fg=accent)
        self._draw_orb(accent)

    def _refresh_side_panel(self):
        self.mode_value.config(text=self.memory_manager.get_preferred_tone().title())
        self.memory_count_value.config(text=str(self.memory_manager.get_memory_count()))

        last_command = self.memory_manager.data.get("last_command", "") or "Waiting for input"
        self.last_command_value.config(text=last_command.replace("_", " ").title())

        last_memory = self.memory_manager.get_last_memory() or "Nothing stored yet."
        self.last_memory_label.config(text=last_memory)

    def start_listening(self):
        """Start voice capture in a background thread."""
        if self.is_listening:
            return

        self.is_listening = True
        self.listen_session += 1
        current_session = self.listen_session
        self.mic_button.config(state="disabled", text="Listening...")
        self._set_status("Listening...", self.colors["accent"])
        self.root.after(5000, lambda: self._handle_listen_timeout(current_session))

        worker = threading.Thread(
            target=self._listen_and_process,
            args=(current_session,),
            daemon=True,
        )
        worker.start()

    def _listen_and_process(self, session_id):
        """Listen, process the command, then update the UI."""
        try:
            heard_text = self.voice_engine.listen()
            self.root.after(0, lambda: self._set_status("Processing command...", self.colors["sky"]))
            response = self.command_handler.handle_command(heard_text)
            self.root.after(0, self._update_after_success, session_id, heard_text, response)
            self.root.after(0, lambda: self._speak_if_enabled(response))
        except Exception as error:  # Broad on purpose for beginner-friendly UI recovery.
            self.root.after(0, self._update_after_error, session_id, str(error))

    def _update_after_success(self, session_id, heard_text, response):
        if session_id != self.listen_session:
            return
        self._append_message("You", heard_text)
        self._append_message("Assistant", response)
        self._set_status("Ready", self.colors["mint"])
        self.mic_button.config(state="normal", text="Start Listening")
        self.is_listening = False
        self._refresh_side_panel()

    def _update_after_error(self, session_id, error_message):
        if session_id != self.listen_session:
            return
        self._append_message("Assistant", error_message)
        self._set_status("Error or unclear audio", self.colors["danger"])
        self.mic_button.config(state="normal", text="Try Again")
        self.is_listening = False
        self._refresh_side_panel()

    def _handle_listen_timeout(self, session_id):
        """Reset the UI if a listening attempt appears stuck."""
        if not self.is_listening or session_id != self.listen_session:
            return

        self._append_message(
            "Assistant",
            "Voice capture took too long. Please try the mic again or type your command below.",
        )
        self._set_status("Mic timed out. You can type below.", self.colors["danger"])
        self.mic_button.config(state="normal", text="Try Again")
        self.is_listening = False
        self._refresh_side_panel()

    def submit_typed_command(self, event=None):
        """Allow the assistant to work even when the mic is unavailable."""
        typed_text = self.text_entry.get().strip()
        if not typed_text or typed_text == self.entry_placeholder:
            return

        self.text_entry.delete(0, tk.END)
        self._restore_placeholder()
        self._append_message("You", typed_text)
        self._set_status("Processing typed command...", self.colors["sky"])

        response = self.command_handler.handle_command(typed_text)
        self._append_message("Assistant", response)
        self._set_status("Ready", self.colors["mint"])
        self._refresh_side_panel()

        self._speak_if_enabled(response)

    def _speak_if_enabled(self, response):
        if not self.voice_reply_var.get():
            return

        short_response = self._compact_for_speech(response)
        threading.Thread(
            target=self.voice_engine.speak,
            args=(short_response,),
            daemon=True,
        ).start()

    def _compact_for_speech(self, response):
        sentence = (response or "").strip().split(".")[0].strip()
        return sentence or response

    def run(self):
        """Start the Tkinter event loop."""
        self.root.mainloop()
