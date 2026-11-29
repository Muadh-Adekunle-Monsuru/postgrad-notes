# Python Object-Oriented Programming (OOP): Beginner Notes and Practice

> **Terminology:** The topic is **OOP** (Object-Oriented Programming)
>
> **How to use this guide:** Read one section, run its code in a new `.py` file, and predict the output *before* running it. Then complete the practice project at the end.

## 1. What is OOP?

**Object-Oriented Programming (OOP)** is a way of organizing software around **objects**: values that combine **data** (attributes) and **behavior** (methods). A **class** is a reusable blueprint for creating objects.

Python supports OOP, but you do not have to use it for every program. OOP is particularly helpful when you have many related entities with shared behaviors—for example, accounts, customers, orders, or students.

**Four commonly taught OOP principles:**

1. **Encapsulation:** Group data and behavior in one object, and define how that data should be accessed or changed.
2. **Inheritance:** Create a new class that reuses and extends another class.
3. **Polymorphism:** Write code that works with different object types through a common behavior or interface.
4. **Abstraction:** Expose essential operations while hiding unnecessary implementation details. Some courses substitute abstraction for another item when describing the “four pillars.”

---

## 2. Classes, objects, attributes, and methods

- **Class:** Definition (blueprint) of a kind of object.
- **Object / instance:** A particular value created from a class.
- **Attribute:** Data attached to an object or class.
- **Method:** A function defined in a class, typically operating on an object.
- **Instantiation:** The act of creating an instance, usually by calling a class.

```python
class Student:
    def __init__(self, name, age):
        self.name = name             # instance attribute
        self.age = age               # instance attribute

    def introduce(self):             # instance method
        return f"Hi, I'm {self.name} and I'm {self.age}."

student1 = Student("Ada", 20)      # create first object
student2 = Student("Ben", 22)      # create second object

print(student1.name)                # Ada
print(student2.introduce())         # Hi, I'm Ben and I'm 22.
print(student1 is student2)         # False: different objects
```

**Important:** `Student` is the class; `student1` and `student2` are distinct objects. Each object has its own `name` and `age`.

### `self` versus `this`

In Python, the conventional first parameter of an **instance method** is `self`. It refers to the particular object that the method was called on. Other languages often call this `this`.

```python
class Counter:
    def __init__(self):
        self.count = 0

    def increment(self):
        self.count += 1

counter = Counter()
counter.increment()           # Python passes counter as self
print(counter.count)         # 1
Counter.increment(counter)   # equivalent explicit call
print(counter.count)         # 2
```

`self` is a **convention**, not a special keyword, but you should always use that name. `self.name` means “the `name` belonging to *this object*.” A local variable such as `name = "Ada"` disappears when the function ends unless it is saved elsewhere.

### The difference between an attribute and a local variable

```python
class Example:
    def __init__(self, value):
        temporary = value * 2  # local variable; not available later
        self.saved = temporary # instance attribute; survives the call

x = Example(5)
print(x.saved)                # 10
# print(x.temporary)          # AttributeError
```

---

## 3. Constructors and `__init__`

In beginner lessons, `__init__()` is often called the **constructor**. More precisely, the class call creates an instance (normally via `__new__()`), then `__init__()` **initializes** it. You rarely need to write `__new__()` as a beginner.

`__init__()` is automatically called when an instance is created and should return `None` (do not explicitly return another value).

### A. No additional arguments

```python
class Lamp:
    def __init__(self):
        self.is_on = False

lamp = Lamp()
print(lamp.is_on)             # False
```

### B. One additional argument

```python
class Dog:
    def __init__(self, name):
        self.name = name

print(Dog("Milo").name)      # Milo
```

### C. Two additional arguments

```python
class Rectangle:
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

print(Rectangle(3, 4).area()) # 12
```

### D. One initializer with optional arguments

Python does not provide Java/C++-style constructor overloading just by defining several `__init__` methods. Use **default arguments**, `*args`, or **alternative class methods** where appropriate.

```python
class User:
    def __init__(self, name="Guest", age=None):
        self.name = name
        self.age = age

print(User().name)               # Guest
print(User("Ada").name)         # Ada
print(User("Ada", 21).age)      # 21
```

```python
class Temperature:
    def __init__(self, celsius):
        self.celsius = celsius

    @classmethod
    def from_fahrenheit(cls, fahrenheit):
        return cls((fahrenheit - 32) * 5 / 9)

print(Temperature(20).celsius)               # 20
print(Temperature.from_fahrenheit(68).celsius) # 20.0
```

