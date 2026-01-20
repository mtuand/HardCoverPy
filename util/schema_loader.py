import os
import yaml
from pathlib import Path
from typing import Dict, Any, List
from .specs.schemaspec import SchemaSpec
from .specs.entityspec import EntitySpec, FieldSpec
from .specs.rootspec import RootSpec
from datetime import date

class SchemaLoader:
    _instance = None  # singleton

    def __new__(cls, base_path=None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, base_path=None):
        if hasattr(self, "_initialized") and self._initialized:
            return  # avoid re-initializing singleton

        self.base_dir = Path(base_path or os.path.dirname(os.path.abspath(__file__)))
        self.schema_dir = (self.base_dir / "schemas").resolve()
        self.schemas: SchemaSpec

        # Load all YAML schemas
        # for each file. we will load it up into partitions. 
        entities = {}
        all_roots = {}
        for file in self.schema_dir.glob("*.yaml"):
            with open(file, "r") as f:
                data = yaml.safe_load(f)

            entity_name = data["entity"]
            if "roots" in data:
                for root_name, r in data["roots"].items():
                    args = r.get("args")
                    root = RootSpec(
                        name=root_name,
                        entity=entity_name,
                        cardinality=r["cardinality"],
                        supports_where=args.get("where"),
                        supports_limit=args.get("limit"),
                        supports_offset=args.get("offset"),
                        supports_order_by=args.get("order_by"),
                        supports_distinct_on=args.get("distinct_on")
                    )
                    all_roots[root_name] = root
            fields = {}
            for f,f_type in data.get("fields").items():
                fields[f] = FieldSpec(
                    name=f,
                    type=f_type
                )
            operators = data.get("operators", {})
            entities[entity_name] = EntitySpec(
                name=entity_name,
                fields=fields,
                allowed_operators=operators
            )

            self.schemas = SchemaSpec(
                version="1.0",
                entities=entities,
                roots=all_roots
            )
        self._initialized = True

    def get_root(self, root_name: str) -> List[str]:
        return self.schemas.roots.get(root_name, "")
    
    def get_entity(self, entity_name: str):
        return self.schemas.entities.get(entity_name, None)

    def get_fields(self, entity_name: str) -> Dict[str, str]:
        """
        Returns: dict of 'field_name' -> 'type'
        """
        entity_fields = self.schemas.entities.get(entity_name, {})
        if entity_fields:
            return entity_fields.fields
        return entity_fields

    def get_field_data_type(self, field_type: str) -> str:
        """
        Returns the Python Type of a specific field in an entity.
        """
        TYPE_MAP = {"int": int, 
                    "str": str, 
                    "float": float, 
                    "bool": bool, 
                    "citext": str, 
                    "numeric": float, 
                    "date": date, 
                    "bigint": int }


        return TYPE_MAP.get(field_type)

    def get_operators(self, entity_name: str) -> Dict[str, str]:
        """
        Returns: list of legal operations for field Type
        """
        all_operators = self.schemas.entities.get(entity_name, {})
        if all_operators:
            return all_operators.allowed_operators
        return all_operators
    
    
    def get_field_def(self, entity_name: str, field_name: str) -> dict | None:
        """
        Returns the yaml defined data type for given field.
        Example: 'username' -> 'str'
        """
        return (
            self.schemas
            .get(entity_name, {})
            .get("fields", {})
            .get(field_name)
        )

    def get_field_graphql_type(
        self,
        entity_name: str,
        field_name: str
    ) -> str | None:
        """
        Returns GraphQL type string (e.g. Int!, Float!, Boolean!).
        """
        GQL_TYPE_MAP = {
            "int": "Int!",
            "str": "String!",
            "float": "Float!",
            "bool": "Boolean!",
            "citext": "citext",
            "numeric": "numeric",
            "date": "date",
            "bigint":"bigint!"
        }

        field_def = self.schemas.entities[entity_name].fields.get(field_name, None)

        if not field_def:
            return field_def

        return GQL_TYPE_MAP[field_def.type]