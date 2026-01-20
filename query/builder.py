# queries.py
import logging
from typing import Any, Dict
from util.input_parser import InputParser
from util.schema_loader import SchemaLoader
from query.queryspec import QuerySpec

logger = logging.getLogger(__name__)
class QueryBuilder:
    def __init__(self):
        self.parser = InputParser()  # singleton SchemaLoader inside

    GET_USER_BOOKS = """
        query GetUserBooks($user_id: Int!) {
        user_books(
            where: { user_id: { _eq: $user_id } },
            limit: 10,
            distinct_on: book_id
        ) {
            book {
            title
            }
            status_id
            review
            rating
            user_book_status{
                status
            }
        }
        }
        """
    
    GET_BOOKS = """
        query GetBooks{
            books(where: {title: {_eq: "The Lord of the Rings"}, subtitle: {_eq: "The Fellowship of the Ring, The Two Towers, The Return of the King" } } ) {
                id,
                title,
                subtitle,
                rating,
                description,
                alternative_titles,
                activities_count,
                release_date,
                pages,
                contributions{
                    author {
                        name
                    }
                }
            }
        }
    """

    def query_user_books(self, fields=[]):
        """
        Build a GraphQL query for user_books with fixed fields.
        :param user_id_var: variable name for user_id filter
        :param limit: number of results to fetch
        :return: GraphQL query string
        """
        valid = self.parser.validate_fields("user_books", fields)

        if not valid:
            # fallback to default field if nothing valid was requested
            valid = [ "book.title", "status_id", "review", "rating", "user_book_status.status" ]
        # Convert the predefined dot-list into nested dict
        nested_fields = self.parser.fields_to_nested(valid)

        # Render GraphQL-ready field string
        field_str = self.build_field_string(nested_fields, indent=4)

        # Build the query string
        query = f"""
            query GetUserBooks($user_id: Int!, $limit: Int!) {{
                user_books(
                    where: {{ user_id: {{ _eq: $user_id }} }},
                    limit: $limit,
                    distinct_on: book_id
                ) {{
                    {field_str}
                        }}
                    }}
                    """
        return query

    def build_field_string(self, fields_dict: Dict[str, Any], indent: int = 2) -> str:
        """
        Convert nested dict into GraphQL field string.
        """
        lines = []
        sp = " " * indent
        for key, val in fields_dict.items():
            if not val:
                lines.append(f"{sp}{key}")
            else:
                nested = self.build_field_string(val, indent + 2)
                lines.append(f"{sp}{key} {{\n{nested}\n{sp}}}")
        return "\n".join(lines)
    
    def build_where_clause(self, entity, valid_filters=[]):
        """
        Build a GraphQL-ready where clause and filters info from validated filters.

        Args:
            valid_filters: list of tuples (dot_path, op, value)
            entity: root entity name
            schema_loader: SchemaLoader instance

        Returns:
            where_clause: str, fully nested GraphQL 'where' clause
            filters_info: list of dicts containing:
                - field: original dot path (used for nested query structure)
                - var_name: GraphQL-safe variable name
                - op: operator
                - gqltype: GraphQL type of leaf field
                - value: filter value
        """
        schema_loader = SchemaLoader()
        filters_info = []
        where_lines = []

        for field_path, op, value in valid_filters:
            # GraphQL-safe variable name
            var_name = field_path.replace(".", "_")

            # Walk dot path to leaf entity/field
            parts = field_path.split(".")
            current_entity = schema_loader.get_entity(entity)
            for part in parts[:-1]:
                current_entity = schema_loader.get_entity(current_entity.fields[part].type)
            leaf_field = parts[-1]

            # Get GraphQL type of the leaf field
            gqltype = schema_loader.get_field_graphql_type(current_entity.name, leaf_field)

            # Save filters_info for variables
            filters_info.append({
                "field": field_path,
                "var_name": var_name,
                "op": op,
                "gqltype": gqltype,
                "value": value
            })

            # Build nested where line iteratively
            line = ""
            for i, part in enumerate(parts):
                if i == len(parts) - 1:
                    # Leaf node
                    line += f"{part}: {{ {op}: ${var_name} }}"
                else:
                    line += f"{part}: {{ "
            # Close all nested braces
            line += " }" * (len(parts) - 1)
            where_lines.append(line)

        # Combine lines into final where clause
        where_clause = "where: {\n  " + "\n  ".join(where_lines) + "\n}"
        return where_clause, filters_info

    def build_order_by_clause(self, order_by: list[tuple[str, str]]) -> str:
        if not order_by:
            return ""

        items = [f"{{ {key}: {direction} }}" for key, direction in order_by]
        return f"order_by: [{', '.join(items)}]"
    
    def build_distinct_on_clause(self,distinct_on: list[str]):
        if not distinct_on:
            return ""
        return f"distinct_on: [{', '.join(distinct_on)}]"
    
    
    def compile(self, spec: QuerySpec):
        """
        Build a dynamic GraphQL query from a QuerySpec.
        Returns a tuple: (query string, variables dictionary)
        """
        if not self.parser.validate_root(spec.entity, spec.root):
            return
        # --- Step 1: Load filters info ---
        valid_filters = self.parser.validate_filters(spec.root,spec.filters)
        if valid_filters:
            where_lines, filters_info = self.build_where_clause(spec.entity, spec.filters)  # list of dicts with keys: field, op, value, gqltype
        else:
            filters_info = []

        # --- Step 2: Validate requested fields ---
        valid_fields = self.parser.validate_fields(spec.root, spec.fields)
        nested_fields = self.parser.fields_to_nested(valid_fields)
        field_str = self.build_field_string(nested_fields, indent=4)
        # --- Step 3: Build variable definitions ---
        var_defs = [f"${f['var_name']}: {f['gqltype']}" for f in filters_info]
        if spec.limit is not None:
            var_defs.append("$limit: Int")
        if spec.offset is not None:
            var_defs.append("$offset: Int")
        var_defs_str = ", ".join(var_defs)

        if spec.order_by:
            valid_order_by = self.parser.validate_order_by(valid_fields, spec.order_by)
            order_by_clause = self.build_order_by_clause(valid_order_by)
        else:
            order_by_clause = []

        if spec.distinct_on:
            valid_distinct_on = self.parser.validate_distinct_on(valid_fields, spec.distinct_on)
            if valid_distinct_on:
                distinct_on_clause = self.build_distinct_on_clause(valid_distinct_on)
        else:
            distinct_on_clause = []

        # --- Step 4: Build arguments for root field ---
        args_list = []
        if filters_info:
            args_list.append(where_lines)
        if order_by_clause:
            args_list.append(order_by_clause)
        if distinct_on_clause:
            args_list.append(distinct_on_clause)
        if spec.limit is not None:
            args_list.append("limit: $limit")
        if spec.offset is not None:
            args_list.append("offset: $offset")
        args_str = ",\n    ".join(args_list)
        # --- Step 5: Assemble final query ---
        
        # Only add parentheses if there are any variable defs
        if var_defs_str:
            query_header = f"query {spec.name}({var_defs_str})"
        else:
            query_header = f"query {spec.name}" 
        root_args = f"({args_str})" if args_str.strip() else ""
        query = f"""{query_header} {{
        {spec.root}{root_args} {{
        {field_str}
        }}
        }}"""

        # --- Step 6: Build variables dict ---
        variables = {f['var_name']: f['value'] for f in filters_info}
        if spec.limit is not None:
            variables["limit"] = spec.limit
        if spec.offset is not None:
            variables["offset"] = spec.offset

    
        return query, variables