`@classmethod` receives the class as its first parameter (conventionally `cls`), rather than a specific instance. Here it serves as a **named alternative constructor**.

---

## 4. Instance variables versus class variables

A **class variable** belongs to the class and is shared by instances *unless an instance shadows it*. An **instance variable** belongs to one particular object.

```python
class Employee:
    company = "Example Ltd"          # class variable: shared default
    employee_count = 0               # tracks all constructed employees

    def __init__(self, name):
        self.name = name             # instance variable: per object
        type(self).employee_count += 1

alice = Employee("Alice")
bob = Employee("Bob")
print(alice.name, bob.name)         # Alice Bob
print(Employee.company)            # Example Ltd
print(Employee.employee_count)     # 2

Employee.company = "New Name Ltd"
print(alice.company, bob.company)   # New Name Ltd New Name Ltd

alice.company = "Personal Override"  # shadows class variable on alice
print(alice.company)               # Personal Override
print(bob.company)                 # New Name Ltd
```

**Practical rule:** Read/write shared state through the class (`Employee.company`) when you intend it to be shared. Be cautious with `type(self).count` if you later introduce subclasses: it may create separate subclass counters.

### Common trap: mutable class variables

```python
class BadCart:
    items = []                    # SHARED list across every BadCart!

cart1 = BadCart()
cart2 = BadCart()
cart1.items.append("apple")
print(cart2.items)               # ['apple'] — surprising!

class GoodCart:
    def __init__(self):
        self.items = []          # NEW list for each cart

first = GoodCart()
second = GoodCart()
first.items.append("apple")
print(second.items)             # []
```

Use instance attributes for per-object mutable data (lists, dictionaries, sets).

---

## 5. Encapsulation

**Encapsulation** means bundling a class’s state and the operations that maintain its rules. In Python, access protection is mostly based on **conventions**, not strict private fields.

- `name`: public attribute, normal to access.
- `_name`: conventionally **non-public**; other programmers should treat it as an implementation detail.
- `__name`: triggers **name mangling** (`_ClassName__name`), mainly to avoid accidental name clashes; it is *not* impenetrably private.

```python
class BankAccount:
    def __init__(self, owner, opening_balance=0):
        if opening_balance < 0:
            raise ValueError("Opening balance cannot be negative")
        self.owner = owner
        self._balance = opening_balance

    @property
    def balance(self):
        return self._balance       # readable from outside

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit must be positive")
        self._balance += amount

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal must be positive")
        if amount > self._balance:
            raise ValueError("Insufficient funds")
        self._balance -= amount

account = BankAccount("Ada", 100)
account.deposit(50)
account.withdraw(20)
print(account.balance)          # 130
# account.balance = 999         # AttributeError: no setter
```

A `@property` makes an **accessor method** look like a normal attribute. The methods validate changes so the class can maintain its rules. This is **interface design**, not a guarantee of security against malicious code.

### Optional: a validated setter

```python
class Product:
    def __init__(self, price):
        self.price = price       # invokes setter

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if value < 0:
            raise ValueError("Price cannot be negative")
        self._price = value

item = Product(12)
item.price = 15
print(item.price)               # 15
```

---

## 6. Inheritance and `super()`

**Inheritance** allows a child/subclass to reuse or customize behavior from a parent/base/superclass. The subclass expresses an **“is a”** relationship: e.g., `Dog` **is an** `Animal`.

```python
class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return "Some sound"

class Dog(Animal):
    def speak(self):
        return "Woof!"

class Cat(Animal):
    def speak(self):
        return "Meow!"

print(Dog("Milo").name)         # Milo (inherited initialization)
print(Dog("Milo").speak())      # Woof!
print(isinstance(Dog("Milo"), Animal))  # True
```

`super()` is used to **delegate to the next implementation in Python’s method resolution order (MRO)**. With simple single inheritance it normally means “call the parent method,” but in multiple inheritance it is more precise to say “next in the MRO.”

```python
class Vehicle:
    def __init__(self, brand):
        self.brand = brand

    def description(self):
        return f"Vehicle: {self.brand}"

class Car(Vehicle):
    def __init__(self, brand, doors):
        super().__init__(brand)     # initialize inherited attributes
        self.doors = doors

    def description(self):
        base = super().description()
        return f"{base}, doors: {self.doors}"

car = Car("Toyota", 4)
print(car.description())           # Vehicle: Toyota, doors: 4
```

**Important:** Inheritance is not always the best choice. If one object merely *has a* different object (a `Car` has an `Engine`), **composition** is often clearer than inheritance.

