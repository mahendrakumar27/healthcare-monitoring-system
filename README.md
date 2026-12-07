# Satara District Healthcare Portal (Student PBL Prototype)

A Flask + SQLite prototype with a public directory of government healthcare facilities and a separate officials dashboard.

## Features
- Public homepage with search by facility/taluka and filter by facility type.
- 80+ PHC names and talukas seeded from the Zilla Parishad Satara PHC directory, plus a small number of government hospital entries.
- Facility details page with sample bed counts, services, departments, doctor names/specializations, opening hours, emergency status, medicine status, and map search link.
- Doctors' phone numbers are not displayed.
- Modern officials dashboard with facility totals, bed capacity, available/occupied bed summaries, and PHC counts.
- Search and filter facility records by name, taluka, and facility type.
- Admin controls for total/available beds and per-facility aggregate demo stock counts.
- Dedicated medicine inventory page to add, update, and delete named medicine stock entries with individual low-stock thresholds.
- Configurable low-bed warning threshold and simulated bed/medicine stock alerts, including sample low-stock examples.
- Recent admin activity log for facility, stock, and threshold changes.
- Existing facility add/edit/delete tools retained.
- SQLite database created automatically as `healthcare.db`.

## Important data note
The PHC names and talukas are based on the official directory: https://www.zpsatara.gov.in/en/satara-district-primary-health-centers-phcs-list/

The added hospital entries and all resource details (beds, staff, medicines, hours, doctors, departments and services) are demonstration/sample data unless independently verified. Doctor names are deliberately labelled `Sample Doctor`; do not use this prototype to make real care decisions or present sample information as verified.

## Run on Windows
1. Install Python 3.10 or newer.
2. Extract the ZIP folder.
3. Open Command Prompt/Terminal inside the extracted folder.
4. Create a virtual environment:
   ```bat
   py -m venv .venv
   .venv\Scripts\activate
   ```
5. Install requirements:
   ```bat
   pip install -r requirements.txt
   ```
6. Run the app:
   ```bat
   python app.py
   ```
7. Open http://127.0.0.1:5000 in your browser.

## Officials dashboard configuration
For local classroom testing, the application currently has fallback demo credentials configured in `app.py`. Do not rely on those fallback values for a public deployment. Set strong, unique environment variables `SECRET_KEY`, `ADMIN_USERNAME`, and `ADMIN_PASSWORD` in the hosting service before deployment, use HTTPS, and run behind a production WSGI server. Never commit real credentials to this repository.

The admin dashboard's alerts are threshold-based demonstrations using manually maintained sample values. They are not connected to hospital inventory systems and must not be interpreted as live operational alerts.

## Database update note
Existing SQLite databases are upgraded automatically at startup with medicine alert thresholds, named medicine inventory, dashboard settings, and admin activity-log tables. Existing facility records are preserved.

## Reset the sample database
Stop the app, delete `healthcare.db`, and run `python app.py` again. The database and sample rows will be recreated automatically.
