# HardCoverPy

**Beta Release (V1)** = Use this library to query [HardCover API](https://docs.hardcover.app/api/getting-started/) via Python objects.

## Project Overview
The HardCoverPy Client provides a streamlined interface to interact with the HardCover GraphQL API. It abstracts away:

- Query building
- Transport layer (HTTP requests / authentication)
- Parsing GraphQL responses into Python objects

**High-Level Flow:**


> YAML Schemas -> SchemaLoader -> InputParser -> QueryBuilder -> TransportLayer -> HardCoverClient -> Python Objects

This is a beta release focused on **read-only** usage for testing and experimentation. 

## Project Structure
``` bash
HardCover/
├── README.md
├── .env
├── .env.example
├── requirements.txt
├── hardcover/ # Core package
│    ├── client.py # HardCoverClient
│    ├── transport.py # TransportLayer
│    ├── models/ # Pydantic models
│    ├── query/ # QueryBuilder logic
│    └── util/ # Utilities & schema loading
│        ├── specs/ # Python schema objects
│        └── schemas/ # YAML schema files
└── tests/ # Unit / integration tests
```

## Assumptions

This library is a **beta client** for the HardCover GraphQL API. Since the API is still under active development, the following assumptions apply:


1. **Stable fields and relationships**
   - We assume the primary entities (e.g., `users`, `books`, `authors`) and their top-level fields are stable.
   - Nested fields may change or be added; beta testers should expect some updates.

2. **SQL-like query support**
   - The API supports filtering, limiting, ordering, and pagination on primary entities.
   - Nested field support is **partial/soft**; not all nested queries are guaranteed to work yet.

3. **Dot-path syntax for filters and fields**
   - To access nested fields, use dot-path notation in filters or field selections:
     ```python
     filters = [("author.name", "_eq", "John Doe")]
     fields = ["id", "title", "author.name"]
     ```
   - Each segment corresponds to a key in the YAML schemas and Python `SchemaSpec` objects.
   - Example: `author.name` → `SchemaSpec.entities['authors'].fields['name']`.
   - **Currently, distinct_on and order_by do not support nested fields as parameters.**

4. **Checking valid fields and operations**
   - The library exposes **Python objects reflecting YAML schemas** (`SchemaLoader` → `SchemaSpec` → `EntitySpec` → `FieldSpec`) to validate queries.
   - Use these objects to verify which fields and filter operations are supported:
     ```python
     from hardcover.util.schema_loader import SchemaLoader

     loader = SchemaLoader()
     print(loader.get_fields("users"))             # Returns valid fields
     print(loader.get_operators("users"))          # Returns allowed filter operators per field type
     ```

5. **Beta testing caution**
   - Queries may fail if new fields or relationships are introduced in the API.
   - Always check the current `schemas/` YAML files or `SchemaLoader` objects for the latest supported fields and operators.

## Installation 
``` bash
# Clone the repo
git clone https://github.com/mtuand/HardCoverPy.git
cd HardCoverPy

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install the library in editable mode
pip install -e .
```

> Create a .env file based on .env.example with your API Key:

```
HARDCOVER_API_KEY=YOUR_API_KEY_HERE
```

### Quickstart Example

```bash
from hardcover.client import HardCoverClient

# Initialize client (calls get_me() internally)
client = HardCoverClient()

# Get your own user
me = client.get_me()
print(me.id)

# Fetch authors with filters, limited fields, and ordering
authors = client.get_authors(
    filters=[("born_date", "_gt", "1955-11-05")],
    fields=["id", "name", "born_date"],
    limit=3,
    order_by=[("born_date", "asc")],
    distinct_on=["name"]
)
for author in authors:
    print(author.name, author.born_date)

# Getting books from your library (with a rating of 4):
user_books = client.get_user_books(
    filters = [("user_id", "_eq", client.user_id), ("rating", "_eq", 4.0)],
    fields = ["book.title", "book.pages", "book.release_date"],
    limit = 3
    )

for user_book in user_books:
    print(user_book.book.title)

    
```

## Testing
```bash
pytest tests/
```

## Beta Testing Notes

- This release is read-only and intended for testing only.  
- Some fields or endpoints may change as the HardCover API evolves.  
- Please report any issues or unexpected behaviors via GitHub Issues.  
- Future releases will versioning and additional support for GraphQL behavior, and potentially exposing this project for additional contributors.