---

## 7. Method overriding: YES, Python supports it

**Overriding** happens when a subclass supplies a new implementation of a method inherited from its base class. When the method is called on the subclass instance, its new implementation is chosen.

```python
class Notification:
    def send(self, message):
        return f"Generic: {message}"

class EmailNotification(Notification):
    def send(self, message):      # overrides send()
        return f"Email: {message}"

print(Notification().send("Hello"))       # Generic: Hello
print(EmailNotification().send("Hello"))  # Email: Hello
```

You can also call the inherited implementation using `super().send(message)`.

**Key distinction:** You override a method in a **subclass**, not by defining it twice in the same class.

---

## 8. Method overloading: not in the traditional Java/C++ sense

In languages such as Java, **overloading** means defining multiple methods with the **same name but different parameter lists** in the same class. (A function signature generally describes the callable’s parameters; details vary by language. A return type by itself is not a way to overload a method in Python.)

**Python does not automatically dispatch between several same-named method definitions based on their number or types of arguments.** A later definition replaces an earlier one in the class body:

```python
class Calculator:
    def add(self, a, b):
        return a + b

    def add(self, a, b, c):   # REPLACES previous add definition
        return a + b + c

calc = Calculator()
print(calc.add(1, 2, 3))       # 6
# print(calc.add(1, 2))        # TypeError: missing c
```

### Python alternatives to traditional overloading

**A. Default parameters**

```python
class Calculator:
    def add(self, a, b, c=0):
        return a + b + c

calc = Calculator()
print(calc.add(1, 2))         # 3
print(calc.add(1, 2, 3))      # 6
```

**B. Variable positional parameters (`*args`)**

```python
class Calculator:
    def add(self, *numbers):
        return sum(numbers)

calc = Calculator()
print(calc.add())             # 0
print(calc.add(1, 2))         # 3
print(calc.add(1, 2, 3, 4))   # 10
```

**C. Optional types / manual checks**

```python
def format_value(value):
    if isinstance(value, int):
        return f"Integer: {value}"
    if isinstance(value, str):
        return f"Text: {value}"
    return f"Other: {value}"
```

**D. `functools.singledispatchmethod`** for specialized dispatch by the type of the **first non-`self` / non-`cls` argument**:

```python
from functools import singledispatchmethod

class Formatter:
    @singledispatchmethod
    def display(self, value):
        return f"Other: {value}"

    @display.register
    def _(self, value: int):
        return f"Integer: {value}"

    @display.register
    def _(self, value: str):
        return f"Text: {value}"

print(Formatter().display(10))       # Integer: 10
print(Formatter().display("hello"))  # Text: hello
```

**E. `typing.overload`** provides multiple **type-checker signatures**, but does **not** create separate runtime implementations:

```python
from typing import overload

@overload
def double(value: int) -> int: ...

@overload
def double(value: str) -> str: ...

def double(value: int | str) -> int | str:
    return value * 2

print(double(4))       # 8
print(double("go"))    # gogo
```

**Answer to your class question:** Python **does support method overriding**. It **does not support traditional signature-based method overloading by repeating definitions**, but it provides practical alternatives. Python also supports **operator overloading** through special methods (next section).

---

## 9. Polymorphism

**Polymorphism** means “many forms”: different objects respond to the same operation, each in its own way. In Python this often works through **duck typing**: if an object supports the needed behavior, its exact class may not matter.

### Polymorphism through inheritance

```python
class Shape:
    def area(self):
        raise NotImplementedError("Subclasses must implement area")

class Square(Shape):
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side ** 2

class Circle(Shape):
    def __init__(self, radius):
        self.radius = radius

    def area(self):
        return 3.14159 * self.radius ** 2

for shape in [Square(3), Circle(2)]:
    print(round(shape.area(), 2))   # 9 and 12.57
```

### Duck typing (no shared base class required)

```python
class PDFReport:
    def export(self):
        return "Exporting PDF"

class CSVReport:
    def export(self):
        return "Exporting CSV"

def export_report(report):
    print(report.export())       # only needs export() to exist

export_report(PDFReport())
export_report(CSVReport())
```

### Operator overloading (`__add__`, `__str__`, etc.)

Python lets your objects define what operators mean for their own type. This **is** a kind of overloading, but it is different from defining two methods with the same name and different parameter counts.

```python
class Money:
    def __init__(self, amount):
        self.amount = amount

    def __add__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return Money(self.amount + other.amount)

    def __str__(self):
        return f"${self.amount:.2f}"

print(Money(10) + Money(2.50))   # $12.50
```

