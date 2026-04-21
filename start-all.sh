#!/bin/bash

################################################################################
# Placement Portal V2 - Complete Startup Script
# 
# This script starts all required services for the Placement Portal V2:
# - Redis (caching & Celery broker)
# - Flask Backend API
# - Vue.js Frontend Dev Server
# - Celery Worker (background jobs)
# - Celery Beat (scheduled tasks)
#
# Usage: ./start-all.sh
# Or:    bash start-all.sh
#
# Prerequisites:
# - Python 3.10+ with virtual environment activated
# - Node.js 18+ installed
# - Redis installed and available
# - All dependencies installed (pip install -r requirements.txt, npm install)
#
################################################################################

# Color codes for terminal output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_header() {
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Navigate to project root directory
cd "$SCRIPT_DIR" || exit 1

print_header "Placement Portal V2 - Starting All Services"

# ============================================================================
# STEP 0: CHECK ALL DEPENDENCIES
# ============================================================================

print_header "Step 0: Checking Dependencies"

# Check Python 3.10+
print_header "Checking Python Installation"
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3.10+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
print_success "Python $PYTHON_VERSION found"

# Check Node.js
print_header "Checking Node.js Installation"
if ! command -v node &> /dev/null; then
    print_error "Node.js is not installed. Please install Node.js 18+"
    exit 1
fi

NODE_VERSION=$(node --version)
print_success "Node.js $NODE_VERSION found"

# Check npm
print_header "Checking npm Installation"
if ! command -v npm &> /dev/null; then
    print_error "npm is not installed. Please install npm"
    exit 1
fi

NPM_VERSION=$(npm --version)
print_success "npm $NPM_VERSION found"

# ============================================================================
# STEP 1: CREATE AND ACTIVATE VIRTUAL ENVIRONMENT
# ============================================================================

print_header "Step 1: Setting up Python Virtual Environment"

if [ ! -d "venv" ]; then
    print_warning "Virtual environment not found. Creating one..."
    python3 -m venv venv
    
    if [ $? -eq 0 ]; then
        print_success "Virtual environment created"
    else
        print_error "Failed to create virtual environment"
        exit 1
    fi
fi

# Activate the virtual environment
source venv/bin/activate

if [[ "$VIRTUAL_ENV" != "" ]]; then
    print_success "Virtual environment activated: $VIRTUAL_ENV"
else
    print_error "Failed to activate virtual environment"
    exit 1
fi

# ============================================================================
# STEP 2: INSTALL PYTHON DEPENDENCIES
# ============================================================================

print_header "Step 2: Installing Python Dependencies"

if [ -f "requirements.txt" ]; then
    print_warning "Installing packages from requirements.txt..."
    # Use absolute path to pip from venv (with proper quoting for spaces in path)
    "${SCRIPT_DIR}/venv/bin/pip" install -q --upgrade pip
    "${SCRIPT_DIR}/venv/bin/pip" install -q -r requirements.txt
    
    if [ $? -eq 0 ]; then
        print_success "Python dependencies installed successfully"
    else
        print_error "Failed to install Python dependencies"
        exit 1
    fi
else
    print_error "requirements.txt not found"
    exit 1
fi

# ============================================================================
# STEP 3: INSTALL NODE.JS DEPENDENCIES
# ============================================================================

print_header "Step 3: Installing Node.js Dependencies"

if [ -d "frontend" ]; then
    cd frontend
    
    if [ -f "package.json" ]; then
        print_warning "Installing npm packages..."
        npm install -q
        
        if [ $? -eq 0 ]; then
            print_success "Node.js dependencies installed successfully"
        else
            print_error "Failed to install Node.js dependencies"
            exit 1
        fi
    else
        print_error "package.json not found in frontend directory"
        exit 1
    fi
    
    cd "$SCRIPT_DIR"
else
    print_error "frontend directory not found"
    exit 1
fi

# ============================================================================
# STEP 4: CHECK AND START REDIS
# ============================================================================

print_header "Step 4: Checking Redis Installation and Status"

# Find redis-cli and redis-server paths
REDIS_CLI_PATH=""
REDIS_SERVER_PATH=""

if command -v redis-cli &> /dev/null; then
    REDIS_CLI_PATH=$(command -v redis-cli)
fi
if command -v redis-server &> /dev/null; then
    REDIS_SERVER_PATH=$(command -v redis-server)
fi

# Check common locations if not found in PATH
if [ -z "$REDIS_CLI_PATH" ] && [ -f "/usr/local/bin/redis-cli" ]; then
    REDIS_CLI_PATH="/usr/local/bin/redis-cli"
fi
if [ -z "$REDIS_SERVER_PATH" ] && [ -f "/usr/local/bin/redis-server" ]; then
    REDIS_SERVER_PATH="/usr/local/bin/redis-server"
fi

if [ -z "$REDIS_CLI_PATH" ] && [ -f "/opt/homebrew/bin/redis-cli" ]; then
    REDIS_CLI_PATH="/opt/homebrew/bin/redis-cli"
fi
if [ -z "$REDIS_SERVER_PATH" ] && [ -f "/opt/homebrew/bin/redis-server" ]; then
    REDIS_SERVER_PATH="/opt/homebrew/bin/redis-server"
fi

# Check if Redis is running
if [ -n "$REDIS_CLI_PATH" ] && "$REDIS_CLI_PATH" ping > /dev/null 2>&1; then
    print_success "Redis is running"
