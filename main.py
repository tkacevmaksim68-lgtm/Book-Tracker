import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

class BookTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📚 Book Tracker")
        self.root.geometry("800x600")
        self.books = []
        self.data_file = "books.json"

        self.setup_ui()
        self.load_books()

    def setup_ui(self):
        # === Форма ввода ===
        input_frame = ttk.LabelFrame(self.root, text="Добавить книгу")
        input_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(input_frame, text="Название:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.entry_title = ttk.Entry(input_frame, width=30)
        self.entry_title.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="Автор:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.entry_author = ttk.Entry(input_frame, width=20)
        self.entry_author.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(input_frame, text="Жанр:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.entry_genre = ttk.Entry(input_frame, width=20)
        self.entry_genre.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="Страниц:").grid(row=1, column=2, padx=5, pady=5, sticky="w")
        self.entry_pages = ttk.Entry(input_frame, width=10)
        self.entry_pages.grid(row=1, column=3, padx=5, pady=5)

        self.btn_add = ttk.Button(input_frame, text="Добавить книгу", command=self.add_book)
        self.btn_add.grid(row=2, column=0, columnspan=4, pady=10)

        # === Фильтрация ===
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация")
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="По жанру:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.filter_genre = ttk.Combobox(filter_frame, state="readonly", width=20)
        self.filter_genre.grid(row=0, column=1, padx=5, pady=5)
        self.filter_genre.set("Все")

        ttk.Label(filter_frame, text="Страниц >").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.filter_pages = ttk.Entry(filter_frame, width=10)
        self.filter_pages.grid(row=0, column=3, padx=5, pady=5)

        ttk.Button(filter_frame, text="Применить", command=self.apply_filter).grid(row=0, column=4, padx=5, pady=5)
        ttk.Button(filter_frame, text="Сбросить", command=self.reset_filter).grid(row=0, column=5, padx=5, pady=5)

        # === Таблица ===
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.tree = ttk.Treeview(table_frame, columns=("title", "author", "genre", "pages"), show="headings")
        self.tree.heading("title", text="Название")
        self.tree.heading("author", text="Автор")
        self.tree.heading("genre", text="Жанр")
        self.tree.heading("pages", text="Страниц")
        
        self.tree.column("title", width=250)
        self.tree.column("author", width=150)
        self.tree.column("genre", width=120)
        self.tree.column("pages", width=80, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Статус бар
        self.status_var = tk.StringVar()
        self.status_var.set("Готово")
        ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor="w").pack(fill="x", side="bottom")

    # === Валидация ===
    def validate_input(self):
        title = self.entry_title.get().strip()
        author = self.entry_author.get().strip()
        genre = self.entry_genre.get().strip()
        pages_str = self.entry_pages.get().strip()

        if not all([title, author, genre, pages_str]):
            messagebox.showerror("Ошибка ввода", "Все поля обязательны для заполнения.")
            return None

        try:
            pages = int(pages_str)
            if pages <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Количество страниц должно быть положительным числом.")
            return None

        return {"title": title, "author": author, "genre": genre, "pages": pages}

    # === CRUD и JSON ===
    def add_book(self):
        book_data = self.validate_input()
        if not book_data:
            return

        self.books.append(book_data)
        self.save_books()
        self.update_filter_options()
        self.apply_filter()
        self.clear_inputs()
        self.status_var.set(f"Добавлено: {book_data['title']}")
        messagebox.showinfo("Успех", "Книга успешно добавлена!")

    def save_books(self):
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(self.books, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", str(e))

    def load_books(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    self.books = json.load(f)
            except json.JSONDecodeError:
                self.books = []
        self.update_filter_options()
        self.apply_filter()
        self.status_var.set(f"Загружено книг: {len(self.books)}")

    # === Фильтрация ===
    def update_filter_options(self):
        genres = sorted(set(b["genre"] for b in self.books))
        self.filter_genre["values"] = ["Все"] + genres

    def apply_filter(self):
        self.tree.delete(*self.tree.get_children())
        genre_val = self.filter_genre.get()
        pages_val = self.filter_pages.get().strip()

        for book in self.books:
            match_genre = (genre_val == "Все") or (book["genre"] == genre_val)
            match_pages = (not pages_val) or (book["pages"] > int(pages_val))

            if match_genre and match_pages:
                self.tree.insert("", "end", values=(book["title"], book["author"], book["genre"], book["pages"]))

        count = self.tree.get_children()
        self.status_var.set(f"Показано: {len(count)} из {len(self.books)}")

    def reset_filter(self):
        self.filter_genre.set("Все")
        self.filter_pages.delete(0, tk.END)
        self.apply_filter()

    def clear_inputs(self):
        self.entry_title.delete(0, tk.END)
        self.entry_author.delete(0, tk.END)
        self.entry_genre.delete(0, tk.END)
        self.entry_pages.delete(0, tk.END)
        self.entry_title.focus()

if __name__ == "__main__":
    root = tk.Tk()
    app = BookTrackerApp(root)
    root.mainloop()