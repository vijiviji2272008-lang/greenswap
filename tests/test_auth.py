import pytest

from utils.validators import validate_registration


def test_registration_normalizes_name_email_and_phone():
    result = validate_registration(
        "  Asha Rao  ",
        "  ASHA@example.com ",
        "correct horse battery",
        " 1234567890 ",
    )
    assert result == {
        "name": "Asha Rao",
        "email": "asha@example.com",
        "password": "correct horse battery",
        "phone": "1234567890",
    }


@pytest.mark.parametrize(
    "name,email,password,phone",
    [
        ("A", "asha@example.com", "password123", ""),
        ("Asha", "not-an-email", "password123", ""),
        ("Asha", "asha@example.com", "short", ""),
        ("Asha", "asha@example.com", "password123", "x" * 31),
    ],
)
def test_registration_rejects_invalid_data(name, email, password, phone):
    with pytest.raises(ValueError):
        validate_registration(name, email, password, phone)


def test_registration_rejects_missing_fields():
    with pytest.raises(ValueError):
        validate_registration("", "", "")
