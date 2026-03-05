# 🗓️ TechFest 2026 Schedule Scraper

This Python script extracts the event schedule from the [TechFest 2026 program](https://t3chfest.es/2026/programa) page and saves it as a structured CSV file.  
It is designed to make it easy to explore, filter, and sync the conference schedule into tools like **Notion**, **Google Sheets**, or **Excel**.

---

## 🚀 Features

- Scrapes talks and schedule blocks from the TechFest 2026 program page
- Extracts:
  - Day label (for example: `Jueves 12`, `Viernes 13`)
  - Start time
  - Track
  - Title
  - Speakers
  - Event type
  - Detail URL
- Saves everything in a clean `techfest_2026_schedule.csv`
- Supports UTF-8 content with accents and special characters
- Output is ready to import into **Notion**

---

## 🧩 Requirements

You will need Python 3.8+ and the project dependencies:

```bash
pip install -r requirements.txt
```

---

## ▶️ Usage

Run from the project folder:

```bash
python techfest2026.py
```

Optional arguments:

```bash
python techfest2026.py \
  --base-url https://t3chfest.es \
  --program-path /2026/programa \
  --output techfest_2026_schedule.csv
```

---

## 📄 Output

The script generates `techfest_2026_schedule.csv` with one row per talk/event.

Columns included:

- `day_label`
- `start_time`
- `track`
- `title`
- `speakers`
- `event_type`
- `detail_url`

---

## 🧠 Import into Notion

1. Open your database (or create a new one).
2. Use the CSV import/merge option.
3. Select `techfest_2026_schedule.csv`.
4. Sort by `day_label`, `start_time`, and `track`.

---

## 🙌 Acknowledgements

This project was vibecoded with GitHub Copilot (GPT-5.3-Codex) and of course, supervised by me to obtain the required data for the table.