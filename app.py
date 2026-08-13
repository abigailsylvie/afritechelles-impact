import os
from datetime import datetime
from functools import wraps

from flask import (
    Flask, request, render_template, send_file,
    send_from_directory, redirect, url_for, session
)
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

from pipeline.ingest import fetch_all
from pipeline.clean import clean_batch, validate_record
from pipeline.models import init_db
from pipeline.storage import (
    save, save_import_log, get_summary,
    get_city_breakdown, get_last_import_time
)
from pipeline.report import generate_report

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-change-this")

ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")
UPLOAD_FOLDER = "data/raw"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

init_db()


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["logged_in"] = True
            return redirect(url_for("upload"))
        error = "Incorrect password."
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.pop("logged_in", None)
    return redirect(url_for("login"))


@app.route("/", methods=["GET", "POST"])
@login_required
def upload():
    if request.method == "POST":
        file = request.files.get("csv_file")
        if not file or file.filename == "":
            return render_template("upload.html", error="No file selected.")

        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)

        raw_records = fetch_all([filepath])
        clean_records, rejected_records = clean_batch(raw_records)

        save(clean_records)
        save_import_log(
            source=filename,
            rows_in=len(raw_records),
            rows_clean=len(clean_records),
            rows_rejected=len(rejected_records),
        )
        generate_report(rejected_records)

        return redirect(url_for("dashboard"))

    return render_template("upload.html")


@app.route("/add", methods=["GET", "POST"])
@login_required
def add_record():
    if request.method == "POST":
        record = {
            "Nom complet": request.form.get("name"),
            "Numéro WhatsApp": request.form.get("phone"),
            "Adresse email": request.form.get("email"),
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Ville": request.form.get("city"),
            "Niveau d'études": request.form.get("education_level"),
            "Domaine d'intérêt": request.form.get("field_of_interest"),
            "Tu es...": request.form.get("status"),
        }

        is_valid, result = validate_record(record)

        if is_valid:
            save([result])
            save_import_log(
                source="manual entry",
                rows_in=1,
                rows_clean=1,
                rows_rejected=0,
            )
            return redirect(url_for("dashboard"))
        else:
            return render_template("add.html", errors=result)

    return render_template("add.html", errors=None)


@app.route("/dashboard")
def dashboard():
    summary = get_summary()
    total = sum(count for _, count in summary)
    last_updated = get_last_import_time()
    return render_template(
        "dashboard.html", summary=summary, total=total, last_updated=last_updated
    )


@app.route("/about")
def about():
    city_data = get_city_breakdown()
    return render_template("about.html", city_data=city_data)


@app.route("/chart.png")
def chart_image():
    return send_from_directory(".", "chart.png")


@app.route("/download/report")
def download_report():
    return send_file("report.pdf", as_attachment=True)


@app.route("/download/rejected")
def download_rejected():
    return send_file("rejected.csv", as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)