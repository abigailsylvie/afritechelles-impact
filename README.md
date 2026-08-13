# AfriTechElles Data Pipeline

A small tool I built to help AfriTechElles (a Cameroon-based NGO supporting women
and girls in tech) make sense of their community sign-up data. Their member
information comes in through Google Forms and ends up as messy CSV exports, 
inconsistent phone numbers, missing fields, no easy way to see who's actually
in the community at a glance. This project cleans that data, stores it, and
generates a report someone can actually read without a spreadsheet background.

## What it does

- Takes a CSV export of form responses (the real field names are in French 
  Nom complet, Numéro WhatsApp, Adresse email, etc.)
  
- Validates and cleans each row: normalizes phone numbers, fixes name casing,
  parses inconsistent date formats, checks email format
  
- Anything that fails validation gets set aside (not silently dropped) with a
  reason, so someone can go back and fix it manually
- Stores the clean data in a local SQLite database
- Generates a PDF summary report with a chart, plus lets you view the same
  summary on a small dashboard page
- Has a basic form to add a member manually, in case someone signs up outside
  the Google Form
- Has a simple password login for the upload/add pages, since they modify data

## Why I built it this way

I originally planned this as a script you'd run from the command line, but
switched to a small Flask app once I realized the actual users (Afritechelles'
team) aren't developers, they need something they can open in a browser, not
run `python main.py` in a terminal.

I went with a PDF for the report instead of an Excel file on purpose. My first
instinct was Excel since it's more "data-y," but the actual goal is for someone
without a data background to open it and understand the numbers in a few
seconds. A PDF is read-only, so there's nothing to accidentally break by
editing a cell, and it can lead with the important number instead of a wall of
rows.

The "rejected records" idea came from thinking about what happens to bad data
if you don't do anything special with it,  either it gets included in the
report (which makes the numbers wrong) or it gets silently dropped (which
means someone loses a submission without knowing). Neither felt right, so
invalid rows get logged with a reason instead, and saved to a separate CSV.

## Project structure

```
ngo-data-pipeline/
├── app.py                  # Flask app (routes, auth, everything user-facing)
├── main.py                 # CLI entry point, runs the pipeline without a browser
├── requirements.txt
├── .env.example
├── pipeline/
│   ├── ingest.py            # reads the CSV
│   ├── clean.py              # validation + normalization rules
│   ├── models.py              # SQLite schema
│   ├── storage.py              # DB read/write
│   ├── report.py                # PDF + chart generation
│   └── notify.py                  # Slack webhook alert if the pipeline fails
├── templates/               # HTML pages (upload, dashboard, about, add, login)
├── static/                  # logo
└── data/raw/                # where uploaded CSVs land
```

## Running it

1. Clone the repo and set up a virtual environment
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set your own `ADMIN_PASSWORD` and
   `SECRET_KEY`
4. `python app.py`
5. Open `http://127.0.0.1:5000`, log in, and upload a CSV to try it out

If you'd rather run the pipeline without the web interface:
```
python main.py
```

## Known limitations / what I'd improve with more time

- Phone number validation is fairly loose right now (accepts 8-12 digits) to
  account for different country formats, it's not doing real WhatsApp number
  verification, just a sanity check.
- Name normalization uses `.title()`, which doesn't handle names like
  "McDonald" or hyphenated names perfectly.
- The chart on the dashboard only breaks members down by status,  a
  breakdown by city or by field of interest would be a natural next addition
  (I do have the query for city breakdown written, it's just not on the
  dashboard yet, only on the About page).
- No automated tests right now, I tested manually as I built each piece,
  which worked for a project this size, but I'd add tests back for the
  cleaning functions if this grew further.
- Right now it's single-user with one shared password, real user accounts
  would make sense if more than one person on the team needs access.

## What I learned

Mainly that "clean the data" is never really the hard part,  deciding *how*
to handle the data that doesn't fit (reject it? fix it automatically? flag
it?) is where most of the actual thinking happens. I also had to rebuild
parts of this more than once as I got access to the real form data, since the
real column names and formats were different from what I'd assumed while
building the first version — which was a good reminder to get real data
early instead of designing around guesses.
