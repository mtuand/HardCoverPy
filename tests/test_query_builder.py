import pytest
from hardcover.query.builder import QueryBuilder, QuerySpec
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
def query_builder():
    return QueryBuilder()

def test_build_field_string(query_builder):
    test_fields = ["id", "username", "book.title"]
    test_valid_filters = query_builder.parser.validate_fields("users", test_fields)
    test_nested_dict = query_builder.parser.fields_to_nested(test_valid_filters)
    gql_fields = query_builder.build_field_string(test_nested_dict)
    assert gql_fields == "  id\n  username"

def test_build_where_clause(query_builder):
    test_filters = [
        ("field", "op", "value"),
        ("id", "_eq", 1),
        ("username", "_gt", "name"),
        ("username", "_eq", "name")
    ]

    # Validate filters
    test_valid_filters = query_builder.parser.validate_filters("users", test_filters)

    # Build the GraphQL where clause
    test_where_clause, test_filters_info = query_builder.build_where_clause("users", test_valid_filters)

    # Expected string with NO leading indentation
    expected_where = (
        "where: {\n"
        "  id: { _eq: $id }\n"
        "  username: { _eq: $username }\n"
        "}"
    )

    # Assert equality
    expected_filters_info = [{'field': 'id', 'var_name': 'id', 'op': '_eq', 'gqltype': 'Int!', 'value': 1}, {'field': 'username', 'var_name': 'username', 'op': '_eq', 'gqltype': 'citext', 'value': 'name'}]
    assert test_where_clause == expected_where
    assert test_filters_info == expected_filters_info

def test_build_order_clause(query_builder):
    test_order_by = query_builder.build_order_by_clause([("born_date", "asc"), ("death_date", "desc")])
    assert test_order_by == "order_by: [{ born_date: asc }, { death_date: desc }]"

def test_build_distinct_on_clause(query_builder):
    test_distinct_on = query_builder.build_distinct_on_clause(["book_id"])
    assert test_distinct_on == "distinct_on: [book_id]"

def test_compile(query_builder):
        spec = QuerySpec(
            name="UserQuery",
            root="users",  # adjust root if needed
            entity="users",  # e.g., "user" -> "User" for validation
            fields=["id", "username"],
            filters=[("id", "_eq", 1)],
            order_by=None,
            distinct_on=None,
            limit=1,
            offset=None
        )
        # --- Step 2: Compile query using your QueryBuilder ---
        test_q, test_v = query_builder.compile(spec)
        print(test_v)

        expected_query = (
            "query UserQuery($id: Int!, $limit: Int) {\n"
            "users(where: {\n"
            "  id: { _eq: $id }\n"
            "},\n"
            "  limit: $limit) {\n"
            "  id\n"
            "  username\n"
            "}\n"
            "}"
        )
        assert " ".join(test_q.split()) == " ".join(expected_query.split())
        assert test_v == {'id': 1, 'limit': 1}