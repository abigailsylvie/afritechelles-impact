from pipeline.clean import normalize_phone, normalize_date, validate_record

def test_normalize_phone_strips_formatting():
    assert normalize_phone("(555) 123-4567") == "5551234567"

def test_normalize_phone_strips_country_code():
    assert normalize_phone("+1 555 123 4567") == "5551234567"

def test_normalize_phone_rejects_too_short():
    assert normalize_phone("12345") is None

def test_normalize_phone_handles_empty():
    assert normalize_phone("") is None
    assert normalize_phone(None) is None

def test_normalize_date_parses_slash_format():
    assert normalize_date("12/31/2024 10:00:00") == "2024-12-31"

def test_normalize_date_parses_iso_format():
    assert normalize_date("2024-01-15") == "2024-01-15"

def test_normalize_date_rejects_garbage():
    assert normalize_date("not a date") is None

def test_validate_record_accepts_valid_row():
    record = {
        "Nom complet": "john doe",
        "Numéro WhatsApp": "555-123-4567",
        "Adresse email": "john@example.com",
        "Timestamp": "12/31/2024 10:00:00",
    }
    is_valid, result = validate_record(record)
    assert is_valid is True
    assert result["name"] == "John Doe"

def test_validate_record_rejects_missing_phone():
    record = {
        "Nom complet": "john doe",
        "Numéro WhatsApp": "",
        "Adresse email": "john@example.com",
        "Timestamp": "12/31/2024 10:00:00",
    }
    is_valid, errors = validate_record(record)
    assert is_valid is False
    assert "invalid or missing WhatsApp number" in errors