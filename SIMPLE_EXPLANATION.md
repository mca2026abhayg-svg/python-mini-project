# Case Study 05: Library System - Simple Explanation

## What this project does

This project is a small library software system. It stores members, books and digital resources. It also records which member borrowed each resource, when it must be returned, and the fine for a late return.

The project runs in a terminal using a simple menu.

## Main parts

### 1. Member
A member has:

- Member ID
- Name
- Email
- Active or inactive status

Example: `M001`, `Asha Rao`, `asha@example.edu`

Only active members can borrow resources.

### 2. Resource
A resource is something the library lends. The project has two types:

- **Book**: borrowed for 14 days
- **Digital resource**: borrowed for 7 days

Each resource has an ID, title and status:

- `available` means it can be borrowed
- `issued` means somebody currently has it

### 3. Loan
A loan connects one member to one resource. It stores:

- Loan ID
- Member ID
- Resource ID
- Issue date
- Due date
- Return date
- Fine

## How borrowing works

1. The librarian enters the member ID and resource ID.
2. The program checks that the member exists and is active.
3. The program checks that the resource exists and is available.
4. The program calculates the due date.
5. The resource status changes from `available` to `issued`.
6. A loan record is created.

## How return works

1. The librarian enters the resource ID and return date.
2. The program finds the active loan for that resource.
3. It compares the return date with the due date.
4. It calculates the fine if the resource is late.
5. The return date is saved.
6. The resource status changes back to `available`.

## Fine rules used in this project

### Book

- Loan period: 14 days
- No fine on the due date
- Seven-day grace period after the due date
- Fine after the grace period: 5 units per extra late day

Example:

- Due date: 15 January
- Returned: 22 January
- Fine: 0
- Returned: 23 January
- Fine: 5

### Digital resource

- Loan period: 7 days
- Fine: 2 units per late day
- No grace period

Example:

- Due date: 15 January
- Returned: 18 January
- Fine: 6

These fine rules are custom rules for this case study. They are not an official library law.

## Reconciliation

Reconciliation means checking the library's current position.

The report shows:

- Number of active issued resources
- Number of returned resources
- Overdue loans
- Fine for overdue resources
- Total outstanding fines

Only active, overdue loans contribute to `Total outstanding fines`. Fines on
loans that have already been returned are shown separately as
`Fines recorded on returned loans` and are not added to the outstanding total.

## Important Python ideas

### Classes
Classes are like templates. `Member`, `Resource` and `Loan` are classes used to create objects.

### Inheritance
`Book` and `DigitalResource` inherit from `Resource`.

This means they use the common resource features but follow different loan and fine rules.

### Abstract class
`Resource` is an abstract class. It provides a common structure, but the program does not create a basic `Resource` object directly.

### Polymorphism
The program calls `calculate_fine()` for a resource. Python automatically uses the book or digital-resource version of the method.

### JSON storage
The application saves data in `data/library.json`.

JSON is used because it is:

- Easy to read
- Easy to edit
- Easy to reload later

### Validation
Validation prevents wrong data. For example:

- An ID cannot be empty
- Email must contain `@`
- Return date cannot be earlier than issue date
- A fine cannot be negative
- A resource cannot be issued twice

### Atomic file writing
When saving, the program writes to a temporary file first. It then replaces the old file. This helps prevent an incomplete JSON file if writing fails.

## Project files

- `main.py`: starts the application
- `cli.py`: displays the menu and reads user input
- `models.py`: contains Member, Resource, Book, DigitalResource and Loan
- `service.py`: contains issue, return, search and reconciliation operations
- `storage.py`: saves and loads JSON data
- `data/library.json`: stores the library records
- `tests/test_application.py`: tests important features
- `README.md`: technical running and usage instructions
- `CLASS_DIAGRAM.md`: class relationship diagram
- `AI_VERIFICATION_LOG.md`: checked claims and unsupported terms

## Advantages

- Clear separation of data, operations and menu
- Easy to extend with another resource type
- Persistent data
- Automated tests
- Simple to understand

## Limitations

- It is a console application, not a website or mobile app
- It uses one JSON file, so it is not designed for many simultaneous users
- It has no login or role-based access
- The fine rules are made for this case study

## Short viva answer

"This project is a library management system implemented in Python. It manages members, books and digital resources. It allows the librarian to issue and return resources, apply fine rules and generate a reconciliation report. The system uses classes and inheritance for polymorphism, JSON for persistent storage and unit tests for verification."

## Viva questions and answers

### 1. Why did you use inheritance?

Inheritance is used because `Book` and `DigitalResource` are both types of `Resource`.

They share common properties such as:

- Resource ID
- Title
- Status

They also need different loan periods and fine rules. Therefore, both classes inherit the common `Resource` structure and override resource-specific behavior.

The relationship is: `Book is a Resource`, and `DigitalResource is a Resource`.

### 2. Inheritance versus composition: which did you use?

We use inheritance for `Book` and `DigitalResource` because they are different kinds of resource.

