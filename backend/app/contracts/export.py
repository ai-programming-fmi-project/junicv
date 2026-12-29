import json

from pydantic.json_schema import GenerateJsonSchema, models_json_schema

from app.contracts import SHARED_CONTRACTS


class SchemaWithoutFieldTitles(GenerateJsonSchema):
    def field_title_should_be_set(self, schema) -> bool:
        return False


def contracts_schema() -> dict:
    _, schema = models_json_schema(
        [(contract, "serialization") for contract in SHARED_CONTRACTS],
        schema_generator=SchemaWithoutFieldTitles,
    )
    return schema | {"title": "Contracts"}


if __name__ == "__main__":
    print(json.dumps(contracts_schema(), indent=2))
