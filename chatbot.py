#Phần 1: Import và setup
from groq import Groq
from dotenv import load_dotenv
from personas import PERSONAS, list_personas, get_persona
import json, os
from datetime import datetime

load_dotenv()
client = Groq()

# Tạo thư mục lưu lịch sử nếu chưa có
os.makedirs("history", exist_ok=True)
#Phần 2: Class Chatbot
class Chatbot:
    def __init__(self, persona_key="assistant"):
        self.set_persona(persona_key)
        self.history = []
        self.total_tokens = 0

    def set_persona(self, key):
        self.persona = get_persona(key)
        self.persona_key = key
        print(f"Persona: {self.persona['name']} — {self.persona['desc']}")

    def chat(self, user_msg):
        self.history.append({"role": "user", "content": user_msg})

        # Giữ tối đa 20 tin nhắn gần nhất
        recent = self.history[-20:]

        try:
            r = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": self.persona["system"]},
                    *recent
                ],
                temperature=0.7
            )
            reply = r.choices[0].message.content
            self.history.append({"role": "assistant", "content": reply})
            self.total_tokens += r.usage.total_tokens
            return reply

        except Exception as e:
            self.history.pop()  # xóa tin nhắn lỗi khỏi history
            return f"Lỗi API: {e}"

    def save(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"history/chat_{timestamp}.json"
        data = {
            "persona": self.persona_key,
            "total_tokens": self.total_tokens,
            "messages": self.history
        }
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"Đã lưu: {filename}")

    def load(self, filename):
        try:
            with open(filename, encoding="utf-8") as f:
                data = json.load(f)
            self.history = data["messages"]
            self.total_tokens = data.get("total_tokens", 0)
            self.set_persona(data.get("persona", "assistant"))
            print(f"Đã tải: {len(self.history)} tin nhắn")
        except FileNotFoundError:
            print(f"Không tìm thấy file: {filename}")

    def clear(self):
        self.history = []
        self.total_tokens = 0
        print("Đã xóa lịch sử hội thoại.")
#Phần 3: Main loop
def show_help():
    print("""
Lệnh đặc biệt:
  /help            Hiện danh sách lệnh
  /clear           Xóa lịch sử hội thoại
  /save            Lưu lịch sử ra file JSON
  /load      Tải lịch sử từ file
  /persona         Xem và đổi persona
  /persona    Đổi thẳng persona (vd: /persona coder)
  /stats           Xem số token đã dùng
  quit / exit      Thoát chatbot
""")

def main():
    print("=" * 50)
    print("   CLI CHATBOT — AI Engineer Week 1 Project")
    print("=" * 50)

    list_personas()
    persona_key = input("\nChọn persona (Enter = assistant): ").strip()
    if not persona_key:
        persona_key = "assistant"

    bot = Chatbot(persona_key)
    print("\nChatbot sẵn sàng! Gõ /help để xem lệnh.\n")

    while True:
        try:
            user_input = input("Bạn: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nTạm biệt!")
            break

        if not user_input:
            continue

        # Xử lý lệnh đặc biệt
        if user_input.lower() in ("quit", "exit"):
            print("Tạm biệt!")
            break

        elif user_input == "/help":
            show_help()

        elif user_input == "/clear":
            bot.clear()

        elif user_input == "/save":
            bot.save()

        elif user_input.startswith("/load"):
            parts = user_input.split(maxsplit=1)
            if len(parts) == 2:
                bot.load(parts[1])
            else:
                # Liệt kê các file có sẵn
                files = os.listdir("history")
                if files:
                    print("File có sẵn:", ", ".join(files))
                else:
                    print("Chưa có file lịch sử nào.")

        elif user_input.startswith("/persona"):
            parts = user_input.split(maxsplit=1)
            if len(parts) == 2 and parts[1] in PERSONAS:
                bot.set_persona(parts[1])
            else:
                list_personas()

        elif user_input == "/stats":
            print(f"Token đã dùng: {bot.total_tokens}")
            print(f"Số tin nhắn: {len(bot.history)}")

        else:
            # Gọi API
            reply = bot.chat(user_input)
            print(f"\nAI ({bot.persona['name']}): {reply}\n")

if __name__ == "__main__":
    main()