We use composition-like references in `Loan` because a loan contains the IDs of a member and a resource:

```python
loan.member_id
loan.resource_id
```

We are not saying that a loan is a member or a resource. It records relationships to existing objects. Therefore, composition is used for the loan relationships, while inheritance is used for the resource hierarchy.

### 3. Where is polymorphism in the code?

Polymorphism is in fine calculation.

Every resource object has a `calculate_fine()` method. However, `Book` and `DigitalResource` do not necessarily calculate a fine in exactly the same way.

The return workflow calls:

```python
loan.fine = resource.calculate_fine(loan.due_date, return_date)
```

Python checks the actual object type:

- For a `Book`, it uses the `Book.calculate_fine()` method.
- For a `DigitalResource`, it uses the `DigitalResource.calculate_fine()` method.

This is polymorphism because the same method call behaves differently for different resource types.

The reconciliation code also calls resource methods without checking for a specific resource class.

### 4. Why use a base class?

The `Resource` base class gives all resource types common properties and common rules.

It prevents the issue and return code from knowing every resource type separately. It also ensures that every resource must provide:

- `loan_period_days()`
- `fine_per_day()`
- The resource serialization method

The code can work with a general `Resource` object, while Python selects the correct subclass behavior.

### 5. What exactly does `abc.ABC` enforce, and when?

`abc.ABC` provides abstract base class behavior.

In this project, `Resource` defines abstract methods:

```python
@abstractmethod
def loan_period_days(self) -> int:
    pass

@abstractmethod
def fine_per_day(self) -> float:
    pass
```

An abstract method is not fully implemented in the base class. A subclass must implement it before the subclass can be instantiated.

For example, `Resource()` cannot normally be created directly because it is an abstract class and does not implement all abstract methods.

`Book` and `DigitalResource` implement both methods, so they can be created.

ABC enforcement occurs when Python creates an object. It does not enforce a type at compile time and does not perform runtime validation for every possible method call.

### 6. What is `__repr__`?

`__repr__` is a special Python method that returns a formal, readable string representation of an object.

It is mainly intended for debugging and development.

In this project, examples are:

```python
repr(member)
repr(resource)
repr(loan)
```

The project implementations show useful values such as the member ID or loan state. For example:

```text
Member(member_id='M001', name='Asha Rao')
Loan(loan_id='L-1234ABCD', active, fine=0.00)
```

Good `__repr__` output should help identify the object. Ideally, it should provide enough information to rebuild or understand the object.

### 7. What is `__str__`?

`__str__` creates a user-friendly string for displaying an object.

For example:

```python
print(member)
print(resource)
print(loan)
```

Python calls `__str__` and shows a simple description. If `__str__` is not implemented, Python falls back to `__repr__` or the default object representation.

The difference is:

- `__repr__`: useful for developers and debugging
- `__str__`: useful for users and screen output

### 8. How can you add a new resource type without rewriting workflows?

You can create a new subclass of `Resource`, for example:

```python
class Journal(Resource):
    def loan_period_days(self) -> int:
        return 21

    def fine_per_day(self) -> float:
        return 3.0

    def to_dict(self) -> dict:
        return {
            "kind": "journal",
            "resource_id": self.resource_id,
            "title": self.title,
            "status": self.status,
        }
```

You must also add a deserialization branch in `Resource.from_dict()` so JSON data can create the new type.

The existing issue, return and reconciliation workflows can continue to call the inherited or abstract method interface. They do not need to be rewritten as long as the new type implements the required methods.

There are still two small integration changes:

1. Add the new kind to the deserialization logic.
2. Add menu or service input if the user needs a way to create the new kind.

This is much better than adding a separate list of `if resource_type == "journal"` checks throughout every workflow.

### 9. What is the difference between overriding and overloading?

Overriding means one subclass provides a different implementation of a method inherited from a base class.

For example, `Book.calculate_fine()` overrides the base-class behavior.

Python also supports flexible method signatures, but it does not provide traditional compile-time method overloading like Java or C++. A method can have default arguments or accept multiple argument types, but it is not overloaded in the Java/C++ sense.

### 10. Why is `calculate_fine()` polymorphic?

The same method name is used for all resource types, but the method implementation depends on the object.

The service does not know whether it is handling a book or digital resource. Python resolves the subclass implementation at runtime.

### 11. How is data loaded from JSON into the correct class?

`LibraryRepository.load()` reads the `kind` field from each resource record.

`Resource.from_dict()` uses that value:

- `kind == "book"` creates a `Book`
- `kind == "digital"` creates a `DigitalResource`

This is called a factory-style deserialization process. It is needed because JSON itself does not remember Python class types.

### 12. Why did you validate in classes and in the service?

Classes validate each object's own state.

The service validates relationships and workflows:

- Member exists
- Resource exists
- Member is active
- Resource is available
- Resource is not currently issued
- Return date is not before issue date

Both levels are useful. Object validation protects individual objects, while service validation protects library operations.
