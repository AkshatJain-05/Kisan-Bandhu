# Kisan Bandhu | Android development project

Open the extracted KB folder in VS Code. Use two terminals, both starting in KB. Keep both running. The mobile app calls FastAPI. Only the server connects to the database.

## First run on Ubuntu

Use Python 3.11 or 3.12 with venv, Node.js 24 with npm and an Android phone with Expo Go compatible with SDK 58. Use a private Wi-Fi network shared by your laptop and phone. Use invented test details only. The development server uses HTTP and prints OTPs.

### Terminal 1 • API with disposable data

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
DEMO_HOST=0.0.0.0 python -u demo.py
```

On Windows PowerShell replace python3 with py, activate with .\.venv\Scripts\Activate.ps1 and replace the last command with these two lines.

```powershell
$env:DEMO_HOST="0.0.0.0"
python -u demo.py
```

Wait for Uvicorn. Visit http://127.0.0.1:8000/health on your laptop. Check for healthy. The demo uses practice.db and in-memory OTP storage, regardless of your .env. It creates tomorrow's slots and a test officer. A restart resets OTPs and sessions. Practice bookings persist locally.

### Terminal 2 • app

```bash
cd mobile
npm ci
npx expo start --lan
```

Scan the QR with Expo Go. If Expo Go reports an SDK mismatch use an Android client for SDK 58 from https://expo.dev/go. This project uses React Native styles and the farmer artwork in the deck. No separate Tailwind setup is needed.

1. Choose Register, enter a test name and 9000000002. Enter only ten digits. The app adds +91.
2. Get OTP. Read the six digits in terminal 1. No text message will arrive. Codes expire after five minutes. Wait 60 seconds between requests. Use Sign in for returning users.
3. Tap Search centres with Rajgarh and WHEAT. These are the only district and crop in the workbook. Filter by village or society. View slots, confirm a time and check My bookings. Cancel there if needed. Times are in IST.
4. Sign out from Profile. Sign in with 9000000001 for the demo officer. Choose a centre and create a future slot. Switch back to the farmer to see it. Hindi changes the interface. Database names and server errors can remain in English.

If the phone cannot connect, run hostname -I on Ubuntu or ipconfig on Windows. Find your laptop Wi-Fi IPv4 address. On your phone visit http://YOUR_IP:8000/health. If unreachable check private network permissions, guest Wi-Fi isolation and port 8000. Do not expose the API to the internet. If health works but the app cannot connect, create mobile/.env with the following line using the actual IP, then restart Expo with npx expo start --lan --clear.

```
EXPO_PUBLIC_API_URL=http://192.168.1.20:8000
```

Use http://10.0.2.2:8000 for the standard Android emulator. Never put database credentials or signing keys in mobile/.env.

## Connect MySQL and Redis

Stop demo.py first. Use a fresh test schema or a backed-up development copy. The app creates missing tables but does not migrate older tables. Use the bundled backend because the mobile booking history uses a new route. No changes to GitHub are required.

1. Start MySQL and Redis (localhost port 6379). In MySQL run CREATE DATABASE kisan_mobile_test CHARACTER SET utf8mb4; and give your development account access to that schema.
2. Copy backend/.env.example to backend/.env. Set DATABASE_URL with the correct account, URL-encoded password and database. Generate SECRET_KEY with the command below and paste the output into the backend file only.
3. From backend with the virtual environment active run these commands in order, completing the .env before the second command.

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
python -c "from app.main import app; from app.services.redis_client import redis_client; print(redis_client.ping())"
python seed_centers.py
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Skip seeding if already populated. Check the output for True and successful seeding. Restart the mobile app. Register a test farmer. To make slots on a fresh test schema, register a separate test officer account, then have the database administrator set that account's users.role to OFFICER in the test schema. Sign in again. Demo accounts and slots are never copied to MySQL. Production needs HTTPS, actual SMS delivery without OTP logging, shared rate limiting appropriate for deployment, access review and concurrency testing.

## What changed and what was checked

Compared main (base auth), feature-authentication (OTP) and feature-procurement-centers (OTP plus farmer and officer permissions, centres, slots, bookings). The last branch is the base. The package trims unrelated Python dependencies, adds GET /bookings/visits for the signed-in farmer with nested centre and slot records, adds MySQL row locks and blocks creation, booking and cancellation after start time. All original booking routes remain. Signing in uses /auth/login or /auth/register then /verify and /auth/me. The JWT is stored in Expo SecureStore. See mobile/api.mjs for requests and http://127.0.0.1:8000/docs for the API.

Android bundle export passed. Physical-device, MySQL and real Redis tests remain. No APK is included. The deck's live queue, payments, quality checks, voice, crop registration and automatic reallocation have no matching server flows here.

To repeat the API test, start a fresh isolated demo in backend with python -u demo.py > practice.log 2>&1 and run node smoke.mjs ../backend/practice.log in mobile. This reads only the local demo OTP log and writes test records. Stop the demo after testing and remove its temporary log. To check compilation use npx expo export --platform android in mobile.