else
    print_warning "Redis is not running. Attempting to start Redis..."
    
    if [ -n "$REDIS_SERVER_PATH" ]; then
        "$REDIS_SERVER_PATH" --daemonize yes > /dev/null 2>&1
        sleep 2
        
        # Verify Redis started
        if [ -n "$REDIS_CLI_PATH" ] && "$REDIS_CLI_PATH" ping > /dev/null 2>&1; then
            print_success "Redis started successfully"
        else
            print_error "Failed to start Redis. Please start it manually:"
            echo "  Command: $REDIS_SERVER_PATH"
            exit 1
        fi
    else
        print_error "Redis is not installed or not in PATH. Please install Redis:"
        echo "  macOS: brew install redis  OR  Install from source"
        echo "  Linux: sudo apt install redis-server"
        exit 1
    fi
fi

# Kill any existing processes from previous runs (optional cleanup)
print_header "Step 5: Cleaning up old processes"
pkill -f "python app.py" 2>/dev/null || true
pkill -f "vite" 2>/dev/null || true
sleep 1
print_success "Cleaned up old processes"

# Start Flask Backend
print_header "Step 6: Starting Flask Backend API"
cd "$SCRIPT_DIR/backend" || exit 1

# Start Flask backend in a new terminal window/tab (macOS)
# For Linux, use gnome-terminal or xterm instead
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS: Open new terminal tab
    osascript << EOF
tell application "Terminal"
    activate
    tell application "System Events" to keystroke "t" using command down
    delay 0.5
    do script "cd '$SCRIPT_DIR/backend' && source ../venv/bin/activate && python app.py" in front window
end tell
EOF
    print_success "Flask Backend starting in new terminal tab"
    sleep 2
else
    # Linux: Start in background
    python app.py > /tmp/flask_backend.log 2>&1 &
    FLASK_PID=$!
    print_success "Flask Backend started (PID: $FLASK_PID)"
    sleep 2
fi

# Start Vue.js Frontend
print_header "Step 7: Starting Vue.js Frontend Dev Server"
cd "$SCRIPT_DIR/frontend" || exit 1

if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS: Open new terminal tab
    osascript << EOF
tell application "Terminal"
    activate
    tell application "System Events" to keystroke "t" using command down
    delay 0.5
    do script "cd '$SCRIPT_DIR/frontend' && npm run dev" in front window
end tell
EOF
    print_success "Vue.js Frontend starting in new terminal tab"
    sleep 2
else
    # Linux: Start in background
    npm run dev > /tmp/frontend.log 2>&1 &
    FRONTEND_PID=$!
    print_success "Vue.js Frontend started (PID: $FRONTEND_PID)"
    sleep 2
fi

# Start Celery Worker
print_header "Step 8: Starting Celery Worker (Background Jobs)"
cd "$SCRIPT_DIR/backend" || exit 1

if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS: Open new terminal tab
    osascript << EOF
tell application "Terminal"
    activate
    tell application "System Events" to keystroke "t" using command down
    delay 0.5
    do script "cd '$SCRIPT_DIR/backend' && source ../venv/bin/activate && celery -A celery_config worker --loglevel=info" in front window
end tell
EOF
    print_success "Celery Worker starting in new terminal tab"
    sleep 2
else
    # Linux: Start in background
    celery -A celery_config worker --loglevel=info > /tmp/celery_worker.log 2>&1 &
    CELERY_WORKER_PID=$!
    print_success "Celery Worker started (PID: $CELERY_WORKER_PID)"
    sleep 2
fi

# Start Celery Beat
print_header "Step 9: Starting Celery Beat (Scheduled Tasks)"
cd "$SCRIPT_DIR/backend" || exit 1

if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS: Open new terminal tab
    osascript << EOF
tell application "Terminal"
    activate
    tell application "System Events" to keystroke "t" using command down
    delay 0.5
    do script "cd '$SCRIPT_DIR/backend' && source ../venv/bin/activate && celery -A celery_config beat --loglevel=info" in front window
end tell
EOF
    print_success "Celery Beat starting in new terminal tab"
else
    # Linux: Start in background
    celery -A celery_config beat --loglevel=info > /tmp/celery_beat.log 2>&1 &
    CELERY_BEAT_PID=$!
    print_success "Celery Beat started (PID: $CELERY_BEAT_PID)"
fi

# Final status report
print_header "All Services Started!"
echo ""
echo -e "${GREEN}Services running:${NC}"
echo -e "  • Redis:              ${GREEN}http://localhost:6379${NC}"
echo -e "  • Flask Backend:      ${GREEN}http://localhost:5000${NC}"
echo -e "  • Vue.js Frontend:    ${GREEN}http://localhost:3000${NC}"
echo -e "  • Celery Worker:      ${GREEN}Running${NC}"
echo -e "  • Celery Beat:        ${GREEN}Running${NC}"
echo ""
echo -e "${YELLOW}Default Login:${NC}"
echo -e "  • Email:    admin@placement.edu"
echo -e "  • Password: admin123"
echo ""

if [[ "$OSTYPE" != "darwin"* ]]; then
    echo -e "${BLUE}To view logs:${NC}"
    echo -e "  • Backend: tail -f /tmp/flask_backend.log"
    echo -e "  • Frontend: tail -f /tmp/frontend.log"
    echo -e "  • Celery Worker: tail -f /tmp/celery_worker.log"
    echo -e "  • Celery Beat: tail -f /tmp/celery_beat.log"
    echo ""
    echo -e "${BLUE}To stop services, press Ctrl+C in each terminal or run:${NC}"
    echo -e "  • pkill -f 'python app.py'"
    echo -e "  • pkill -f 'vite'"
    echo -e "  • pkill -f 'celery'"
fi

echo ""
print_success "Setup complete! Open http://localhost:3000 in your browser"
