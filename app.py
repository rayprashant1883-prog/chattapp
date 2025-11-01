# app.py
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty
from kivy.lang import Builder
import requests, threading, os

# Replace with your deployed cloud server URL
SERVER_URL = "https://your-cloud-server-url"

Builder.load_file(os.path.join(os.path.dirname(__file__), "chat.kv"))

class ChatRoot(BoxLayout):
    chat_text = StringProperty("")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.username = ""
        self.password = ""

    def login(self):
        self.username = self.ids.username.text.strip() or "User"
        self.password = self.ids.password.text.strip() or "123"

        def do_login():
            try:
                response = requests.post(f"{SERVER_URL}/login", json={
                    "username": self.username,
                    "password": self.password
                }).json()
                if response.get("status") == "ok":
                    self.chat_text += f"Welcome {self.username}\n"
                    self.load_messages()
                else:
                    self.chat_text += "Login failed: " + response.get("reason", "") + "\n"
            except Exception as e:
                self.chat_text += f"Connection error: {e}\n"

        threading.Thread(target=do_login, daemon=True).start()

    def send_message(self):
        msg = self.ids.message.text.strip()
        if not msg:
            return
        self.ids.message.text = ""

        def do_send():
            try:
                response = requests.post(f"{SERVER_URL}/send", json={
                    "username": self.username,
                    "msg": msg
                }).json()
                if response.get("status") == "ok":
                    self.chat_text += response.get("message") + "\n"
            except Exception as e:
                self.chat_text += f"Failed to send: {e}\n"

        threading.Thread(target=do_send, daemon=True).start()

    def load_messages(self):
        def do_load():
            try:
                response = requests.get(f"{SERVER_URL}/messages").json()
                messages = response.get("messages", [])
                self.chat_text = "\n".join(messages)
            except Exception as e:
                self.chat_text += f"Failed to load messages: {e}\n"

        threading.Thread(target=do_load, daemon=True).start()

class ChatApp(App):
    def build(self):
        return ChatRoot()

if __name__ == "__main__":
    ChatApp().run()
