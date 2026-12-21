# AI-Based Urban Heat Island Monitoring and Prediction System

Study area: Thalassery, Kerala. Built with Flask, MySQL, scikit-learn, Leaflet and OpenStreetMap.

## Setup (Windows)

1. Install Python **3.12.10** (not 3.13 or 3.14), MySQL Server 8, VS Code and Git.
2. Clone the repository, then in the project folder run:
   ```
   py -3.12 -m venv venv
   venv\Scripts\activate
   python -m pip install -r requirements.txt
   ```
   Use `python -m pip`. On some PCs `pip.exe` is blocked by Windows policy.
3. Copy `.env.example` to `.env`, then set your own SECRET_KEY and DB_PASSWORD.
   Generate a key with:
   ```
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
4. In the MySQL Command Line Client (as root), run:
   ```
   CREATE USER 'uhi_user'@'localhost' IDENTIFIED BY 'same_password_as_in_.env';
   source C:/full/path/to/urban_heat_island/database/schema.sql
   GRANT ALL PRIVILEGES ON uhi_db.* TO 'uhi_user'@'localhost';
   FLUSH PRIVILEGES;
   ```
5. Create the admin account, then start the app:
   ```
   python create_admin.py
   python app.py
   ```
6. Open http://127.0.0.1:5000/health and check that it shows `"status": "ok"`.

## Access rules

- **Public:** no login (heat map, alerts, safety tips, recommendations, trends).
- **Municipality:** login required. Accounts are created by the admin. Ward-level analysis and PDF reports.
- **Admin:** login required. Only the admin manages users, datasets and models.

## Notes

- `.env` and `venv/` are never committed. Each developer has a local database.
- Files in `sample_data/` are SYNTHETIC test data and must never be presented as real measurements.
- Progress: Phases 1-2 are done (setup, login, roles, user management, admin profile). Phase 3 (dataset management) is next.