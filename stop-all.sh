#!/bin/bash

################################################################################
# Placement Portal V2 - Stop All Services Script
# 
# This script stops all running services for the Placement Portal V2:
# - Flask Backend API
# - Vue.js Frontend Dev Server
# - Celery Worker (background jobs)
# - Celery Beat (scheduled tasks)
# - Redis (optional - uncomment to stop)
#
# Usage: ./stop-all.sh
# Or:    bash stop-all.sh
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

print_header "Placement Portal V2 - Stopping All Services"

# Counter for stopped services
STOPPED_COUNT=0

# ============================================================================
# STOP FLASK BACKEND
# ============================================================================

print_header "Step 1: Stopping Flask Backend API"

# Try multiple patterns to catch Flask in different states (debug mode, normal mode, etc.)
FLASK_STOPPED=0

# Pattern 1: Direct python app.py
if pgrep -f "python.*app\.py" > /dev/null; then
    pkill -9 -f "python.*app\.py"
    FLASK_STOPPED=1
fi

# Pattern 2: Catch any Python process running from backend directory with app in the command
if pgrep -f "/backend.*python" > /dev/null && pgrep -f "5000" > /dev/null; then
    pkill -9 -f "/backend.*python"
    FLASK_STOPPED=1
fi

# Pattern 3: Kill by port (port 5000 for Flask)
if lsof -i :5000 > /dev/null 2>&1; then
    lsof -ti :5000 | xargs kill -9 2>/dev/null
    FLASK_STOPPED=1
fi

sleep 0.5

if [ $FLASK_STOPPED -eq 1 ]; then
    print_success "Flask Backend stopped"
    ((STOPPED_COUNT++))
else
    print_warning "Flask Backend is not running"
fi

# ============================================================================
# STOP VUE.JS FRONTEND
# ============================================================================

print_header "Step 2: Stopping Vue.js Frontend Dev Server"

VITE_STOPPED=0

# Try multiple patterns for Vite
if pgrep -f "vite" > /dev/null; then
    pkill -9 -f "vite"
    VITE_STOPPED=1
fi

# Also try by port (port 3000 for Vite)
if lsof -i :3000 > /dev/null 2>&1; then
    lsof -ti :3000 | xargs kill -9 2>/dev/null
    VITE_STOPPED=1
fi

sleep 0.5

if [ $VITE_STOPPED -eq 1 ]; then
    print_success "Vue.js Frontend stopped"
    ((STOPPED_COUNT++))
else
    print_warning "Vue.js Frontend is not running"
fi

# ============================================================================
# STOP CELERY WORKER
# ============================================================================

print_header "Step 3: Stopping Celery Worker"

if pgrep -f "celery.*worker" > /dev/null; then
    pkill -9 -f "celery.*worker"
    sleep 1
    print_success "Celery Worker stopped"
    ((STOPPED_COUNT++))
else
    print_warning "Celery Worker is not running"
fi

# ============================================================================
# STOP CELERY BEAT
# ============================================================================

print_header "Step 4: Stopping Celery Beat"

if pgrep -f "celery.*beat" > /dev/null; then
    pkill -9 -f "celery.*beat"
    sleep 1
    print_success "Celery Beat stopped"
    ((STOPPED_COUNT++))
else
    print_warning "Celery Beat is not running"
fi

# ============================================================================
# STOP REDIS (OPTIONAL - COMMENTED OUT BY DEFAULT)
# ============================================================================

print_header "Step 5: Redis Status"

# Find redis-cli path
REDIS_CLI_PATH=""

if command -v redis-cli &> /dev/null; then
    REDIS_CLI_PATH=$(command -v redis-cli)
elif [ -f "/usr/local/bin/redis-cli" ]; then
    REDIS_CLI_PATH="/usr/local/bin/redis-cli"
elif [ -f "/opt/homebrew/bin/redis-cli" ]; then
    REDIS_CLI_PATH="/opt/homebrew/bin/redis-cli"
fi

if [ -n "$REDIS_CLI_PATH" ] && "$REDIS_CLI_PATH" ping > /dev/null 2>&1; then
    print_warning "Redis is still running (not stopped automatically)"
    echo "  To stop Redis manually, run: redis-cli shutdown"
    echo "  Or kill the process: pkill redis-server"
else
    print_success "Redis is not running"
fi

# ============================================================================
# FINAL STATUS
# ============================================================================

print_header "Shutdown Complete!"

echo ""
echo -e "${GREEN}Services stopped: $STOPPED_COUNT${NC}"
echo ""

if [ $STOPPED_COUNT -eq 0 ]; then
    print_warning "No services were running"
else
    print_success "All services have been stopped successfully"
fi

echo ""
echo -e "${BLUE}To start services again, run:${NC}"
echo "  ./start-all.sh"
echo ""
