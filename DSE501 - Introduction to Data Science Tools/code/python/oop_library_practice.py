"""Beginner OOP practice: a tiny library manager.

Run interactive menu: python3 oop_library_practice.py
Run built-in tests:  python3 oop_library_practice.py --test

Study the classes, then complete the exercises in Python_OOP_Beginner_Notes.md.
Requires Python 3.10+; no third-party packages.
"""

import sys
import unittest


class Book:
    """A book has its own ID, title, author, and loan state."""
    book_count = 0
    def __init__(self, book_id: int, title: str, author: str,genre:str):
        if not self.validate_title(title):
            raise ValueError("Book title cannot be empty")
        self.book_id = book_id
        self.title = title.strip()
        self.author = author
        self.genre = genre
        self._borrowed_by = None  # conventionally non-public
        self.book_count+=1

    @staticmethod
    def validate_title(title: str) -> bool:
        """A utility operation that needs neither self nor cls."""
        return isinstance(title, str) and bool(title.strip())

    @classmethod
    def from_record(cls, record: dict):
        """An alternative constructor that accepts a dictionary."""
        return cls(record["book_id"], record["title"], record["author"])

    @property
    def available(self) -> bool:
        """Read-only property: callers cannot set available directly."""
        return self._borrowed_by is None

    def borrow(self, member_id: int):
        if not self.available:
            raise ValueError("Book is already borrowed")
        self._borrowed_by = member_id

    def return_book(self, member_id: int):
        if self._borrowed_by != member_id:
            raise ValueError("Only the borrower can return this book")
        self._borrowed_by = None

    def __str__(self) -> str:
        status = "available" if self.available else "on loan"
        return f"#{self.book_id} {self.title} by {self.author} genre {self.genre} ({status})"


class Member:
    """Normal members can borrow up to two books."""

    def __init__(self, member_id: int, name: str):
        self.member_id = member_id
        self.name = name
        self.borrowed_book_ids = []  # IMPORTANT: instance list

    @property
    def loan_limit(self) -> int:
        return 2

    def describe(self) -> str:
        return f"{self.name} (member #{self.member_id})"

    def can_borrow(self) -> bool:
        return len(self.borrowed_book_ids) < self.loan_limit


class PremiumMember(Member):
    """A Member subclass that overrides the loan limit."""

    def __init__(self, member_id: int, name: str):
        super().__init__(member_id, name)

    @property
    def loan_limit(self) -> int:  # override: polymorphic behavior
        return 5


class Library:
    """A library HAS books and members (composition)."""

    library_count = 0  # class variable: shared across Library instances

    def __init__(self, name: str):
        self.name = name
        self.books = {}       # keyed by book ID
        self.members = {}     # keyed by member ID
        Library.library_count += 1

    def add_book(self, book: Book):
        if book.book_id in self.books:
            raise ValueError(f"Book #{book.book_id} already exists")
        self.books[book.book_id] = book

    def register_member(self, member: Member):
        if member.member_id in self.members:
            raise ValueError(f"Member #{member.member_id} already exists")
        self.members[member.member_id] = member

    def borrow_book(self, book_id: int, member_id: int):
        # This works with both Member and PremiumMember: polymorphism!
        book = self.books[book_id]
        member = self.members[member_id]
        if not member.can_borrow():
            raise ValueError(f"{member.name} has reached their loan limit")
        book.borrow(member_id)   # may raise if it is already on loan
        member.borrowed_book_ids.append(book_id)

    def return_book(self, book_id: int, member_id: int):
        book = self.books[book_id]
        member = self.members[member_id]
        book.return_book(member_id)
        member.borrowed_book_ids.remove(book_id)

    def list_books(self):
        return [str(book) for book in self.books.values()]

    def list_members(self):
        return [
            f"{member.describe()} - {len(member.borrowed_book_ids)}/{member.loan_limit} loans"
            for member in self.members.values()
        ]