Other common special methods include `__len__`, `__eq__`, `__repr__`, and `__iter__`.

---

## 10. Abstraction and abstract base classes (ABCs)

**Abstraction** means focusing on **what** an object can do, rather than how every detail works. An **abstract base class** can define a required interface that subclasses must implement.

```python
from abc import ABC, abstractmethod

class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount):
        pass

class CardPayment(PaymentMethod):
    def pay(self, amount):
        return f"Paid ${amount:.2f} by card"

print(CardPayment().pay(15))
# PaymentMethod()  # TypeError: abstract class cannot be instantiated
```

This is especially useful in larger programs where several implementations must offer the same required behavior. For smaller exercises, a simple base class may suffice.

---

## 11. Three kinds of methods

| Kind | First parameter | Usually used for | Declaration |
|---|---|---|---|
| Instance method | `self` (the object) | Read/update object state | `def method(self)` |
| Class method | `cls` (the class) | Alternative constructors, class-level behavior | `@classmethod` |
| Static method | No automatic object/class parameter | Related utility that doesn't need object state | `@staticmethod` |

```python
class Account:
    bank_name = "Example Bank"

    def __init__(self, owner):
        self.owner = owner

    def label(self):                 # instance method
        return f"{self.owner} at {self.bank_name}"

    @classmethod
    def from_uppercase(cls, owner):  # class method
        return cls(owner.title())

    @staticmethod
    def valid_owner(owner):         # static method
        return bool(owner.strip())

print(Account("Ada").label())
print(Account.from_uppercase("aDA").owner)  # Ada
print(Account.valid_owner("   "))          # False
```

---

## 12. Composition: a useful alternative to inheritance

**Composition** connects objects by giving one object another object as an attribute. It describes a **“has a”** relationship.

```python
class Engine:
    def start(self):
        return "Engine started"

class Car:
    def __init__(self):
        self.engine = Engine()       # Car HAS an Engine

    def drive(self):
        return self.engine.start() + "; driving"

print(Car().drive())
```

Use inheritance when the child truly **is a** specialized parent. Prefer composition when a class **uses or contains** another object.

---

## 13. Common beginner errors

| Mistake | Why it goes wrong | Fix |
|---|---|---|
| `def greet():` in an instance class, then `obj.greet()` | Python passes the object automatically | Use `def greet(self):` |
| `name = name` in `__init__` | Only assigns a local name | Use `self.name = name` |
| `self.balance = 0` in *every* method | Resets state on each call | Initialize once in `__init__` |
| Two `def add(...)` definitions in one class | The second replaces the first | Use defaults, `*args`, or dispatch |
| `super.__init__(...)` | `super` is a callable | Use `super().__init__(...)` |
| `items = []` at class level for personal items | All objects share one list | Set `self.items = []` in `__init__` |
| Forgetting `self` when accessing attributes | Variable is local or undefined | Use `self.attribute` |
| Expecting `__private` to be absolutely inaccessible | Python uses name mangling, not true security | Design clear public methods/properties |
| Calling a subclass method on a base-class instance | Parent doesn't inherit from child | Call on the correct subclass instance |

---

## 14. Practice project: Library Lending System

You will build a small **command-line library manager**. This combines most concepts in a single program without requiring external packages.

**Files supplied:**

- `oop_library_practice.py` — a **working demonstration** with a text menu and a built-in `--test` mode.
- This note — explanations, questions, and optional exercises.

### How to run it

You need Python 3.10+ (3.11 or newer is recommended). From the directory containing the file:

```bash
python3 oop_library_practice.py
```

To run the built-in checks:

```bash
python3 oop_library_practice.py --test
```

If `python3` is not available on Windows, try `python` or `py`.

### Concepts to find in the supplied program

| Concept | Where to look |
|---|---|
| Class and object | `Book`, `Member`, `Library`, and objects in `make_demo_library()` |
| `__init__` / `self` | Each class's instance initialization |
| Encapsulation | `Book._borrowed_by`, `Book.available` property, `Book.borrow()` / `return_book()` |
| Class variable | `Library.library_count` |
| Inheritance | `PremiumMember(Member)` |
| Overriding | `PremiumMember.loan_limit` property |
| Polymorphism | `Library.borrow_book()` handles any `Member` subclass |
| `super()` | `PremiumMember.__init__()` |
| Class method | `Book.from_record()` |
| Static method | `Book.validate_title()` |
| Composition | A `Library` stores `Book` and `Member` objects |
| Special method | `Book.__str__()` |

