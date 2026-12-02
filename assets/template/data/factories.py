"""
DYNAMIC TEST DATA with Faker: fresh realistic data every run, so no
"email already exists" failures. **overrides lets one test change one field
(ideal for negative tests:  user_payload(email="not-an-email")).

Add one <resource>_payload() function per resource you create via the API.
"""
from faker import Faker

fake = Faker()


def user_payload(**overrides) -> dict:
    """Example factory - adapt or delete."""
    data = {
        "name": fake.name(),
        "username": fake.unique.user_name(),
        "email": fake.unique.email(),
    }
    data.update(overrides)
    return data
