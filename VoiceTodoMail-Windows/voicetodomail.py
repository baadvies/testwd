#!/usr/bin/env python3
"""
VoiceTodoMail - Windows Desktop Versie
Spreek je gedachten/to-do's in en stuur ze naar je e-mail.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import speech_recognition as sr
import webbrowser
import urllib.parse
import json
import os
import threading
from datetime import datetime
from pathlib import Path


class VoiceTodoMailApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("VoiceTodoMail")
        self.root.geometry("500x600")
        self.root.resizable(False, False)

        # Instellingen bestand pad
        self.settings_file = Path.home() / ".voicetodomail_settings.json"

        # Status variabelen
        self.is_listening = False
        self.recognizer = sr.Recognizer()

        # UI opzetten
        self.setup_ui()

        # Instellingen laden
        self.load_settings()

    def setup_ui(self):
        # Hoofdframe met padding
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Titel
        title_label = ttk.Label(
            main_frame,
            text="VoiceTodoMail",
            font=("Segoe UI", 24, "bold")
        )
        title_label.pack(pady=(0, 10))

        subtitle_label = ttk.Label(
            main_frame,
            text="Spreek je gedachten in en stuur naar e-mail",
            font=("Segoe UI", 10)
        )
        subtitle_label.pack(pady=(0, 20))

        # E-mail invoer
        email_frame = ttk.LabelFrame(main_frame, text="E-mailadres", padding="10")
        email_frame.pack(fill=tk.X, pady=(0, 15))

        self.email_var = tk.StringVar()
        self.email_entry = ttk.Entry(
            email_frame,
            textvariable=self.email_var,
            font=("Segoe UI", 11),
            width=40
        )
        self.email_entry.pack(fill=tk.X)

        # Auto-verzenden optie
        self.auto_send_var = tk.BooleanVar(value=False)
        auto_send_check = ttk.Checkbutton(
            main_frame,
            text="Automatisch verzenden na inspreken",
            variable=self.auto_send_var
        )
        auto_send_check.pack(pady=(0, 20))

        # Opnameknop (grote ronde knop simuleren)
        self.record_button = tk.Button(
            main_frame,
            text="Klik om te spreken",
            font=("Segoe UI", 14, "bold"),
            width=20,
            height=3,
            bg="#2196F3",
            fg="white",
            activebackground="#1976D2",
            activeforeground="white",
            relief=tk.RAISED,
            cursor="hand2",
            command=self.toggle_listening
        )
        self.record_button.pack(pady=15)

        # Status label
        self.status_var = tk.StringVar(value="Druk op de knop om te beginnen")
        status_label = ttk.Label(
            main_frame,
            textvariable=self.status_var,
            font=("Segoe UI", 10)
        )
        status_label.pack(pady=(0, 15))

        # Herkende tekst frame
        text_frame = ttk.LabelFrame(main_frame, text="Herkende tekst", padding="10")
        text_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        self.recognized_text = tk.Text(
            text_frame,
            height=8,
            width=50,
            font=("Segoe UI", 11),
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.recognized_text.pack(fill=tk.BOTH, expand=True)

        # Scrollbar voor tekst
        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.recognized_text.yview)
        self.recognized_text.configure(yscrollcommand=scrollbar.set)

        # Verzendknop
        self.send_button = ttk.Button(
            main_frame,
            text="Verzenden naar e-mail",
            command=self.send_email,
            state=tk.DISABLED
        )
        self.send_button.pack(pady=(0, 10), fill=tk.X)

        # Info label
        info_label = ttk.Label(
            main_frame,
            text="Tip: Spreek duidelijk en niet te snel",
            font=("Segoe UI", 9),
            foreground="gray"
        )
        info_label.pack()

    def load_settings(self):
        """Laad opgeslagen instellingen."""
        try:
            if self.settings_file.exists():
                with open(self.settings_file, 'r') as f:
                    settings = json.load(f)
                    self.email_var.set(settings.get('email', ''))
                    self.auto_send_var.set(settings.get('auto_send', False))
        except Exception:
            pass

    def save_settings(self):
        """Sla instellingen op."""
        try:
            settings = {
                'email': self.email_var.get(),
                'auto_send': self.auto_send_var.get()
            }
            with open(self.settings_file, 'w') as f:
                json.dump(settings, f)
        except Exception:
            pass

    def toggle_listening(self):
        """Start of stop luisteren."""
        if self.is_listening:
            self.stop_listening()
        else:
            self.start_listening()

    def start_listening(self):
        """Start spraakherkenning in aparte thread."""
        self.is_listening = True
        self.record_button.config(bg="#F44336", text="Luisteren...")
        self.status_var.set("Luisteren... Spreek nu!")
        self.send_button.config(state=tk.DISABLED)

        # Start luisteren in aparte thread
        thread = threading.Thread(target=self.listen_for_speech)
        thread.daemon = True
        thread.start()

    def stop_listening(self):
        """Stop spraakherkenning."""
        self.is_listening = False
        self.record_button.config(bg="#2196F3", text="Klik om te spreken")
        self.status_var.set("Gestopt")

    def listen_for_speech(self):
        """Luister naar spraak en herken tekst."""
        try:
            with sr.Microphone() as source:
                # Pas aan voor omgevingsgeluid
                self.update_status("Aanpassen aan omgevingsgeluid...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)

                self.update_status("Spreek nu...")

                # Luister naar audio
                audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=30)

                self.update_status("Verwerken...")

                # Herken spraak met Google (Nederlands)
                text = self.recognizer.recognize_google(audio, language="nl-NL")

                # Update UI in main thread
                self.root.after(0, lambda: self.on_speech_recognized(text))

        except sr.WaitTimeoutError:
            self.root.after(0, lambda: self.on_speech_error("Geen spraak gedetecteerd (timeout)"))
        except sr.UnknownValueError:
            self.root.after(0, lambda: self.on_speech_error("Spraak niet herkend, probeer opnieuw"))
        except sr.RequestError as e:
            self.root.after(0, lambda: self.on_speech_error(f"Netwerkfout: {e}"))
        except Exception as e:
            self.root.after(0, lambda: self.on_speech_error(f"Fout: {e}"))
        finally:
            self.is_listening = False
            self.root.after(0, self.reset_button)

    def update_status(self, text):
        """Update status label."""
        self.root.after(0, lambda: self.status_var.set(text))

    def reset_button(self):
        """Reset de opnameknop."""
        self.record_button.config(bg="#2196F3", text="Klik om te spreken")

    def on_speech_recognized(self, text):
        """Callback wanneer spraak is herkend."""
        self.recognized_text.config(state=tk.NORMAL)
        self.recognized_text.delete(1.0, tk.END)
        self.recognized_text.insert(tk.END, text)
        self.recognized_text.config(state=tk.DISABLED)

        self.status_var.set("Tekst herkend!")
        self.send_button.config(state=tk.NORMAL)

        # Auto-verzenden indien ingeschakeld
        if self.auto_send_var.get():
            self.send_email()

    def on_speech_error(self, error_message):
        """Callback bij spraakherkenningsfout."""
        self.status_var.set(error_message)

    def send_email(self):
        """Stuur de herkende tekst naar e-mail."""
        email = self.email_var.get().strip()

        if not email:
            messagebox.showwarning("Waarschuwing", "Vul eerst je e-mailadres in")
            self.email_entry.focus()
            return

        # E-mail opslaan
        self.save_settings()

        # Haal tekst op
        self.recognized_text.config(state=tk.NORMAL)
        text = self.recognized_text.get(1.0, tk.END).strip()
        self.recognized_text.config(state=tk.DISABLED)

        if not text:
            messagebox.showwarning("Waarschuwing", "Spreek eerst een bericht in")
            return

        # Maak e-mail inhoud
        current_date = datetime.now().strftime("%d-%m-%Y %H:%M")
        subject = f"To-Do: {current_date}"
        body = f"""Nieuwe to-do item ingesproken op {current_date}:

{text}

---
Verzonden via VoiceTodoMail (Windows)"""

        # Open standaard e-mail client via mailto link
        mailto_url = f"mailto:{email}?subject={urllib.parse.quote(subject)}&body={urllib.parse.quote(body)}"

        try:
            webbrowser.open(mailto_url)
            self.status_var.set("E-mail client geopend!")

            # Reset herkende tekst
            self.recognized_text.config(state=tk.NORMAL)
            self.recognized_text.delete(1.0, tk.END)
            self.recognized_text.config(state=tk.DISABLED)
            self.send_button.config(state=tk.DISABLED)

        except Exception as e:
            messagebox.showerror("Fout", f"Kon e-mail client niet openen: {e}")

    def run(self):
        """Start de applicatie."""
        self.root.mainloop()


def main():
    app = VoiceTodoMailApp()
    app.run()


if __name__ == "__main__":
    main()
