import os
from abc import ABC, abstractmethod

BOOKS_FILE = "books.txt"
USERS_FILE = "users.txt"

class Book:
    def __init__(self, title, author, is_borrowed=False):
        self.title = title
        self.author = author
        self.is_borrowed = is_borrowed 

    def __str__(self):
        status = "[Выдана]" if self.is_borrowed else "[Доступна]"
        return f"{self.title} (Автор: {self.author}) - {status}"

    def to_file_format(self):
        return f"{self.title}|{self.author}|{self.is_borrowed}"

    @staticmethod
    def from_string(data_str):
        title, author, is_borrowed_str = data_str.strip().split('|')
        return Book(title, author, is_borrowed_str == 'True')

class Account(ABC):
    def __init__(self, name):
        self.name = name

    @abstractmethod
    def get_menu_options(self):
        pass

class User(Account):
    def __init__(self, name, borrowed_books=None):
        super().__init__(name)
        self.borrowed_books = borrowed_books if borrowed_books else []

    def get_menu_options(self):
        return [
            ("1", "Просмотреть доступные книги"),
            ("2", "Взять книгу"),
            ("3", "Вернуть книгу"),
            ("4", "Мои книги"),
            ("0", "Выход")
        ]

    def to_file_format(self):
        books_str = ",".join(self.borrowed_books)
        return f"{self.name}|{books_str}"

class Librarian(Account):
    def get_menu_options(self):
        return [
            ("1", "Добавить книгу"),
            ("2", "Удалить книгу"),
            ("3", "Зарегистрировать пользователя"),
            ("4", "Список всех пользователей"),
            ("5", "Список всех книг"),
            ("0", "Выход")
        ]

class Library:
    def __init__(self):

        self.__books = []
        self.__users = []
        self.load_data()

    def load_data(self):
        if os.path.exists(BOOKS_FILE):
            with open(BOOKS_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        self.__books.append(Book.from_string(line))
        
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        parts = line.strip().split('|')
                        name = parts[0]
                        books = parts[1].split(',') if len(parts) > 1 and parts[1] else []
                        self.__users.append(User(name, books))

    def save_data(self):
        with open(BOOKS_FILE, "w", encoding="utf-8") as f:
            for book in self.__books:
                f.write(book.to_file_format() + "\n")
        
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            for user in self.__users:
                f.write(user.to_file_format() + "\n")
        print("\n[Система] Данные успешно сохранены.")

    def add_book(self):
        title = input("Введите название книги: ")
        author = input("Введите автора: ")
        self.__books.append(Book(title, author))
        print("Книга добавлена.")

    def remove_book(self):
        title = input("Введите название книги для удаления: ")
        for book in self.__books:
            if book.title == title:
                self.__books.remove(book)
                print("Книга удалена.")
                return
        print("Книга не найдена.")

    def register_user(self):
        name = input("Введите имя нового пользователя: ")
        for u in self.__users:
            if u.name == name:
                print("Пользователь уже существует.")
                return
        self.__users.append(User(name))
        print(f"Пользователь {name} зарегистрирован.")

    def show_all_users(self):
        print("\n--- Список пользователей ---")
        for user in self.__users:
            print(f"Имя: {user.name}, Книг на руках: {len(user.borrowed_books)}")

    def show_all_books(self):
        print("\n--- Все книги библиотеки ---")
        if not self.__books:
            print("Библиотека пуста.")
        for book in self.__books:
            print(book)

    def find_user(self, name):
        for user in self.__users:
            if user.name == name:
                return user
        return None

    def show_available_books(self):
        print("\n--- Доступные книги ---")
        found = False
        for book in self.__books:
            if not book.is_borrowed:
                print(book)
                found = True
        if not found:
            print("Нет доступных книг.")

    def borrow_book(self, user):
        title = input("Какую книгу вы хотите взять? (Название): ")
        for book in self.__books:
            if book.title == title:
                if book.is_borrowed:
                    print("Ошибка: Эта книга уже выдана другому читателю.")
                else:
                    book.is_borrowed = True
                    user.borrowed_books.append(title)
                    print(f"Вы успешно взяли книгу '{title}'.")
                return
        print("Книга не найдена.")

    def return_book(self, user):
        title = input("Какую книгу вы хотите вернуть? (Название): ")
        if title in user.borrowed_books:
            for book in self.__books:
                if book.title == title:
                    book.is_borrowed = False
                    user.borrowed_books.remove(title)
                    print(f"Книга '{title}' возвращена.")
                    return
        else:
            print("У вас нет такой книги.")

    def show_user_books(self, user):
        print(f"\n--- Книги пользователя {user.name} ---")
        if not user.borrowed_books:
            print("Список пуст.")
        else:
            for b in user.borrowed_books:
                print(f"- {b}")

def main():
    library = Library()
    
    print("Добро пожаловать в Библиотеку v1.0")
    print("Выберите роль:")
    print("1. Библиотекарь")
    print("2. Пользователь")
    
    role_choice = input("Ваш выбор: ")
    current_actor = None
    
    if role_choice == "1":
        name = input("Введите ваше имя (Библиотекарь): ")
        current_actor = Librarian(name)
        
    elif role_choice == "2":
        name = input("Введите ваше имя для входа: ")
 
        found_user = library.find_user(name)
        if found_user:
            current_actor = found_user
            print(f"С возвращением, {name}!")
        else:
            print("Пользователь не найден. Попросите библиотекаря зарегистрировать вас.")
            return 

    else:
        print("Неверный выбор.")
        return

    while True:
        print(f"\n--- Меню: {current_actor.name} ---")

        options = current_actor.get_menu_options()
        
        for key, desc in options:
            print(f"{key}. {desc}")
            
        choice = input("Выберите действие: ")
        
        if choice == "0":
            library.save_data()
            print("До свидания!")
            break
            
        if isinstance(current_actor, Librarian):
            if choice == "1": library.add_book()
            elif choice == "2": library.remove_book()
            elif choice == "3": library.register_user()
            elif choice == "4": library.show_all_users()
            elif choice == "5": library.show_all_books()
            
        elif isinstance(current_actor, User):
            if choice == "1": library.show_available_books()
            elif choice == "2": library.borrow_book(current_actor)
            elif choice == "3": library.return_book(current_actor)
            elif choice == "4": library.show_user_books(current_actor)

if __name__ == "__main__":
    main()