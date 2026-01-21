import pytest
from hardcover.util.input_parser import InputParser
from hardcover.util.schema_loader import SchemaLoader
from datetime import date

@pytest.fixture
def schema_loader(tmp_path):
    # Reset singleton BEFORE creating loader
    SchemaLoader._instance = None

    schema_dir = tmp_path / "schemas"
    schema_dir.mkdir(parents=True, exist_ok=True)

    test_yaml = """
            entity: users
            roots:
                users:
                    cardinality: list
                    args:
                        where: true
                        limit: true
                        offset: true
                        order_by: true
                        distinct_on: false
            fields:
                id: int
                username: citext
                books_count: int
                followers_count: int
                followed_users_count: int
            operators:
                int: ["_eq", "_neq", "_gt", "_lt", "_gte", "_lte"]
                str: ["_eq", "_neq", "_like", "_ilike"]
                citext: ["_eq", "_neq", "_like", "_ilike"]
            """
    (schema_dir / "example_user.yaml").write_text(test_yaml)

    return SchemaLoader(base_path=tmp_path)

@pytest.fixture
def input_parser():
    return InputParser()

def test_validate_root(input_parser):
    assert input_parser.validate_root("users", "users")
    assert input_parser.validate_root("user", "users") == False

def test_validate_fields(input_parser):
    test_fields = ["id", "username", "book.title"]
    test_valid_filters = input_parser.validate_fields("users", test_fields)
    assert test_valid_filters == ["id", "username"]

    test_fields = ["id.id", "username.username"]
    test_valid_filters = input_parser.validate_fields("users", test_fields)
    assert test_valid_filters == []

def test_fields_to_nested(input_parser):
    test_fields = ["id", "title", "contributions.role", "contributions.authors.name"]
    test_dict = input_parser.fields_to_nested(test_fields)
    expected_dict = {
            "id": {},
            "title": {},
            "contributions": {
                "role": {},
                "authors": {"name": {}}
            }
        }
    assert test_dict == expected_dict

def test_validate_filters(input_parser):
    test_filters = [("field", "op", "value"), ("id", "_eq", 1), ("username", "_gt", "name"), ("username", "_eq", "name")]
    validated_filters = input_parser.validate_filters("users", test_filters)
    assert validated_filters == [("id", "_eq", 1), ("username", "_eq", "name")]

def test_filters_to_nested(input_parser):
    test_filters = [("contributions.author.name", "_eq", "Brandon Sanderson"),("canonical.id", "_eq", 1)]
    nested_filters = input_parser.filters_to_nested(test_filters)
    assert nested_filters == {'contributions': {'author': {'name': {'_eq': 'Brandon Sanderson'}}}, 'canonical': {'id': {'_eq': 1}}}

def test_validate_order_by(input_parser):
    test_order_by = [("name", "asc"), ("username", "ascending"), ("id", "desc")]
    valid_fields = []
    assert input_parser.validate_order_by(valid_fields, test_order_by) == []

def test_validate_distinct_on(input_parser):
    test_distinct_on = ["username", "id"]
    valid_fields = ["id"]
    assert input_parser.validate_distinct_on(valid_fields, test_distinct_on) == ["id"]

def test_validate_date_string(input_parser):
    test_date = input_parser.validate_date_string("2026-01-01")
    assert isinstance(test_date, date)

    with pytest.raises(ValueError) as expected_error:
        test_date = input_parser.validate_date_string("01-01-2026")
    assert str(expected_error.value) == "Date must be in YYYY-MM-DD format"