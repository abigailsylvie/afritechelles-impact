import re
from datetime import datetime

def normalize_phone(phone):
    if phone is None or phone == "":
        return None
    cleaned = re.sub(r'\D', '', phone)
    if len(cleaned) == 11 and cleaned.startswith('1'):
        cleaned = cleaned[1:]
    if len(cleaned) >= 8 and len(cleaned) <= 12:   # loosened: WhatsApp numbers vary by country
        return cleaned
    else:
        return None

def normalize_name(name):
    if name is None or name.strip() == "":
        return None
    cleaned = name.strip()
    cleaned = " ".join(cleaned.split())
    cleaned = cleaned.title()
    return cleaned

def normalize_email(email):
    if not email:
        return None
    cleaned = email.strip().lower()
    if "@" not in cleaned or "." not in cleaned:
        return None
    return cleaned

def normalize_date(date_str):
    if not date_str:
        return None
    formats = ["%m/%d/%Y %H:%M:%S", "%d/%m/%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S", "%m/%d/%Y", "%d/%m/%Y", "%Y-%m-%d"]
    for fmt in formats:
        try:
            return datetime.strptime(date_str.strip(), fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None

def normalize_text_field(value):
    if not value:
        return ""
    return value.strip()

def validate_record(record):
    errors = []

    name = normalize_name(record.get("Nom complet"))
    if not name:
        errors.append("invalid or missing name")

    phone = normalize_phone(record.get("Numéro WhatsApp"))
    if not phone:
        errors.append("invalid or missing WhatsApp number")

    email = normalize_email(record.get("Adresse email"))
    if not email:
        errors.append("invalid or missing email")

    date = normalize_date(record.get("Timestamp"))
    if not date:
        errors.append("invalid or missing timestamp")

    if errors:
        return False, errors

    clean_record = {
        "name": name,
        "phone": phone,
        "email": email,
        "date": date,
        "city": normalize_text_field(record.get("Ville")),
        "education_level": normalize_text_field(record.get("Niveau d'études")),
        "field_of_interest": normalize_text_field(record.get("Domaine d'intérêt")),
        "status": normalize_text_field(record.get("Tu es...")),
    }
    return True, clean_record

def clean_batch(raw_records):
    clean_records = []
    rejected_records = []

    for record in raw_records:
        is_valid, result = validate_record(record)
        if is_valid:
            clean_records.append(result)
        else:
            rejected_records.append({"record": record, "errors": result})

    return clean_records, rejected_records