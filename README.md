# Placement Portal V2

A comprehensive campus placement management system built with Flask API and Vue.js frontend. Enables institutes to manage recruitment activities involving companies and students efficiently.

## What's New in V2 (vs V**Terminal 2 - Backend:**
```bash
cd placement-portal-v2/backend
source ../venv/bin/activate
python app.py
```
You'll see:
```
✓ Admin created: admin@placement.edu / admin123
* Running on http://127.0.0.1:5000
```

**Terminal 3 - Frontend:**
```bash
cd placement-portal-v2/frontend
npm run dev
```1 | V2 |
|---------|----|----|
| Frontend | Jinja2 (Server-rendered) | Vue.js SPA (Client-rendered) |
| Backend | Flask Monolithic | Flask REST API |
| Caching | None | Redis |
| Background Jobs | None | Celery |
| Architecture | Traditional MVC | API + SPA |

### What is SPA (Single Page Application)?

**SPA** = Single Page Application

In **V1 (Traditional):**
- Every click loads a NEW page from server
- Server renders HTML → sends to browser
- Page refreshes on every action
- Slower user experience

In **V2 (SPA with Vue.js):**
- ONE page loads initially
- JavaScript handles all navigation
- Only DATA is fetched from API (JSON)
- Page NEVER refreshes - feels like a mobile app
- Faster, smoother user experience

```
V1 Flow: Click → Server renders HTML → Full page reload
V2 Flow: Click → API returns JSON → Vue updates only changed parts
```

---

## Features

### Role-Based Access

| Role | Capabilities |
|------|--------------|
| **Admin** | Approve companies & drives, manage users, view reports, blacklist users, search |
| **Company** | Register, create placement drives, view applications, shortlist & select candidates |
| **Student** | Register, browse drives, apply, track applications, upload resume, view history |

### Core Functionality

- ✅ JWT-based authentication with role-based access control
- ✅ Company registration with admin approval workflow
- ✅ Placement drive creation and approval system
- ✅ Student application management with status tracking
- ✅ Resume upload and profile management
- ✅ Eligibility validation (CGPA, branch)
- ✅ Duplicate application prevention
- ✅ Search functionality across users and drives
- ✅ Redis caching for performance optimization

### Background Jobs (Celery) - NEW in V2

- **Daily Reminders** - Notifies students about upcoming application deadlines (9 AM daily)
- **Monthly Reports** - Generates HTML placement activity reports for admin (1st of month)
- **CSV Export** - Async export of application history for students

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Flask 3.0, Flask-SQLAlchemy, Flask-JWT-Extended |
| Frontend | Vue.js 3, Vue Router, Pinia, Vite |
| Database | SQLite |
| Caching | Redis |
| Jobs | Celery with Redis broker |
| Styling | Bootstrap 5, Bootstrap Icons |

---

## Project Structure

```
placement-portal-v2/
├── backend/
│   ├── api/
│   │   ├── admin.py       # Admin endpoints
│   │   ├── auth.py        # Authentication
│   │   ├── company.py     # Company endpoints
│   │   ├── drives.py      # Public drives API
│   │   └── student.py     # Student endpoints
│   ├── jobs/
│   │   ├── exports.py     # CSV export jobs
│   │   └── scheduled.py   # Daily/monthly jobs
│   ├── app.py             # Flask application factory
│   ├── celery_config.py   # Celery configuration
│   ├── extensions.py      # Flask extensions
│   └── models.py          # SQLAlchemy models
├── frontend/
│   ├── src/
│   │   ├── components/    # Reusable Vue components
│   │   ├── router/        # Vue Router configuration
│   │   ├── services/      # API service (Axios)
│   │   ├── stores/        # Pinia stores
│   │   └── views/         # Page components
│   ├── package.json
│   └── vite.config.js
├── instance/              # SQLite database
├── uploads/               # Resume uploads
├── requirements.txt       # Python dependencies
└── run.sh                 # Quick start script
```

---

## Prerequisites (Install on Fresh Device)

### 1. System Dependencies

**Ubuntu/Debian:**
```bash
# Update package list
sudo apt update

# Install Python 3.10+
sudo apt install -y python3 python3-pip python3-venv

# Install Node.js 18+
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# Install Redis Server (MANDATORY)
sudo apt install -y redis-server

# Start Redis and enable on boot
sudo systemctl start redis-server
sudo systemctl enable redis-server

# Verify Redis is running
redis-cli ping
# Should return: PONG
```

