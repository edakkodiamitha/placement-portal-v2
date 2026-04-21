#!/bin/bash

################################################################################
# Placement Portal V2 - Service Status Script
# 
# This script checks the status of all running services for the Placement Portal V2:
# - Flask Backend API
# - Vue.js Frontend Dev Server
# - Celery Worker (background jobs)
# - Celery Beat (scheduled tasks)
# - Redis
#
# Usage: ./status.sh
# Or:    bash status.sh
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

print_running() {
    echo -e "${GREEN}✓ $1 is RUNNING${NC}"
}

print_stopped() {
    echo -e "${RED}✗ $1 is NOT RUNNING${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Navigate to project root directory
cd "$SCRIPT_DIR" || exit 1

print_header "Placement Portal V2 - Service Status"

# Counter for running services
RUNNING_COUNT=0
TOTAL_SERVICES=5

echo ""

# ============================================================================
# CHECK FLASK BACKEND
# ============================================================================

if pgrep -f "python app.py" > /dev/null; then
    print_running "Flask Backend API (port 5000)"
    echo "  📍 URL: http://localhost:5000"
    ((RUNNING_COUNT++))
else
    print_stopped "Flask Backend API (port 5000)"
fi

# ============================================================================
# CHECK VUE.JS FRONTEND
# ============================================================================

if pgrep -f "vite" > /dev/null; then
    print_running "Vue.js Frontend Dev Server (port 3000)"
    echo "  📍 URL: http://localhost:3000"
    ((RUNNING_COUNT++))
else
    print_stopped "Vue.js Frontend Dev Server (port 3000)"
fi

# ============================================================================
# CHECK CELERY WORKER
# ============================================================================

if pgrep -f "celery.*worker" > /dev/null; then
    WORKER_PID=$(pgrep -f "celery.*worker" | head -1)
    print_running "Celery Worker (PID: $WORKER_PID)"
    ((RUNNING_COUNT++))
else
    print_stopped "Celery Worker"
fi

# ============================================================================
# CHECK CELERY BEAT
# ============================================================================

if pgrep -f "celery.*beat" > /dev/null; then
    BEAT_PID=$(pgrep -f "celery.*beat" | head -1)
    print_running "Celery Beat (PID: $BEAT_PID)"
    ((RUNNING_COUNT++))
else
    print_stopped "Celery Beat"
fi

# ============================================================================
# CHECK REDIS
# ============================================================================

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
    REDIS_INFO=$("$REDIS_CLI_PATH" INFO server 2>/dev/null | grep redis_version | cut -d':' -f2 | tr -d '\r')
    print_running "Redis (port 6379)"
    echo "  📍 Version: $REDIS_INFO"
    ((RUNNING_COUNT++))
else
    print_stopped "Redis (port 6379)"
fi

# ============================================================================
# SUMMARY
# ============================================================================

echo ""
print_header "Status Summary"

echo ""
echo -e "${BLUE}Running Services: ${GREEN}$RUNNING_COUNT/$TOTAL_SERVICES${NC}"
echo ""

if [ $RUNNING_COUNT -eq $TOTAL_SERVICES ]; then
    echo -e "${GREEN}✓ All services are running!${NC}"
    echo ""
    echo -e "${BLUE}Available endpoints:${NC}"
    echo "  • Frontend:  http://localhost:3000"
    echo "  • Backend:   http://localhost:5000"
    echo "  • Redis:     localhost:6379"
    echo ""
    echo -e "${BLUE}Default credentials:${NC}"
    echo "  • Email:    admin@placement.edu"
    echo "  • Password: admin123"
elif [ $RUNNING_COUNT -eq 0 ]; then
    echo -e "${RED}✗ No services are running${NC}"
    echo ""
    echo -e "${YELLOW}To start all services, run:${NC}"
    echo "  ./start-all.sh"
else
    echo -e "${YELLOW}⚠ Some services are not running ($RUNNING_COUNT/$TOTAL_SERVICES)${NC}"
    echo ""
    echo -e "${YELLOW}To start all services, run:${NC}"
    echo "  ./start-all.sh"
fi

echo ""

# ============================================================================
# HELPFUL COMMANDS
# ============================================================================

print_header "Helpful Commands"

echo ""
echo -e "${BLUE}Start all services:${NC}"
echo "  ./start-all.sh"
echo ""
echo -e "${BLUE}Stop all services:${NC}"
echo "  ./stop-all.sh"
echo ""
echo -e "${BLUE}Check service status:${NC}"
echo "  ./status.sh"
echo ""
echo -e "${BLUE}View logs (Linux):${NC}"
echo "  tail -f /tmp/flask_backend.log"
echo "  tail -f /tmp/frontend.log"
echo "  tail -f /tmp/celery_worker.log"
echo "  tail -f /tmp/celery_beat.log"
echo ""
