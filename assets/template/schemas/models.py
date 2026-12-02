"""
SCHEMAS with pydantic: response contracts.
If the backend renames/removes a field or changes a type, validation fails.

Example (replace with the real API's models):

    from typing import Literal
    from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

    class Order(BaseModel):
        model_config = ConfigDict(extra="forbid")   # unexpected NEW fields also fail
        id: int = Field(gt=0)
        sku: str = Field(min_length=1)
        qty: int = Field(gt=0)
        status: Literal["PLACED", "PAID", "SHIPPED", "CANCELLED"]
        customer_email: EmailStr

        @field_validator("sku")
        @classmethod
        def sku_upper(cls, v: str) -> str:
            if v != v.upper():
                raise ValueError("sku must be upper-case")
            return v
"""
from pydantic import BaseModel, ConfigDict, Field  # noqa: F401
