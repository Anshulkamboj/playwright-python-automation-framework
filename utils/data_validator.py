import re


def normalize_value(value):
    if value is None:
        return ""

    return str(value).strip()


def validate_employee(record: dict) -> list[str]:

    errors = []

    employee_id = normalize_value(record.get("employee_id"))
    name = normalize_value(record.get("name"))
    age = normalize_value(record.get("age"))
    email = normalize_value(record.get("email"))

    # Employee ID validation
    if not employee_id:
        errors.append("Employee ID is mandatory")

    # Name validation
    if not name:
        errors.append("Name is mandatory")

    # Age validation
    if not age:
        errors.append("Age is mandatory")
    else:
        try:
            age_value = int(age)

            if not 18 <= age_value <= 60:
                errors.append("Age must be between 18 and 60")

        except ValueError:
            errors.append("Age must be an integer")

    # Email validation
    if not email:
        errors.append("Email is mandatory")
    elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        errors.append("Invalid email format")

    return errors


def validate_records(records: list[dict]) -> dict:

    successful = []
    rejected = []
    seen_ids = set()

    for record in records:

        errors = validate_employee(record)

        employee_id = normalize_value(record.get("employee_id"))

        # Duplicate validation
        if employee_id:
            if employee_id in seen_ids:
                errors.append("Duplicate Employee ID")
            else:
                seen_ids.add(employee_id)

        if errors:
            rejected.append({**record, "actual_status": "Rejected", "errors": errors})
        else:
            successful.append({**record, "actual_status": "Success", "errors": []})

    return {
        "total": len(records),
        "success_count": len(successful),
        "rejected_count": len(rejected),
        "successful_records": successful,
        "rejected_records": rejected,
    }
