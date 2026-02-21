# FleetFlow — Step-by-step setup (from zero)

This guide is for **running FleetFlow locally** on your machine.  
Follow the steps in order. Do not skip steps.

---

## 0. Prerequisites (do this only once)

- **PostgreSQL**
  - Installed and running on your system.
  - Default port is usually `5432`.
  - Create a database, for example: `fleetflow`.
- **Python 3** (e.g. 3.11+).
- **Node.js** (e.g. 18+).

> If you already have these installed and a database created, you can go directly to **Step 1**.

---

## Step 1 — Backend environment (Python)

1. Open a new **PowerShell** terminal.
2. Go to the backend folder:
   ```powershell
   Set-Location "d:\FinalProject\backend"
   ```
3. (Recommended) Create and activate a virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
4. Install Python dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
5. Check the `.env` file in the `backend` folder:
   - Find the `DATABASE_URL` line.
   - Make sure it matches your PostgreSQL user, password, host, port, and database.
   - Example:
     ```text
     DATABASE_URL=postgresql://postgres:MyPassword@localhost:5432/fleetflow
     ```

If all of this works without errors, go to **Step 2**.

---

## Step 2 — Start the backend server

You should still be in the **same PowerShell window** as Step 1, inside `d:\FinalProject\backend`.

1. Run the FastAPI server:
   ```powershell
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
2. Wait until you see something like:
   ```text
   Uvicorn running on http://0.0.0.0:8000
   ```
3. In your browser, open:
   - `http://localhost:8000/docs`
4. You should see the automatic API documentation (Swagger UI).

> Leave this terminal **running**. Do not close it while you use the app.

If this works, go to **Step 3**.

---

## Step 3 — Frontend environment (Node + npm)

1. Open a **second** PowerShell terminal.
2. Go to the frontend folder:
   ```powershell
   Set-Location "d:\FinalProject\frontend"
   ```
3. Install Node dependencies:
   ```powershell
   npm install
   ```
   - This may take some time the first time. Wait for it to finish.

If `npm install` finishes without errors, go to **Step 4**.

---

## Step 4 — Start the frontend dev server

In the **same** PowerShell window as Step 3 (inside `d:\FinalProject\frontend`):

1. Start Vite dev server:
   ```powershell
   npm run dev
   ```
2. Wait until you see something like:
   ```text
   Local:   http://localhost:5173/
   ```
3. In your browser, open:
   - `http://localhost:5173`
4. You should see the FleetFlow **login page**.

> Leave this terminal **running** as well.

If you see the login page, go to **Step 5**.

---

## Step 5 — Create your first user (via API docs)

Now you have both:
- Backend running on `http://localhost:8000`
- Frontend running on `http://localhost:5173`

To log in, you must first create a user.

1. In your browser, go to:
   - `http://localhost:8000/docs`
2. In the list of endpoints, find:
   - `POST /api/auth/register`
3. Click it, then click **Try it out**.
4. In the request body, use this example (you can change email / password if you want):
   ```json
   {
     "email": "admin@fleetflow.com",
     "password": "Admin123!",
     "full_name": "Admin User",
     "role": "fleet_manager"
   }
   ```
   - **Important:**  
     `role` must be one of:
     - `fleet_manager`
     - `dispatcher`
     - `safety_officer`
     - `financial_analyst`
5. Click **Execute**.
6. Look at the response:
   - If you get a success (200/201) with user data, the user is created.
   - If you see a **422** with a message about role, check that `role` is exactly one of the allowed values above.

If the user is created, go to **Step 6**.

---

## Step 6 — Log in to FleetFlow

1. In your browser, go to:
   - `http://localhost:5173` (or `http://localhost:5173/login`)
2. Enter:
   - **Email:** `admin@fleetflow.com` (or whatever you used in Step 5).
   - **Password:** `Admin123!` (or whatever you used in Step 5).
3. Click **Sign in**.
4. You should be redirected to the **Dashboard** (`/`).

If you can log in and see the dashboard, go to **Step 7**.

---

## Step 7 — Using the app (recommended order)

Now the app is running and you are logged in. This is the suggested order to try the features:

1. **Vehicles**
   - Go to `/vehicles`.
   - Add at least one vehicle (for example, a truck with status `available`).
2. **Drivers**
   - Go to `/drivers`.
   - Add at least one driver (valid license, status such as `off_duty`).
3. **Trips**
   - Go to `/trips`.
   - Create a trip using the vehicle and driver you just created.
   - Then **Dispatch** and later **Complete** the trip with the end odometer.
4. **Maintenance**
   - Go to `/maintenance`.
   - Log a maintenance record for your vehicle (e.g. oil change).
5. **Expenses**
   - Go to `/expenses`.
   - Add an expense for your vehicle (and optionally connect it to the trip).
6. **Analytics**
   - Go to `/analytics`.
   - View charts and summaries that use your data.

---

## Quick command reference

**Backend**

- Go to backend:
  ```powershell
  Set-Location "d:\FinalProject\backend"
  ```
- Create + activate venv:
  ```powershell
  python -m venv venv
  .\venv\Scripts\Activate.ps1
  ```
- Install dependencies:
  ```powershell
  pip install -r requirements.txt
  ```
