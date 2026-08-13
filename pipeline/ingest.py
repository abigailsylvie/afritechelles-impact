import csv

def fetch_source(filepath):
    records = []
    with open(filepath, mode="r", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        reader.fieldnames = [name.strip() for name in reader.fieldnames]  # strip whitespace from headers
        for row in reader:
            records.append(row)
    return records

def fetch_all(filepaths):
    all_records = []
    for path in filepaths:
        all_records.extend(fetch_source(path))
    return all_records