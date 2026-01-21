from typing import List, Dict, Any, Set, Tuple
from hardcover.util.schema_loader import SchemaLoader
from datetime import datetime, date

class InputParser:
    def __init__(self):
        self.schema_loader = SchemaLoader()

    def validate_root(self, entity: str, root: str):
        root_spec = self.schema_loader.get_root(root)
        return entity == root_spec.entity
    
    def validate_fields(self, root_name: str, field_list: List[str]) -> List[str]:
        """
        Validate a list of dot-notation fields for a given root.
        Returns only valid field paths.

        Handles nested entities, stops descent at scalars,
        and prints warnings for invalid paths.
        """
        root = self.schema_loader.get_root(root_name)
        current_entity = self.schema_loader.get_entity(root.entity)

        if not field_list:
            # return scalar all top-level scalar fields
            valid = []
            for f_key,field in current_entity.fields.items():
                if self.schema_loader.get_entity(field.type):
                    continue
                valid.append(f_key)
            return valid

        valid = []
        invalid = []

        for path in field_list:
            parts = path.split(".")
            entity_ptr = current_entity  # start at root entity
            for i, part in enumerate(parts):
                fields = self.schema_loader.get_fields(entity_ptr.name)

                if part not in fields:
                    invalid.append(path)
                    print(f"Invalid field path: {path} (missing '{part}')")
                    break

                # Descend if the field references another entity
                field_type = fields[part].type
                next_entity = self.schema_loader.get_entity(field_type)
                is_last = i == len(parts) - 1
                if next_entity:
                    if is_last:
                        invalid.append(path)
                        print(f"Field '{part}' in path '{path}' is an object and requires subfields")
                        break
                    entity_ptr = next_entity
                else:
                    # Scalar field: cannot descend further
                    if not is_last:
                        invalid.append(path)
                        print(f"Cannot descend into scalar '{part}' in path '{path}'")
                        break
                    entity_ptr = None  # no further descent

            else:
                # All parts valid → add to valid list
                valid.append(path)

        if invalid:
            print(f"Warning: ignoring invalid fields: {invalid}")

        return valid


    def fields_to_nested(self, fields_list: List[str]) -> Dict[str, Any]:
        """
        Convert dot-notation list into nested dict.
        Example:
        ["id", "title", "contributions.role", "contributions.authors.name"]
        ->
        {
            "id": True,
            "title": True,
            "contributions": {
                "role": True,
                "authors": {"name": True}
            }
        }
        """
        nested = {}
        for field in fields_list:
            parts = field.split(".")
            current = nested
            for part in parts:
                current = current.setdefault(part, {})
        return nested
    
    def filters_to_nested(self, filters: List[Tuple]) -> Dict[str, Any]:
        nested = {}
        for filter in filters:
            field, op, val = filter
            parts = field.split(".")
            current = nested
            for part in parts:
                current = current.setdefault(part, {})
            current[op] = val
        return nested

    def validate_filters(self, root_name: str, filters: List[Tuple[str, str, Any]]) -> List[Tuple[str, str, Any]]:
        """
        Iteratively validate a list of filters (dot_path, operator, value) against the schema.
        Returns the list of valid filters; invalid ones are printed as warnings.
        Only checks dot-paths and leaf operator/type.
        """
        root = self.schema_loader.get_root(root_name)

        if not root.supports_where:
            return []

        if not filters:
            raise ValueError("This root requires filters")

        root_entity = self.schema_loader.get_entity(root.entity)
        valid_filters = []
        invalid_filters = []

        for field_path, op, val in filters:
            parts = field_path.split(".")
            current_entity = root_entity
            valid_path = True

            # Traverse the path iteratively
            for i, part in enumerate(parts):
                if part not in current_entity.fields:
                    print(f"Warning: invalid path in filter: {'.'.join(parts[:i+1])}")
                    valid_path = False
                    break

                field_spec = current_entity.fields[part]

                # Only descend into relationships if not at the leaf
                if i < len(parts) - 1:
                    if not self.schema_loader.get_entity(field_spec.type):
                        print(f"Warning: cannot descend into scalar field: {'.'.join(parts[:i+1])}")
                        valid_path = False
                        break
                    current_entity = self.schema_loader.get_entity(field_spec.type)

            if not valid_path:
                invalid_filters.append((field_path, op, val))
                continue

            # Leaf node validation
            leaf_field_spec = current_entity.fields[parts[-1]]

            # Operator check
            operators = root_entity.allowed_operators  # or per-entity if schema tracks separately
            if op not in operators[leaf_field_spec.type]:
                print(f"Warning: invalid operator in filter: {(field_path, op, val)}")
                invalid_filters.append((field_path, op, val))
                continue

            # Value type check
            expected_type = self.schema_loader.get_field_data_type(leaf_field_spec.type)
            if expected_type.__name__ == "date":
                val = self.validate_date_string(val)
            if not isinstance(val, expected_type):
                print(f"Warning: invalid value type in filter: {(field_path, op, val)}")
                invalid_filters.append((field_path, op, val))
                continue

            # Passed all checks
            valid_filters.append((field_path, op, val))

        if not valid_filters:
            raise ValueError("No valid filters detected. Root requires at least one valid filter.")
        
        return valid_filters
    
    def validate_order_by(self, valid_fields: List, order_by: List[Tuple]):
        # TODO handle nested order_by fields
        invalid = []
        valid = []
        for field, dir in order_by:
            if field in valid_fields and dir in ["asc", "desc"]:
                valid.append((field,dir))
            else:
                invalid.append((field,dir))
        if invalid:
            print(f"Invalid order_by parameters {invalid}")
        return valid
    
    def validate_distinct_on(self, valid_fields: List, distinct_on = List):
        # TODO handle nested distinct_on fields
        invalid = []
        valid = []
        for field in distinct_on:
            if field not in valid_fields:
                invalid.append(field)
            else:
                valid.append(field)
        if invalid:
            print(f"Invalid order_by parameters {invalid}")
        return valid
    
    def validate_date_string(self, value: str):
            try:
                date.fromisoformat(value)
            except ValueError:
                raise ValueError("Date must be in YYYY-MM-DD format")
            return date.fromisoformat(value)