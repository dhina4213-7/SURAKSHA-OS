#!/bin/bash

# Suraksha OS - Quick Start Script
# Usage: ./start.sh [backend|frontend|all]

set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

colors() {
    GREEN='\033[0;32m'
    BLUE='\033[0;34m'
    RED='\033[0;31m'
    NC='\033[0m' # No Color
}

check_python() {
    if ! command -v python3 &> /dev/null; then
        echo -e "${RED}Error: Python 3 is not installed${NC}"
        exit 1
    fi
}

check_node() {
    if ! command -v node &> /dev/null; then
        echo -e "${RED}Error: Node.js is not installed${NC}"
        exit 1
    fi
}

setup_backend() {
    echo -e "${BLUE}Setting up Backend...${NC}"
    cd "$ROOT_DIR/backend"
    
    # Create venv if it doesn't exist
    if [ ! -d "venv" ]; then
        echo "Creating Python virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate venv
    source venv/bin/activate
    
    # Install dependencies
    echo "Installing Python dependencies..."
    pip install -q -r requirements.txt
    
    # Seed data
    echo "Seeding database..."
    python seed_data.py
    
    echo -e "${GREEN}Backend setup complete!${NC}"
}

setup_frontend() {
    echo -e "${BLUE}Setting up Frontend...${NC}"
    cd "$ROOT_DIR/frontend"
    
    # Check if node_modules exists
    if [ ! -d "node_modules" ]; then
        echo "Installing npm dependencies..."
        npm install
    fi
    
    echo -e "${GREEN}Frontend setup complete!${NC}"
}

start_backend() {
    echo -e "${BLUE}Starting Backend Server...${NC}"
    cd "$ROOT_DIR/backend"
    source venv/bin/activate
    echo -e "${GREEN}Backend running at: http://localhost:8000${NC}"
    echo -e "${GREEN}API Docs at: http://localhost:8000/docs${NC}"
    uvicorn main:app --host 0.0.0.0 --port 8000 --reload
}

start_frontend() {
    echo -e "${BLUE}Starting Frontend Server...${NC}"
    cd "$ROOT_DIR/frontend"
    echo -e "${GREEN}Frontend running at: http://localhost:5173${NC}"
    npm run dev
}

show_help() {
    echo "Suraksha OS - Quick Start Script"
    echo ""
    echo "Usage: ./start.sh [command]"
    echo ""
    echo "Commands:"
    echo "  setup       - Install all dependencies"
    echo "  backend     - Start backend server only"
    echo "  frontend    - Start frontend server only"
    echo "  all         - Start both servers (requires tmux or two terminals)"
    echo "  test        - Run quick tests"
    echo "  help        - Show this help message"
    echo ""
}

run_tests() {
    echo -e "${BLUE}Running tests...${NC}"
    
    # Test backend
    cd "$ROOT_DIR/backend"
    source venv/bin/activate
    
    echo "Testing Python syntax..."
    python -m py_compile main.py database.py seed_data.py
    python -c "from agents import OrchestratorAgent, CrowdAgent, ResponseAgent; print('✓ Agents import successful')"
    python -c "from api import geocode_location, get_weather; print('✓ API clients import successful')"
    
    echo -e "${GREEN}All tests passed!${NC}"
}

colors

case "${1:-all}" in
    setup)
        check_python
        check_node
        setup_backend
        setup_frontend
        echo -e "${GREEN}Setup complete! Run './start.sh backend' or './start.sh frontend' to start.${NC}"
        ;;
    backend)
        check_python
        setup_backend
        start_backend
        ;;
    frontend)
        check_node
        setup_frontend
        start_frontend
        ;;
    all)
        check_python
        check_node
        setup_backend
        setup_frontend
        echo ""
        echo -e "${GREEN}=========================================${NC}"
        echo -e "${GREEN}Suraksha OS Ready!${NC}"
        echo -e "${GREEN}=========================================${NC}"
        echo ""
        echo "Start backend:  cd backend && source venv/bin/activate && uvicorn main:app --reload"
        echo "Start frontend: cd frontend && npm run dev"
        echo ""
        echo "Or use individual commands:"
        echo "  ./start.sh backend  - Start backend only"
        echo "  ./start.sh frontend - Start frontend only"
        ;;
    test)
        run_tests
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        echo "Unknown command: $1"
        show_help
        exit 1
        ;;
esac
