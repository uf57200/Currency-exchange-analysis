from datetime import date
from pydantic import BaseModel, ConfigDict, Field, field_validator

class RateRecord(BaseModel):
    model_config = ConfigDict(extra="ignore")

    date: date
    base: str = Field(min_length=3, max_length=3)
    quote: str = Field(min_length=3, max_length=3)
    rate: float = Field(gt=0, allow_inf_nan=False)

    @field_validator("base", "quote")
    @classmethod
    def uppercase_currency_code(cls, value: str) -> str:
        value = value.upper()
        if not value.isalpha():
            raise ValueError("Currency codes must contain letters only")
        return value
