import pytest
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

def test_schema_loader_ingestion(schema_loader):
    assert schema_loader.schemas is not None
    assert "users" in schema_loader.schemas.entities
    assert "users" in schema_loader.schemas.roots

def test_get_root(schema_loader):
    assert schema_loader.get_root("users")
    assert schema_loader.get_root("me") == ""

def test_get_entity(schema_loader):
    assert schema_loader.get_entity("users")
    assert schema_loader.get_entity("me") is None

def test_get_fields(schema_loader):
    assert schema_loader.get_fields("users")
    assert schema_loader.get_fields("USERS") == {}

def test_get_field_data_type(schema_loader):
    assert schema_loader.get_field_data_type("int") == int
    assert schema_loader.get_field_data_type("str") == str
    assert schema_loader.get_field_data_type("float") == float
    assert schema_loader.get_field_data_type("bool") == bool
    assert schema_loader.get_field_data_type("citext") == str
    assert schema_loader.get_field_data_type("date") == date
    assert schema_loader.get_field_data_type("bigint") == int

def test_get_operators(schema_loader):
    assert schema_loader.get_operators("users")
    assert schema_loader.get_operators("USERS") == {}

def test_get_field_graphql_type(schema_loader):
    assert schema_loader.get_field_graphql_type("users", "username") == "citext"
    assert schema_loader.get_field_graphql_type("users", "id") == "Int!"