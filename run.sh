#!/bin/bash
# Placement Portal V2 - Quick Start Script

set -e

PROJECT_DIR=$(dirname "$(readlink -f "$0")")
cd "$PROJECT_DIR"

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  Placement Portal V2 - Quick Start    ${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

case "$1" in
    backend)
        echo -e "${GREEN}Starting Flask Backend...${NC}"
        cd backend
        export FLASK_APP=app.py
        export FLASK_ENV=development
        python app.py
        ;;
    
    frontend)
        echo -e "${GREEN}Starting Vue Frontend...${NC}"
        cd frontend
        npm run dev
        ;;
    
    celery)
        echo -e "${GREEN}Starting Celery Worker...${NC}"
        cd backend
        celery -A celery_config worker --loglevel=info
        ;;
    
    beat)
        echo -e "${GREEN}Starting Celery Beat (Scheduler)...${NC}"
        cd backend
        celery -A celery_config beat --loglevel=info
        ;;
    
    install)
        echo -e "${GREEN}Installing dependencies...${NC}"
        
        echo "→ Backend dependencies"
        pip install -r requirements.txt
        
        echo "→ Frontend dependencies"
        cd frontend && npm install
        
        echo -e "${GREEN}Done!${NC}"
        ;;
    
    *)
        echo "Usage: ./run.sh {backend|frontend|celery|beat|install}"
        echo ""
        echo "Commands:"
        echo "  backend   - Start Flask API server (port 5000)"
        echo "  frontend  - Start Vue dev server (port 3000)"
        echo "  celery    - Start Celery worker for async jobs"
        echo "  beat      - Start Celery beat for scheduled jobs"
        echo "  install   - Install all dependencies"
        echo ""
        echo "Quick Start:"
        echo "  1. ./run.sh install     # First time setup"
        echo "  2. ./run.sh backend     # Terminal 1"
        echo "  3. ./run.sh frontend    # Terminal 2"
        echo ""
        echo "Admin Login: admin@placement.edu / admin123"
        ;;
esac
