# Task 5

# AI log: Claude использовал claude для написания тестов кода


class Book:
    books_count = 0
    def __init__(self,name,year,author):
        self.name = name
        self.year = year
        self.author = author
        Book.books_count += 1


class Author:

    def __init__(self,name,country, birthday):
        self.name = name
        self.country = country
        self.birthday = birthday
        self.books = set()

    def write_new_book(self,book_name,year):
        book = Book(book_name,year, self)
        self.books.add(book)
        return book


class Library:

    def __init__(self,name):
        self.name = name
        self.books = set()
        self.authors = set()

    def add_new_book(self, book):
        for bk in self.books:
            if bk.name == book.name and bk.author == book.author:
                raise ValueError("This book is already add")
        self.books.add(book)
        self.authors.add(book.author)

    def group_by_author(self,author):
        author_books = []
        for book in self.books:
            if author == book.author:
                author_books.append(book)
        return author_books

    def group_by_year(self,year):
        year_books = []
        for book in self.books:
            if year == book.year:
                year_books.append(book)

        return year_books


# --- Авторы и книги ---
tolkien = Author("Tolkien", "UK", "1892-01-03")
rowling = Author("Rowling", "UK", "1965-07-31")

hobbit = tolkien.write_new_book("The Hobbit", 1937)
lotr = tolkien.write_new_book("The Lord of the Rings", 1954)
hp1 = rowling.write_new_book("Harry Potter and the Philosopher's Stone", 1997)
hp2 = rowling.write_new_book("Harry Potter and the Chamber of Secrets", 1998)

print("Книг у Толкина:", len(tolkien.books))       # 2
print("Всего создано книг:", Book.books_count)     # 4

# --- Библиотека ---
lib = Library("City Library")
lib.add_new_book(hobbit)
lib.add_new_book(lotr)
lib.add_new_book(hp1)
lib.add_new_book(hp2)

print("Книг в библиотеке:", len(lib.books))        # 4
print("Авторов в библиотеке:", len(lib.authors))   # 2

# --- Группировка по автору ---
print("Книги Толкина:")
for book in lib.group_by_author(tolkien):
    print(" -", book.name)

# --- Группировка по году ---
print("Книги 1997 года:")
for book in lib.group_by_year(1997):
    print(" -", book.name)

# --- Дубликат: та же книга ещё раз ---
try:
    lib.add_new_book(hobbit)
except ValueError as e:
    print("Ошибка:", e)

# --- Другая книга с тем же названием, но другим автором: должна добавиться ---
fake_hobbit = rowling.write_new_book("The Hobbit", 2020)
lib.add_new_book(fake_hobbit)
print("Книг в библиотеке после добавления:", len(lib.books))   # 5


# Здесь все идет без наследования, этот принцип называется композиция, а именно то что один обьект хранит в себе другой обьект
# Book хранит в себе Author то есть одна книга знает одного своего автора
# Author автор же хранит в себе Book то есть один автор знает все свои книги
# Library хранит и то и другое, одновременно и Book и Author
# Если бы здесь мы бы использовали наследовтельность то допустип book получила все что есть у автора, место, дата рождения и тп
# Потому мы используем композицию и звучит все просто Книга не является автором, она имеет автора
