# Class relationships

```mermaid
classDiagram
    class Member
    class Resource {
        <<abstract>>
        +loan_period_days()
        +fine_per_day()
        +calculate_fine()
    }
    class Book {
        +loan_period_days()
        +calculate_fine()
    }
    class DigitalResource
    class Loan

    Resource <|-- Book
    Resource <|-- DigitalResource
    Loan *-- Member : stores member_id
    Loan *-- Resource : stores resource_id
```

Inheritance is useful because `Book` and `DigitalResource` share resource identity and state but vary in loan and fine behavior. `Loan` is composition-like: it contains/captures references to a specific member and resource and has a lifecycle of its own. Workflows use the `Resource.calculate_fine()` polymorphic method, so adding a new resource type normally requires a new subclass and kind deserialization case rather than rewriting issue/return/report branches.