def make_demo_library() -> Library:
    library = Library("Beginner Library")
    library.add_book(Book(1, "Python Basics", "A. Author"))
    library.add_book(Book.from_record({
        "book_id": 2, "title": "Learning OOP", "author": "B. Writer"
    }))
    library.add_book(Book(3, "Clean Code", "C. Writer"))
    library.add_book(Book(4, "Testing Python", "D. Writer"))
    library.add_book(Book(5, "Python Patterns", "E. Writer"))
    library.register_member(Member(101, "Ada"))
    library.register_member(PremiumMember(102, "Ben"))
    return library


def interactive_menu():
    library = make_demo_library()
    options = (
        "\n1. List books\n2. List members\n3. Borrow a book\n"
        "4. Return a book\n5. Add a book\n6. Add a member\n0. Exit"
    )
    while True:
        print(f"\n=== {library.name} ==={options}")
        choice = input("Choose an option: ").strip()
        try:
            if choice == "0":
                print("Goodbye!")
                return
            elif choice == "1":
                print("\n".join(library.list_books()))
            elif choice == "2":
                print("\n".join(library.list_members()))
            elif choice == "3":
                book_id = int(input("Book ID: "))
                member_id = int(input("Member ID: "))
                library.borrow_book(book_id, member_id)
                print("Borrowed successfully")
            elif choice == "4":
                book_id = int(input("Book ID: "))
                member_id = int(input("Member ID: "))
                library.return_book(book_id, member_id)
                print("Returned successfully")
            elif choice == "5":
                book_id = int(input("New book ID: "))
                title = input("Title: ")
                author = input("Author: ")
                library.add_book(Book(book_id, title, author))
                print("Book added")
            elif choice == "6":
                member_id = int(input("New member ID: "))
                name = input("Name: ")
                premium = input("Premium member? (y/N): ").lower() == "y"
                member_cls = PremiumMember if premium else Member
                library.register_member(member_cls(member_id, name))
                print("Member added")
            else:
                print("Unknown option; choose 0–6")
        except (ValueError, KeyError) as error:
            print(f"Could not complete action: {error}")
        except EOFError:
            print("\nGoodbye!")
            return


class LibraryTests(unittest.TestCase):
    """These are examples AND regression tests. Add your own!"""

    def setUp(self):
        self.library = make_demo_library()

    def test_initial_books_are_available(self):
        self.assertTrue(self.library.books[1].available)

    def test_borrow_and_return(self):
        self.library.borrow_book(1, 101)
        self.assertFalse(self.library.books[1].available)
        self.assertEqual(self.library.members[101].borrowed_book_ids, [1])
        self.library.return_book(1, 101)
        self.assertTrue(self.library.books[1].available)

    def test_normal_member_limit(self):
        self.library.borrow_book(1, 101)
        self.library.borrow_book(2, 101)
        with self.assertRaisesRegex(ValueError, "loan limit"):
            self.library.borrow_book(3, 101)

    def test_premium_limit(self):
        premium = self.library.members[102]
        self.assertEqual(premium.loan_limit, 5)
        for book_id in range(1, 6):
            self.library.borrow_book(book_id, 102)
        self.assertFalse(premium.can_borrow())

    def test_cannot_borrow_same_book_twice(self):
        self.library.borrow_book(1, 101)
        with self.assertRaisesRegex(ValueError, "already borrowed"):
            self.library.borrow_book(1, 102)

    def test_only_original_borrower_can_return(self):
        self.library.borrow_book(1, 101)
        with self.assertRaisesRegex(ValueError, "Only the borrower"):
            self.library.return_book(1, 102)

    def test_duplicate_book_rejected(self):
        with self.assertRaisesRegex(ValueError, "already exists"):
            self.library.add_book(Book(1, "Duplicate", "Someone"))

    def test_duplicate_member_rejected(self):
        with self.assertRaisesRegex(ValueError, "already exists"):
            self.library.register_member(Member(101, "Duplicate"))

    def test_invalid_book_title_rejected(self):
        with self.assertRaises(ValueError):
            Book(20, "   ", "Someone")


if __name__ == "__main__":
    if "--test" in sys.argv:
        unittest.main(argv=[sys.argv[0]], verbosity=2)
    else:
        interactive_menu()
