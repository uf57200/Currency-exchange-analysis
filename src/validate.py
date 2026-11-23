from pydantic import ValidationError
from src.models import RateRecord

def validate_records(raw_records):
    """Validate each API row; reject invalid rows and report the count."""
    valid, errors = [], []
    for index, record in enumerate(raw_records):
        try:
            valid.append(RateRecord.model_validate(record).model_dump())
        except ValidationError as exc:
            errors.append((index, str(exc)))
    if errors:
        print(f"Rejected {len(errors)} invalid record(s). First error: {errors[0][1]}")
    print(f"Validated {len(valid):,} records.")
    if not valid:
        raise ValueError("No valid records remain after Pydantic validation.")
    return valid