### Exercises (do these in order)

1. **Predict the output:** Run `python3 oop_library_practice.py --test`. Before looking, predict what happens when a regular member tries to borrow a third book.
2. **Instance attributes:** Add a `genre` attribute to each `Book`, with a default value of `"General"`. Display it in `__str__()`.
3. **Class variables:** Add a `Book.total_created` counter. Increment it once per newly created `Book`. Print the total from the interactive menu.
4. **Encapsulation:** Add a `Book.rename(new_title)` method that rejects empty or whitespace-only titles. Keep the validation in one place (reuse `validate_title`).
5. **Inheritance:** Add a `StudentMember(Member)` class with a loan limit of **3**. Do not copy the whole `Member` class.
6. **Polymorphism:** Add a `show_loan_limit(member)` function that prints the correct limit for a normal, premium, or student member without checking their type using `type(...)`.
7. **Overriding:** Make `PremiumMember.describe()` include the word `Premium`; call `super().describe()` so you reuse the parent's message.
8. **Optional arguments:** Change `Library.register_member()` so a new member can have an optional email address. Store it per member.
9. **Input validation:** Prevent adding two books with the same `book_id` and two members with the same `member_id` (already done in the starter). Write a test for both cases.
10. **Advanced challenge:** Add `DueDateBook(Book)` with `loan_days` and a method `due_date(borrowed_on)` that uses `datetime.date` and `datetime.timedelta`. Why should a due date depend on a borrow date rather than the system clock at object creation?

**Suggested workflow:** Make one change, re-run `--test`, add a new test for your change, and then try it via the text menu.

### Knowledge-check questions (answer before scrolling to the key)

**Q1.** What is the difference between a class and an object?

**Q2.** Why do we use `self.name` rather than just `name` inside `__init__`?

**Q3.** What is the exact relationship between `__new__()` and `__init__()`?

**Q4.** Which variable is shared: `Employee.company` or `employee.name`?

**Q5.** What is wrong with defining `items = []` on a class whose items should be different for each object?

**Q6.** Does Python support overriding? Where must the replacement method be defined?

**Q7.** Does defining `def add(self, a)` and `def add(self, a, b)` in the same Python class enable traditional overloading?

**Q8.** Name two ways to accept a variable number of arguments in Python.

**Q9.** What does `super()` mean, especially when multiple inheritance is involved?

**Q10.** What is the difference between encapsulation and abstraction?

**Q11.** Can two unrelated classes both be used by a function calling `.export()` on either of them? What principle does this demonstrate?

**Q12.** When is composition more appropriate than inheritance?

### Answer key (read after attempting)

1. A class defines a kind of object; an object is an individual instance created from it.
2. `self.name` saves a persistent attribute on that object; plain `name` is only a local parameter/variable.
3. `__new__()` normally creates/returns the object; `__init__()` initializes an already-created object.
4. `Employee.company` is a class attribute (shared by default); `employee.name` is per instance.
5. The same mutable list is shared by every instance unless shadowed; initialize it with `self.items = []`.
6. Yes. Define the overriding method in a subclass, using the same method name.
7. No. The second definition replaces the first in the class body.
8. Defaults (e.g. `c=0`) and `*args` (and sometimes `**kwargs`, named alternative constructors, or dispatch).
9. It delegates to the next implementation in the method resolution order (MRO); in simple inheritance this is typically the parent's implementation.
10. Encapsulation groups state with operations that maintain it; abstraction exposes essential behavior without requiring callers to know internal details.
11. Yes: duck typing, a form of polymorphism.
12. When one object **has/uses** another rather than being a subtype of it.

---

## 15. Short revision cheat sheet

```python
class Parent:
    shared = 1                         # class variable

    def __init__(self, name):          # initializer
        self.name = name              # instance variable

    def show(self):                    # instance method
        return self.name

class Child(Parent):                   # inheritance
    def show(self):                    # overriding
        return "Child: " + super().show()  # parent behavior via MRO

x = Child("Ada")                       # instantiate an object
print(x.show())                        # Child: Ada
print(isinstance(x, Parent))           # True
```

**Remember:** Python supports **overriding**, **operator overloading**, and several **overloading-like patterns**, but not Java-style method overloading through repeated same-name definitions in one class.

### Next learning steps

Once this feels comfortable, explore `dataclasses`, type hints, exceptions, `unittest`, iterators, and the distinction between `__str__` and `__repr__`.
