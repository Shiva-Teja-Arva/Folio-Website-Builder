# Folio Website Builder

[Open Folio](https://folio-website-builder.onrender.com) · [Visit Apex Hospital](https://folio-website-builder.onrender.com/site/apex-hospital) · [API documentation](https://folio-website-builder.onrender.com/docs)

Folio lets a business owner build and publish a website without writing code. One account can manage multiple sites, update published content and review visitor enquiries. The public link stays the same when the owner edits a site.

The first visit may take a little longer while Render starts the service.

## Try the live demo

Choose **Log in** and use the shared reviewer account.

| Email | Password |
| --- | --- |
| `demo.folio@example.com` | `FolioDemo@2026` |

This account is public. Use fictional details and sample images only. Create a new site for your test and leave existing examples intact.

1. Choose **Create website**, select **Hospital** and enter a name, contact details and address. Check the Google Maps preview.
2. Add sample departments, doctors and photos. Preview the four designs and choose a plan.
3. Select **Pay & publish** in test checkout. No money is charged and no card is required.
4. Open the generated `/site/{slug}` link in another tab. Edit a detail in the dashboard, save and refresh the public tab to see the change.

## Designs and publishing

Hospital, Restaurant, IT & Software and Real Estate each have four designs, giving 16 industry and plan combinations.

| Basic | Standard | Professional | Premium |
| --- | --- | --- | --- |
| ₹999 | ₹1,999 | ₹2,999 | ₹3,999 |

Each industry uses its own layouts, typography and content. For example, a hospital can show departments and doctor search, while a restaurant can display dishes and catering options. Publishing generates a unique URL even when two businesses have the same name. Unpublished profiles stay private.

## Architecture

FastAPI serves both the React production build and the API from one Render web service. SQLAlchemy connects to PostgreSQL on Neon. Cloudinary hosts uploaded images, and the website profiles store their URLs.

| Path | Purpose |
| --- | --- |
| `frontend/src/pages/` | Account, dashboard, editor, design selection and checkout |
| `frontend/src/templates/` | Industry layouts and shared components |
| `backend/routes/` and `backend/services/` | API endpoints and business logic |
| `backend/models/`, `backend/schemas/` and `backend/database/` | Database models, input validation and schema upgrades |
| `main.py` and `seed.py` | Application entry point and database setup |
| `tests/` | API, data migration and browser checks |

A user can own multiple business profiles. Each profile can receive many enquiries and has an associated order when purchased. The catalogue stores four price tiers in `templates` and four industry configurations in `industry_themes`.

## Run locally

Use Python 3.12, Node.js 24, npm and Git. Prepare a separate PostgreSQL development database and a Cloudinary account. Run these commands in Windows PowerShell.

```powershell
git clone https://github.com/Shiva-Teja-Arva/Folio-Website-Builder.git
cd Folio-Website-Builder
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm ci
npm run build
Copy-Item .env.example .env
```

Fill in the three settings in the root `.env` file. Keep it out of Git.

| Variable | Value |
| --- | --- |
| `DATABASE_URL` | PostgreSQL connection string from Neon, including the SSL settings |
| `CLOUDINARY_URL` | Cloudinary URL in the form `cloudinary://API_KEY:API_SECRET@CLOUD_NAME` |
| `JWT_SECRET` | A long, randomly generated private signing key unique to this environment |

Confirm the database target before continuing. Seeding and server startup create or upgrade the schema. Back up an existing database first.

```powershell
.\.venv\Scripts\python.exe seed.py
.\.venv\Scripts\python.exe check_connections.py
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

Open [local Folio](http://127.0.0.1:8000) or [local API docs](http://127.0.0.1:8000/docs). Register a new account on a fresh database. Seeding creates the catalogue, while the shared login belongs to the live deployment. Rebuild with `npm run build` after frontend changes.

## Run tests

These checks use temporary databases. The browser suite also needs the frontend build and Chromium.

```powershell
.\.venv\Scripts\python.exe -m tests.test_api
.\.venv\Scripts\python.exe -m tests.test_content
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe -m tests.test_browser
```

## Team responsibilities


| Member | Area |
| ------ | ---- |
| Bhavani | Database models, orders and test checkout |
| Shiva | Authentication and account APIs |
| Gayathri | Business details form and editing |
| Krishnaveni | Dashboard and visitor enquiries |
| Jeevan | Templates, publishing, integration, validation, testing and deployment |