- Start backend:
  ```powershell
  python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
  ```

**Frontend**

- Go to frontend:
  ```powershell
  Set-Location "d:\FinalProject\frontend"
  ```
- Install dependencies:
  ```powershell
  npm install
  ```
- Start frontend:
  ```powershell
  npm run dev
  ```

---

## If something goes wrong

- **Backend will not start**
  - Check PostgreSQL is running.
  - Check `DATABASE_URL` in `backend\.env` (user, password, host, port, database).
  - Make sure port `8000` is not in use by another process.

- **Frontend will not start**
  - Run `npm install` again.
  - Make sure port `5173` is not in use.

- **Cannot log in**
  - Ensure you created a user in **Step 5** using `POST /api/auth/register`.
  - Check that you are using the correct email and password.

- **Lots of 401 errors in the app**
  - Your token may be missing or expired.
  - Log out (if possible) and log in again at `http://localhost:5173/login`.

For more background on how the app works and what each screen does, see `WORKFLOW_AND_USAGE.md`.

# FleetFlow — Step-by-step guide (start from zero)

Follow these steps in order. Do one step, check it works, then move to the next.

---

## Prerequisites (do once)

- **PostgreSQL** installed and running (default port 5432).
- **Python 3** (e.g. 3.11+) and **Node.js** (e.g. 18+) installed.
- **Database:** Create a database named `fleetflow` (or match the name in `.env`).

---

## Step 1 — Backend environment

1. Open a terminal.
2. Go to the backend folder:
   ```powershell
   Set-Location "d:\FinalProject\backend"
   ```
3. Create a virtual environment (optional but recommended):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
4. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
5. Check `.env` in `backend` folder:
   - `DATABASE_URL` must point to your PostgreSQL (user, password, host, port, database name).
   - Example: `postgresql://postgres:YourPassword@localhost:5432/fleetflow`

---

## Step 2 — Start the backend

1. In the same terminal (still in `d:\FinalProject\backend`):
   ```powershell
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
2. You should see: `Uvicorn running on http://0.0.0.0:8000`.
3. Open **http://localhost:8000/docs** in a browser — you should see the API docs.
4. Leave this terminal running.

---

## Step 3 — Frontend environment

1. Open a **new** terminal.
2. Go to the frontend folder:
   ```powershell
   Set-Location "d:\FinalProject\frontend"
   ```
3. Install dependencies:
   ```powershell
   npm install
   ```

---

## Step 4 — Start the frontend

1. In the frontend terminal (still in `d:\FinalProject\frontend`):
   ```powershell
   npm run dev
   ```
2. You should see something like: `Local: http://localhost:5173/`.
3. Open **http://localhost:5173** in a browser — you should see the FleetFlow login page.
4. Leave this terminal running.

---

## Step 5 — Create your first user

1. Go to **http://localhost:8000/docs** (backend API docs).
2. Find **POST /api/auth/register**.
3. Click **Try it out**.
4. Use this body (or change email/password as you like). Role must be one of: `fleet_manager`, `dispatcher`, `safety_officer`, `financial_analyst`.
   ```json
   {
     "email": "admin@fleetflow.com",
     "password": "Admin123!",
     "full_name": "Admin User",
     "role": "fleet_manager"
   }
   ```
5. Click **Execute**. You should get a **201** or success response.

---

## Step 6 — Log in to the app

1. Go to **http://localhost:5173** (or **http://localhost:5173/login**).
2. Enter:
   - **Email:** `admin@fleetflow.com` (or the email you used in Step 5).
   - **Password:** `Admin123!` (or the password you used).
3. Click **Sign in**. You should land on the **Dashboard**.

---

## Step 7 — Use the app (recommended order)

1. **Vehicles** — Add at least one vehicle (e.g. status: available).
2. **Drivers** — Add at least one driver (e.g. valid license, status: off_duty).
3. **Trips** — Create a trip (choose that vehicle and driver), then **Dispatch**, then **Complete** with end odometer.
4. **Maintenance** — Optionally log maintenance for a vehicle.
5. **Expenses** — Optionally add expenses for a vehicle (and optionally link to a trip).
6. **Analytics** — View charts and summaries.

---

## Quick reference

| Step | What to do |
|------|------------|
| 1 | Backend: `cd backend`, venv, `pip install -r requirements.txt`, check `.env` |
| 2 | Backend: `python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000` |
| 3 | Frontend: `cd frontend`, `npm install` |
| 4 | Frontend: `npm run dev` |
| 5 | Create user at http://localhost:8000/docs → POST /api/auth/register |
| 6 | Log in at http://localhost:5173/login |
| 7 | Use app: Vehicles → Drivers → Trips → Maintenance / Expenses → Analytics |

---

## If something fails

- **Backend won’t start:** Check PostgreSQL is running and `DATABASE_URL` in `.env` is correct. Ensure port 8000 is free.
- **Frontend won’t start:** Run `npm install` again; ensure port 5173 is free.
- **Can’t log in:** Make sure you created a user with POST /api/auth/register first (Step 5).
- **401 on API:** You’re not logged in or the token expired — log in again at http://localhost:5173/login.

For more detail on features and workflow, see **WORKFLOW_AND_USAGE.md**.
