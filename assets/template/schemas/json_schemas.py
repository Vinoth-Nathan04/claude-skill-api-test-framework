"""
JSON Schema contracts (language-neutral; useful when the backend team already
publishes schemas, e.g. from an OpenAPI spec's components/schemas).

Example:
    ORDER_SCHEMA = {
        "type": "object",
        "required": ["id", "sku", "qty"],
        "additionalProperties": False,
        "properties": {
            "id": {"type": "integer", "minimum": 1},
            "sku": {"type": "string", "minLength": 1},
            "qty": {"type": "integer", "minimum": 1},
        },
    }
    ORDER_LIST_SCHEMA = {"type": "array", "items": ORDER_SCHEMA}
"""
