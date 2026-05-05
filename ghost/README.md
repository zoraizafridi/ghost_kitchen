# Ghost Kitchen (Streamlit + MySQL)

## Quick start (create DB → schema → seed → migrations → app)

1. **Create database** (MySQL 8+):

   ```sql
   CREATE DATABASE ghost_kitchen CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

2. **Base schema** (from repo root):

   ```bash
   mysql -h 127.0.0.1 -P 3306 -u root -p ghost_kitchen < database/schema.sql
   ```

3. **Optional SQL assets** (triggers, functions, etc., if you use them in your environment):

   ```bash
   mysql -h 127.0.0.1 -P 3306 -u root -p ghost_kitchen < database/triggers.sql
   ```

4. **Seed demo data**:

   ```bash
   mysql -h 127.0.0.1 -P 3306 -u root -p ghost_kitchen < database/seed.sql
   ```

5. **Apply tracked migrations** (revenue ledger, observability tables, indexes, reporting views):

   ```bash
   copy .env.example .env
   # Edit .env with DB_HOST, DB_USER, DB_PASS, DB_NAME

   python scripts/apply_migrations.py
   ```

6. **Install Python dependencies** (minimal set used by the project):

   ```bash
   pip install streamlit pandas sqlalchemy pymysql python-dotenv streamlit-autorefresh plotly
   ```

7. **Run the app**:

   ```bash
   streamlit run app.py
   ```

### Course submission extras

- **Design / rubric map**: `docs/TECHNICAL_APPENDIX.md`
- **Query + index notes**: `database/queries.md`
- **DB backup helper**: `python scripts/backup_database.py`

### Integration tests (optional)

```bash
set RUN_DB_INTEGRATION_TESTS=1
python -m unittest tests.integration.test_db_sandbox
```

### Submission readiness check (recommended)

```bash
python scripts/verify_submission_readiness.py
```
