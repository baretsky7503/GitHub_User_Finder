import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os

class GitHubUserFinder:
    def __init__(self, root):
        self.root = root
        self.root.title("GitHub User Finder")
        self.root.geometry("700x500")
        self.root.resizable(False, False)

        # Файл для избранного
        self.favorites_file = "favorites.json"
        self.favorites = self.load_favorites()

        # Интерфейс
        self.create_widgets()

    def create_widgets(self):
        # Поле ввода
        tk.Label(self.root, text="Введите имя пользователя GitHub:", font=("Arial", 12)).pack(pady=10)
        self.search_entry = tk.Entry(self.root, width=50, font=("Arial", 12))
        self.search_entry.pack(pady=5)
        self.search_entry.bind("<Return>", lambda event: self.search_user())

        # Кнопка поиска
        self.search_btn = tk.Button(self.root, text="Поиск", command=self.search_user, bg="#2c3e50", fg="white", font=("Arial", 10))
        self.search_btn.pack(pady=5)

        # Список результатов
        self.results_listbox = tk.Listbox(self.root, width=80, height=15, font=("Arial", 10))
        self.results_listbox.pack(pady=10)

        # Кнопки действий
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=5)

        self.add_fav_btn = tk.Button(btn_frame, text="★ Добавить в избранное", command=self.add_to_favorites, bg="#f39c12")
        self.add_fav_btn.pack(side=tk.LEFT, padx=5)

        self.show_fav_btn = tk.Button(btn_frame, text="Показать избранное", command=self.show_favorites, bg="#3498db", fg="white")
        self.show_fav_btn.pack(side=tk.LEFT, padx=5)

        self.clear_btn = tk.Button(btn_frame, text="Очистить", command=self.clear_results, bg="#e74c3c", fg="white")
        self.clear_btn.pack(side=tk.LEFT, padx=5)

    def load_favorites(self):
        """Загрузка избранных из JSON"""
        if os.path.exists(self.favorites_file):
            with open(self.favorites_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def save_favorites(self):
        """Сохранение избранных в JSON"""
        with open(self.favorites_file, "w", encoding="utf-8") as f:
            json.dump(self.favorites, f, indent=4, ensure_ascii=False)

    def search_user(self):
        """Поиск пользователя через GitHub API"""
        username = self.search_entry.get().strip()
        if not username:
            messagebox.showerror("Ошибка", "Поле поиска не может быть пустым!")
            return

        url = f"https://api.github.com/users/{username}"
        try:
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                self.clear_results()
                user_info = f"{data['login']} — {data.get('name', 'Нет имени')} — Репозиториев: {data['public_repos']} — Подписчиков: {data['followers']}"
                self.results_listbox.insert(tk.END, user_info)
                # Сохраняем данные пользователя для добавления в избранное
                self.last_user = data
            elif response.status_code == 404:
                messagebox.showerror("Ошибка", "Пользователь не найден!")
            else:
                messagebox.showerror("Ошибка", f"Ошибка API: {response.status_code}")
        except requests.exceptions.RequestException as e:
            messagebox.showerror("Ошибка", f"Проблема с соединением: {e}")

    def add_to_favorites(self):
        """Добавление текущего найденного пользователя в избранное"""
        if hasattr(self, 'last_user') and self.last_user:
            user_data = {
                "login": self.last_user['login'],
                "name": self.last_user.get('name', ''),
                "html_url": self.last_user['html_url'],
                "public_repos": self.last_user['public_repos'],
                "followers": self.last_user['followers']
            }
            # Проверка, нет ли уже в избранном
            if not any(fav['login'] == user_data['login'] for fav in self.favorites):
                self.favorites.append(user_data)
                self.save_favorites()
                messagebox.showinfo("Успех", f"Пользователь {user_data['login']} добавлен в избранное!")
            else:
                messagebox.showwarning("Предупреждение", "Этот пользователь уже в избранном!")
        else:
            messagebox.showerror("Ошибка", "Сначала найдите пользователя!")

    def show_favorites(self):
        """Отображение списка избранных пользователей"""
        if not self.favorites:
            messagebox.showinfo("Избранное", "Список избранных пуст.")
            return

        fav_window = tk.Toplevel(self.root)
        fav_window.title("Избранные пользователи")
        fav_window.geometry("600x400")

        listbox = tk.Listbox(fav_window, width=80, height=20)
        listbox.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        for fav in self.favorites:
            display = f"{fav['login']} — {fav['name'] if fav['name'] else 'Без имени'} — Репозиториев: {fav['public_repos']}"
            listbox.insert(tk.END, display)

        def remove_selected():
            selected = listbox.curselection()
            if selected:
                index = selected[0]
                removed = self.favorites.pop(index)
                self.save_favorites()
                listbox.delete(index)
                messagebox.showinfo("Удалено", f"Пользователь {removed['login']} удалён из избранного.")

        remove_btn = tk.Button(fav_window, text="Удалить из избранного", command=remove_selected, bg="#e74c3c", fg="white")
        remove_btn.pack(pady=5)

    def clear_results(self):
        """Очистка списка результатов"""
        self.results_listbox.delete(0, tk.END)
        if hasattr(self, 'last_user'):
            del self.last_user

if __name__ == "__main__":
    root = tk.Tk()
    app = GitHubUserFinder(root)
    root.mainloop()