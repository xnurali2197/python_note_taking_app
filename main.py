import sqlite3
import time
from functools import wraps
import datetime

def timer_decorator(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"[DECORATOR] {func.__name__} — {end - start:.4f} soniya")
        return result
    return wrapper

class NoteTaker:
    def __init__(self, user_name="Eslatmalar Egasi"):
        self._user_name = user_name
        self._create_db()

    @property
    def user_name(self):
        return self._user_name

    @user_name.setter
    def user_name(self, value):
        if len(value.strip()) < 3:
            raise ValueError("Ism kamida 3 harfdan iborat bo'lishi kerak!")
        self._user_name = value
        print(f"Foydalanuvchi nomi yangilandi: {value}")

    def _create_db(self):
        conn = sqlite3.connect("notes.db")
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            content TEXT,
            category TEXT,
            created_at TEXT,
            updated_at TEXT
        )''')
        conn.commit()
        conn.close()

    @timer_decorator
    def add_note(self, title, content, category="Umumiy"):
        conn = sqlite3.connect("notes.db")
        cursor = conn.cursor()
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        cursor.execute("INSERT INTO notes (title, content, category, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                       (title, content, category, now, now))
        conn.commit()
        conn.close()
        print(f"✅ Eslatma qo'shildi: {title}")

    @timer_decorator
    def show_all_notes(self):
        conn = sqlite3.connect("notes.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM notes ORDER BY updated_at DESC")
        notes = cursor.fetchall()
        conn.close()
        print(f"\n=== {self.user_name} ning Eslatmalari ===")
        if not notes:
            print("Hozircha eslatmalar yo'q.")
            return
        for n in notes:
            print(f"ID:{n[0]:<4} | {n[1]:<25} | Kategoriya: {n[3]:<12} | Yaratilgan: {n[4]}")

    @timer_decorator
    def search_note(self, keyword):
        conn = sqlite3.connect("notes.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM notes WHERE title LIKE ? OR content LIKE ? ORDER BY updated_at DESC", 
                       (f"%{keyword}%", f"%{keyword}%"))
        notes = cursor.fetchall()
        conn.close()
        print(f"\n=== '{keyword}' bo'yicha qidiruv natijalari ===")
        if not notes:
            print("Hech narsa topilmadi.")
            return
        for n in notes:
            print(f"ID:{n[0]} | {n[1]} | {n[3]}")

    @timer_decorator
    def delete_note(self, note_id):
        conn = sqlite3.connect("notes.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM notes WHERE id=?", (note_id,))
        conn.commit()
        conn.close()
        print(f"✅ {note_id}-raqamli eslatma o'chirildi.")

    def info(self):
        print(f"\n📝 Note Taker — {self.user_name}")

if __name__ == "__main__":
    notes = NoteTaker()
    print("=== Eslatmalar Ilovasi ===")
    while True:
        print("\n1. Yangi eslatma qo'shish\n2. Barcha eslatmalarni ko'rish\n3. Kalit so'z bo'yicha qidirish\n4. Eslatmani o'chirish\n5. Foydalanuvchi nomini o'zgartirish\n6. Chiqish")
        choice = input("Tanlang (1-6): ").strip()
        if choice == "1":
            title = input("Eslatma sarlavhasi: ").strip()
            content = input("Matn kiriting:\n")
            category = input("Kategoriya (bo'sh qoldirsa 'Umumiy'): ").strip() or "Umumiy"
            notes.add_note(title, content, category)
        elif choice == "2":
            notes.show_all_notes()
        elif choice == "3":
            keyword = input("Qidiriladigan so'z: ").strip()
            notes.search_note(keyword)
        elif choice == "4":
            try:
                nid = int(input("O'chiriladigan eslatma ID: "))
                notes.delete_note(nid)
            except ValueError:
                print("ID raqam bo'lishi kerak!")
        elif choice == "5":
            new_name = input("Yangi ism: ").strip()
            try:
                notes.user_name = new_name
            except ValueError as e:
                print(e)
        elif choice == "6":
            print("Dastur tugadi!")
            break
        else:
            print("Noto'g'ri tanlov!")
