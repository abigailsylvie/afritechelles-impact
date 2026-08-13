import os
from dotenv import load_dotenv

from pipeline.ingest import fetch_all
from pipeline.clean import clean_batch
from pipeline.models import init_db
from pipeline.storage import save, save_import_log
from pipeline.report import generate_report
from pipeline.notify import send_alert

load_dotenv()
WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")

def run_pipeline(filepaths):
    init_db()

    try:
        raw_records = fetch_all(filepaths)
        clean_records, rejected_records = clean_batch(raw_records)

        save(clean_records)
        save_import_log(
            source=",".join(filepaths),
            rows_in=len(raw_records),
            rows_clean=len(clean_records),
            rows_rejected=len(rejected_records),
        )

        print(f"Processed {len(raw_records)} rows: {len(clean_records)} clean, {len(rejected_records)} rejected")
        if rejected_records:
            print("Rejected records:")
            for r in rejected_records:
                print(f"  {r['record']} -> {r['errors']}")

        generate_report(rejected_records)
        print("Report generated: report.pdf" + (", rejected.csv" if rejected_records else ""))

    except Exception as e:
        send_alert(f"Pipeline failed: {e}", WEBHOOK_URL)
        raise

if __name__ == "__main__":
    run_pipeline(["data/raw/sample.csv"])