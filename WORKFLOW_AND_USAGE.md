# FleetFlow — Workflow & How to Use

FleetFlow is a **Fleet & Logistics Management System**. You manage **vehicles**, **drivers**, **trips**, **maintenance**, and **expenses** from one place. This guide explains how the app works and how to use it.

---

## 1. What the project is

- **Frontend:** React + TypeScript + Vite (runs on **http://localhost:5173**).
- **Backend:** FastAPI (Python) with PostgreSQL (runs on **http://localhost:8000**).
- **Flow:** You log in → see a dashboard → manage vehicles, drivers, trips, maintenance, and expenses. Trips link vehicles and drivers; maintenance and expenses attach to vehicles (and optionally trips).

---

## 2. How to run the project

1. **Backend** (from project root):
   ```powershell
   Set-Location "d:\FinalProject\backend"
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
   - Ensure `.env` has a valid `DATABASE_URL` (PostgreSQL).
   - API docs: http://localhost:8000/docs

2. **Frontend** (in another terminal):
   ```powershell
   Set-Location "d:\FinalProject\frontend"
   npm run dev
   ```
   - App: http://localhost:5173  
   - Vite proxies `/api` to the backend, so no extra env is needed for dev.

3. **First-time login:** There are no default users. Create one via **POST /api/auth/register** (e.g. at http://localhost:8000/docs):
   ```json
   {
     "email": "admin@fleetflow.com",
     "password": "Admin123!",
     "full_name": "Admin User",
     "role": "admin"
   }
   ```
   Then log in at http://localhost:5173/login with that **email** and **password**.

---

## 3. High-level workflow (how the pieces fit)

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Login     │ ──► │  Dashboard  │ ──► │  Vehicles   │
│  /login     │     │  /          │     │  /vehicles  │
└─────────────┘     └──────┬──────┘     └──────┬──────┘
                           │                   │
                           │                   │  (add vehicles first)
                           ▼                   ▼
                    ┌─────────────┐     ┌─────────────┐
                    │   Drivers   │     │   Trips     │
                    │  /drivers   │     │  /trips     │
                    └──────┬──────┘     └──────┬──────┘
                           │                   │
                           └─────────┬─────────┘
                                     │  (trips need vehicle + driver)
                                     ▼
                    ┌─────────────────────────────────┐
                    │  Maintenance  │    Expenses     │
                    │  /maintenance │    /expenses    │
                    └───────────────┴─────────────────┘
                                     │
                                     ▼
                    ┌─────────────┐
                    │  Analytics  │
                    │  /analytics │
                    └─────────────┘
```

- **Auth:** Login stores a JWT and user in `localStorage`. All requests to the API send the token; 401 redirects to `/login`.
- **Data order:** Add **vehicles** and **drivers** first, then create **trips** (each trip picks one vehicle and one driver). **Maintenance** and **expenses** are tied to vehicles (and expenses can be linked to a trip).

---

## 4. Step-by-step: how to use the app

### Step 1 — Log in

- Open **http://localhost:5173** (or **http://localhost:5173/login**).
- Enter **email** and **password** of a user you created via the register API.
- Click **Sign in**. You are taken to the **Dashboard** (`/`).

---

### Step 2 — Dashboard (Command Center)

- **Path:** Sidebar → **Dashboard** or `/`.
- **What it does:** Shows KPIs and alerts:
  - Total/available vehicles, active/pending trips, total/available drivers, utilization.
  - In shop, completed today, maintenance alerts, license expiry alerts.
- **Use it for:** A quick overview before managing vehicles, drivers, or trips.

---

### Step 3 — Vehicles

- **Path:** Sidebar → **Vehicles** or `/vehicles`.
- **What you do:**
  - **Add vehicle:** “Add Vehicle” → fill name, license plate, type, max capacity (kg), odometer, region, optional purchase date/cost → Save.
  - **Edit:** Click edit on a row → change fields → Save.
  - **Status:** Change status (e.g. available, on_trip, in_shop, out_of_service).
  - **Delete:** Use delete (with confirmation).
- **Filters:** By status and vehicle type.
- **Why first:** Trips require a vehicle; only **available** vehicles appear when creating a trip.

---

### Step 4 — Drivers

- **Path:** Sidebar → **Drivers** or `/drivers`.
- **What you do:**
  - **Add driver:** Full name, license number, category, expiry date, phone, email, status.
  - **Edit / delete** as needed.
- **Why:** Trips require a driver; only drivers with valid license and suitable status (e.g. not on_trip/suspended) appear for dispatching.

---

### Step 5 — Trips (core workflow)

- **Path:** Sidebar → **Trips** or `/trips`.
- **Flow:**
  1. **Create trip:** “Create Trip” → choose **vehicle** (from available), **driver** (from available), origin, destination, cargo weight (must be ≤ vehicle capacity), optional cargo description and scheduled departure → Save.
  2. **Dispatch:** Trip is created as **draft**. Click **Dispatch** to set status to **dispatched** (vehicle/driver become “on trip”).
  3. **Complete:** When done, click **Complete** → enter **end odometer** → trip becomes **completed**; vehicle returns to available.
  4. **Cancel:** Use **Cancel** if the trip is not done (e.g. stays draft or dispatched).
- **Filters:** By trip status (draft, dispatched, in_progress, completed, cancelled).
- **Rule:** Cargo weight cannot exceed the selected vehicle’s `max_capacity_kg`.

---

### Step 6 — Maintenance

- **Path:** Sidebar → **Maintenance** or `/maintenance`.
- **What you do:** Log maintenance for a **vehicle**: service type, description, cost, service date, odometer at service, performed by, next service date.
- **Use it for:** Keeping a history per vehicle; dashboard “Maintenance Alerts” can use this data.

---

### Step 7 — Expenses

- **Path:** Sidebar → **Expenses** or `/expenses`.
- **What you do:** Add expenses linked to a **vehicle**, and optionally to a **trip**: expense type, amount, date, optional fuel liters, odometer, notes.
- **Use it for:** Cost tracking per vehicle and per trip.

---

### Step 8 — Analytics

- **Path:** Sidebar → **Analytics** or `/analytics`.
- **What it does:** Charts and summaries (e.g. utilization, costs, trips over time) using the same data you entered in vehicles, trips, maintenance, and expenses.

---

## 5. Request flow (technical)

1. **Frontend** (React): User action (e.g. “Create Trip”) → hook (e.g. `useCreateTrip`) → `api.post('/trips', data)` with `Authorization: Bearer <token>`.
2. **Vite dev server:** Proxies ` /api` to `http://localhost:8000`, so the request hits the backend as e.g. `POST http://localhost:8000/api/trips`.
3. **Backend (FastAPI):** Validates JWT, runs route (e.g. create trip), uses **asyncpg** to read/write **PostgreSQL**.
4. **Response** back to frontend → React Query updates cache → UI updates.

---

## 6. Quick reference

| Goal              | Where              | Action                                              |
|------------------|--------------------|-----------------------------------------------------|
| Log in           | `/login`           | Email + password (create user via API first).       |
| Overview         | Dashboard `/`      | View KPIs and alerts.                               |
| Add trucks       | Vehicles `/vehicles` | Add Vehicle → fill form.                          |
| Add drivers      | Drivers `/drivers` | Add driver → fill form.                             |
| Plan a delivery  | Trips `/trips`     | Create Trip → pick vehicle + driver → Dispatch.     |
| Finish delivery  | Trips `/trips`     | Complete → enter end odometer.                      |
| Log repairs      | Maintenance `/maintenance` | Add log for a vehicle.                      |
| Log costs        | Expenses `/expenses` | Add expense for vehicle (and optional trip).     |
| View trends      | Analytics `/analytics` | Charts and summaries.                           |
| Log out          | Header             | Use logout (clears token and user).                 |

---

## 7. Typical “first use” sequence

1. Create a user via **POST /api/auth/register** (e.g. at http://localhost:8000/docs).
2. Log in at **http://localhost:5173/login**.
3. Add at least one **vehicle** (e.g. status “available”).
4. Add at least one **driver** (valid license, status e.g. “off_duty”).
5. Create a **trip** (select that vehicle and driver, set origin/destination/cargo).
6. **Dispatch** the trip, then **Complete** it with end odometer.
7. Optionally add **maintenance** or **expenses** for that vehicle and open **Analytics** to see the impact.

That’s the full workflow and how to use FleetFlow end to end.