**macOS:**
```bash
# Install Homebrew if not installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install dependencies
brew install python@3.11 node redis

# Start Redis
brew services start redis

# Verify Redis
redis-cli ping
# Should return: PONG
```

### 2. Verify Installation

```bash
python3 --version    # Should be 3.10+
node --version       # Should be 18+
npm --version        # Should be 9+
redis-cli ping       # Should return PONG
```

---

## Installation

```bash
# Navigate to project
cd placement-portal-v2

# Create virtual environment
python3 -m venv venv
source venv/bin/activate    # Linux/Mac

# Install Python dependencies
pip install -r requirements.txt

# Install frontend dependencies
cd frontend && npm install && cd ..
```

---

## Quick Start with Startup Script (Recommended) ⚡

The easiest way to start all services at once is using the provided `start-all.sh` script. It handles ALL setup automatically!

```bash
# Make the script executable (first time only)
chmod +x start-all.sh

# Run the script to start all services
./start-all.sh
# or
bash start-all.sh
```

**What the script does automatically:**
1. ✅ Checks Python 3.10+ installation
2. ✅ Checks Node.js 18+ installation
3. ✅ Checks npm installation
4. ✅ Creates Python virtual environment (if not exists)
5. ✅ Activates virtual environment
6. ✅ Installs ALL Python dependencies from `requirements.txt`
7. ✅ Installs ALL Node.js dependencies from `frontend/package.json`
8. ✅ Finds and verifies Redis installation in common locations
9. ✅ Starts Redis if not running
10. ✅ Cleans up old processes
11. ✅ Starts Flask Backend API (http://localhost:5000)
12. ✅ Starts Vue.js Frontend Dev Server (http://localhost:3000)
13. ✅ Starts Celery Worker (background jobs)
14. ✅ Starts Celery Beat (scheduled tasks)

**Zero manual setup required!** The script is completely self-contained and will guide you through any missing dependencies.

On **macOS**: Each service opens in a new terminal tab automatically.
On **Linux**: Services run in background, check logs in `/tmp/`

### Success Output

After running the script, you should see:
```
✓ Python 3.x.x found
✓ Node.js vxx.x.x found
✓ npm xx.x.x found
✓ Virtual environment activated
✓ Python dependencies installed successfully
✓ Node.js dependencies installed successfully
✓ Redis is running
✓ Flask Backend starting in new terminal tab
✓ Vue.js Frontend starting in new terminal tab
✓ Celery Worker starting in new terminal tab
✓ Celery Beat starting in new terminal tab
✓ Setup complete! Open http://localhost:3000 in your browser
```

---

## Service Management Scripts

The project includes three helper scripts to easily manage all services:

### 1. Start All Services: `start-all.sh`

Starts all services with automatic dependency installation and setup:

```bash
./start-all.sh
```

**Handles everything:**
- ✅ Dependency checking (Python, Node.js, Redis)
- ✅ Virtual environment creation & activation
- ✅ Python package installation from `requirements.txt`
- ✅ Node.js package installation from `frontend/package.json`
- ✅ Redis verification and startup
- ✅ All 5 services startup (Backend, Frontend, Celery Worker, Celery Beat, Redis)

### 2. Stop All Services: `stop-all.sh`

Gracefully stops all running services:

```bash
./stop-all.sh
```

**Stops:**
- ✅ Flask Backend API
- ✅ Vue.js Frontend Dev Server
- ✅ Celery Worker
- ✅ Celery Beat
- ⚠️ Redis (manual only - not auto-stopped to avoid affecting other apps)

### 3. Check Service Status: `status.sh`

View the current status of all services:

```bash
./status.sh
```

**Shows:**
- ✅ Which services are running/stopped
- ✅ Port numbers and URLs
- ✅ Process IDs (PIDs)
- ✅ Redis version and health
- ✅ Quick reference commands
- ✅ Default login credentials

**Example Output:**
```
✓ Flask Backend API (port 5000) is RUNNING
  📍 URL: http://localhost:5000
✓ Vue.js Frontend Dev Server (port 3000) is RUNNING
  📍 URL: http://localhost:3000
✓ Celery Worker (PID: 12345) is RUNNING
✓ Celery Beat (PID: 12346) is RUNNING
✓ Redis (port 6379) is RUNNING
  📍 Version: 8.6.1

Running Services: 5/5
✓ All services are running!
```

---

## Quick Reference

| Task | Command |
|------|---------|
| Start all services | `./start-all.sh` |
| Stop all services | `./stop-all.sh` |
| Check status | `./status.sh` |
| View Flask logs (Linux) | `tail -f /tmp/flask_backend.log` |
| View Frontend logs (Linux) | `tail -f /tmp/frontend.log` |
| View Celery Worker logs (Linux) | `tail -f /tmp/celery_worker.log` |
| View Celery Beat logs (Linux) | `tail -f /tmp/celery_beat.log` |
| Stop Redis manually | `redis-cli shutdown` |
| Kill Redis process | `pkill redis-server` |

---

## Stop All Services Script

To stop all running services, use the `stop-all.sh` script:

```bash
# Make the script executable (first time only)
chmod +x stop-all.sh

# Run the script to stop all services
./stop-all.sh
# or
bash stop-all.sh
```

**What the script does:**
1. ✅ Stops Flask Backend API gracefully (including debug mode)
2. ✅ Stops Vue.js Frontend Dev Server
3. ✅ Stops Celery Worker
4. ✅ Stops Celery Beat
5. ⚠️ Shows Redis status (manually stop if needed)

**Advanced stopping methods used:**
- Stops processes by pattern matching (e.g., `python.*app.py`, `vite`)
- Falls back to stopping by port number (5000, 3000) if process name doesn't match
- Uses `-9` (SIGKILL) flag for forceful termination when needed
- Handles Flask debug mode which starts multiple child processes

**Example Output:**
```
✓ Flask Backend stopped
✓ Vue.js Frontend stopped
✓ Celery Worker stopped
✓ Celery Beat stopped
⚠ Redis is still running (not stopped automatically)

✓ All services have been stopped successfully

To start services again, run:
  ./start-all.sh
```

**Note:** Redis is not automatically stopped because it might be used by other applications. To stop Redis manually:
```bash
redis-cli shutdown
# or
pkill redis-server
```

---

## Running the Application (Manual Method)

### Step 1: Start Redis (if not running as service)
```bash
redis-server
```

### Step 2: Start Flask Backend
```bash
cd backend
source ../venv/bin/activate
python app.py
```
✅ Backend: http://localhost:5000

### Step 3: Start Vue Frontend
```bash
cd frontend
npm run dev
```
✅ Frontend: http://localhost:3000

### Step 4: Start Celery Worker (Background Jobs)
```bash
cd backend
source ../venv/bin/activate
celery -A celery_config worker --loglevel=info
```

### Step 5: Start Celery Beat (Scheduled Tasks)
```bash
cd backend
source ../venv/bin/activate
celery -A celery_config beat --loglevel=info
```

---

## 🎬 Demo Guide (For Presentation)

### Step 1: Show All Services Running

Open **5 terminal windows** and run:

**Terminal 1 - Redis:**
```bash
redis-cli ping
# Output: PONG
```

**Terminal 2 - Backend:**
```bash
cd placement-portal-v2/backend
source ../venv/bin/activate
python app.py
```
You'll see:
```
✓ Admin created: admin@placement.edu / admin123
* Running on http://127.0.0.1:5000
```

**Terminal 3 - Frontend:**
```bash
cd frontend
npm run dev
```
You'll see:
```
VITE v5.x.x ready
➜ Local: http://localhost:3000/
```

**Terminal 4 - Celery Worker:**
```bash
cd placement-portal-v2/backend
source ../venv/bin/activate
celery -A celery_config worker --loglevel=info
```
You'll see:
```
[tasks]
  . jobs.exports.export_student_applications
  . jobs.scheduled.send_deadline_reminders
  . jobs.scheduled.generate_monthly_report

[INFO] Connected to redis://localhost:6379/0
[INFO] celery@hostname ready.
```

**Terminal 5 - Celery Beat:**
```bash
cd placement-portal-v2/backend
source ../venv/bin/activate
celery -A celery_config beat --loglevel=info
```
You'll see:
```
[INFO] beat: Starting...
```

---

### Step 2: Demo the Application Flow

**2.1 - Login as Admin:**
- Open http://localhost:3000
- Login: `admin@placement.edu` / `admin123`
- Show dashboard with stats

**2.2 - Register a Company:**
- Logout → Register as Company
- Show "Awaiting admin approval" message

**2.3 - Admin Approves Company:**
- Login as admin
- Go to Companies → Approve

**2.4 - Company Creates Drive:**
- Login as company
- Create a new placement drive
- Show "Awaiting admin approval"

**2.5 - Admin Approves Drive:**
- Login as admin → Drives → Approve

**2.6 - Student Applies:**
- Register as student
- Upload resume
- Apply to drive
- Check application status

---

### Step 3: Demo Celery Background Jobs

**3.1 - Show Celery Worker Logs:**
Point to Terminal 4 where Celery is running. Show:
```
[INFO] Connected to redis://localhost:6379/0
[INFO] celery@hostname ready.
```

**3.2 - Trigger CSV Export (Async Job):**

In a new terminal:
```bash
# Login as student and trigger export
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "student@test.edu", "password": "password123"}'

# Copy the token and trigger export
curl -X POST http://localhost:5000/api/student/export-applications \
  -H "Authorization: Bearer <TOKEN>"
```

Watch Terminal 4 (Celery Worker) - you'll see:
```
[INFO] Task jobs.exports.export_student_applications received
[INFO] Task jobs.exports.export_student_applications succeeded
```

**3.3 - Show Scheduled Tasks Configuration:**
```bash
cat backend/celery_config.py
```
Show the beat schedule:
```python
celery.conf.beat_schedule = {
    'daily-deadline-reminders': {
        'task': 'jobs.scheduled.send_deadline_reminders',
        'schedule': crontab(hour=9, minute=0),  # Daily at 9 AM
    },
    'monthly-activity-report': {
        'task': 'jobs.scheduled.generate_monthly_report',
        'schedule': crontab(day_of_month=1, hour=8, minute=0),  # 1st of month
    },
}
```

---

### Step 4: Demo Redis Caching

**4.1 - Show Redis Connection:**
```bash
redis-cli
> KEYS *
> INFO stats
```

**4.2 - Show Caching in Code:**
```bash
grep -n "@cache" backend/api/drives.py
```
Output:
```python
@cache.cached(timeout=60, query_string=True)  # Cache for 60 seconds
def list_public_drives():
```

---

### Step 5: Show API Endpoints

```bash
# Health check
curl http://localhost:5000/api/health

# Public drives
curl http://localhost:5000/api/drives/

# Login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@placement.edu", "password": "admin123"}'
```

---

## Default Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@placement.edu | admin123 |

---

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/login` | User login |
| POST | `/api/auth/register/student` | Student registration |
| POST | `/api/auth/register/company` | Company registration |
| POST | `/api/auth/refresh` | Refresh access token |
| GET | `/api/auth/me` | Get current user |

### Admin
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/admin/dashboard` | Dashboard statistics |
| GET | `/api/admin/companies` | List companies |
| POST | `/api/admin/companies/:id/approve` | Approve company |
| POST | `/api/admin/companies/:id/blacklist` | Toggle blacklist |
| GET | `/api/admin/students` | List students |
| GET | `/api/admin/drives` | List all drives |
| POST | `/api/admin/drives/:id/approve` | Approve drive |
| GET | `/api/admin/search?q=` | Global search |

### Company
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/company/dashboard` | Company dashboard |
| GET/PUT | `/api/company/profile` | Manage profile |
| GET/POST | `/api/company/drives` | List/create drives |
| PUT | `/api/company/applications/:id/status` | Update application status |

### Student
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/student/dashboard` | Student dashboard |
| GET/PUT | `/api/student/profile` | Manage profile |
| POST | `/api/student/resume` | Upload resume |
| GET | `/api/student/drives` | Browse eligible drives |
| POST | `/api/student/drives/:id/apply` | Apply to drive |
| GET | `/api/student/applications` | List applications |
| GET | `/api/student/history` | Placement history |
| POST | `/api/student/export-applications` | Export CSV (async) |

### Public
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/drives` | List approved drives |
| GET | `/api/drives/:id` | Drive details |
| GET | `/api/drives/stats` | Placement statistics |
| GET | `/api/health` | Health check |

---

## Key Files to Highlight in Presentation

| File | What to Show |
|------|--------------|
| `backend/celery_config.py` | Beat schedule for daily/monthly jobs |
| `backend/jobs/scheduled.py` | Daily reminders & monthly report code |
| `backend/jobs/exports.py` | Async CSV export |
| `backend/api/drives.py` | `@cache.cached()` decorator |
| `frontend/src/router/index.js` | SPA routing (no page reloads) |
| `frontend/src/services/api.js` | Axios API calls to backend |

---

## Troubleshooting

### Redis Connection Error
```bash
redis-cli ping
# If fails, start Redis:
sudo systemctl start redis-server
```

### Celery Not Connecting
```bash
# Check Redis first
redis-cli ping

# Then start worker with debug
celery -A celery_config worker --loglevel=debug
```

### Celery Beat Import Error - ModuleNotFoundError
If you see errors like `ModuleNotFoundError: No module named 'requests'` when starting Celery Beat:

```bash
# Reinstall all dependencies
cd placement-portal-v2
source venv/bin/activate
pip install -r requirements.txt --upgrade

# Then start Celery Beat again
cd backend
celery -A celery_config beat --loglevel=info
```

**Why this happens:**
- New dependencies might be added to `requirements.txt`
- Virtual environment might be missing some packages
- Running `start-all.sh` should fix this automatically by reinstalling dependencies

### Celery Worker Not Processing Tasks
```bash
# Check if worker is running
ps aux | grep celery

# Check if Celery can connect to Redis
celery -A celery_config inspect active

# Restart worker with verbose logging
celery -A celery_config worker --loglevel=debug
```

### Port Already in Use
```bash
lsof -i :5000      # Flask
lsof -i :3000      # Frontend
lsof -i :6379      # Redis
kill -9 <PID>
```

### Virtual Environment Activation Issues
```bash
# Manually create and activate venv
python3 -m venv venv
source venv/bin/activate

# Install all dependencies
pip install -r requirements.txt
```

### Missing CSS or Static Files
```bash
# Frontend styles not loading?
cd frontend
npm install
npm run dev
```

---

## Build for Production

### Frontend
```bash
cd frontend
npm run build
```

### Backend
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"
```

---

## Startup Script Reference - `start-all.sh`

### Script Overview

The `start-all.sh` script automates the complete startup process including dependency installation. Here's a detailed breakdown of what each section does:

#### 0. **System Dependency Checks** 
```bash
# Check Python 3.10+
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed"
    exit 1
fi

# Check Node.js
if ! command -v node &> /dev/null; then
    print_error "Node.js is not installed"
    exit 1
fi

# Check npm
if ! command -v npm &> /dev/null; then
    print_error "npm is not installed"
    exit 1
fi
```
Verifies that Python 3, Node.js, and npm are installed. Exits with error if any are missing.

#### 1. **Python Virtual Environment Setup**
```bash
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate
```
Creates a virtual environment if it doesn't exist, then activates it to isolate Python dependencies.

#### 2. **Python Dependencies Installation**
```bash
if [ -f "requirements.txt" ]; then
    pip install -q --upgrade pip
    pip install -q -r requirements.txt
fi
```
Installs all Python packages from `requirements.txt` including Flask, SQLAlchemy, Celery, etc.

#### 3. **Node.js Dependencies Installation**
```bash
cd frontend
npm install -q
cd "$SCRIPT_DIR"
```
Installs all npm packages from `frontend/package.json` including Vue.js, Vite, etc.

#### 4. **Redis Check and Startup**
```bash
if redis-cli ping > /dev/null 2>&1; then
    print_success "Redis is running"
else
    redis-server --daemonize yes
fi
```
Checks if Redis is running. If not, starts it in daemon mode.

#### 5. **Process Cleanup**
```bash
pkill -f "python app.py" 2>/dev/null || true
pkill -f "vite" 2>/dev/null || true
```
Kills any existing processes from previous runs to avoid port conflicts.

#### 6. **Service Startup**
```bash
# macOS: Opens each service in a new terminal tab
osascript << EOF
tell application "Terminal"
    do script "cd '$SCRIPT_DIR/backend' && python app.py"
end tell
EOF

# Linux: Starts in background with logging
python app.py > /tmp/flask_backend.log 2>&1 &
```

**Services started:**
- **Flask Backend** - API server on port 5000
- **Vue.js Frontend** - Dev server on port 3000
- **Celery Worker** - Background job processor
- **Celery Beat** - Scheduled task scheduler

#### 7. **Final Status Report**
```bash
echo "Services running:"
echo "  • Redis:              http://localhost:6379"
echo "  • Flask Backend:      http://localhost:5000"
echo "  • Vue.js Frontend:    http://localhost:3000"
```
Displays all running services and their URLs.

### Usage

**First time setup:**
```bash
chmod +x start-all.sh    # Make script executable
```

**Start all services:**
```bash
./start-all.sh           # Execute the script
```

**View logs (Linux only):**
```bash
tail -f /tmp/flask_backend.log
tail -f /tmp/frontend.log
tail -f /tmp/celery_worker.log
tail -f /tmp/celery_beat.log
```

**Stop all services (Linux):**
```bash
pkill -f 'python app.py'
pkill -f 'vite'
pkill -f 'celery'
```

---

## License

This project is developed for educational purposes as part of the Web and Data Science curriculum.
