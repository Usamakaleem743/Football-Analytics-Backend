#!/bin/bash

# Football Analytics Backend Setup Script

set -e

echo "🚀 Football Analytics Backend Setup"
echo "===================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if .env exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}Creating .env from .env.example...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✓ Created .env file${NC}"
    echo -e "${YELLOW}⚠ Please edit .env with your configuration${NC}"
fi

# Check for Docker
if command -v docker &> /dev/null && command -v docker-compose &> /dev/null; then
    echo -e "${GREEN}✓ Docker and Docker Compose found${NC}"
    
    echo -e "\n${YELLOW}Starting services with Docker Compose...${NC}"
    docker-compose up -d postgres redis
    
    echo -e "\n${YELLOW}Waiting for services to be healthy...${NC}"
    sleep 5
    
    echo -e "\n${YELLOW}Running migrations...${NC}"
    docker-compose run --rm backend python manage.py makemigrations
    docker-compose run --rm backend python manage.py migrate
    
    echo -e "\n${YELLOW}Creating superuser (optional)...${NC}"
    echo -e "${YELLOW}Enter your email and password when prompted:${NC}"
    docker-compose run --rm backend python manage.py createsuperuser || true
    
    echo -e "\n${GREEN}✓ Docker setup complete!${NC}"
    echo -e "${GREEN}Run 'docker-compose up' to start all services${NC}"
    
else
    echo -e "${YELLOW}Docker not found. Setting up locally...${NC}"
    
    # Check for Python
    if ! command -v python3 &> /dev/null; then
        echo -e "${RED}✗ Python 3 is required${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}✓ Python found${NC}"
    
    # Create virtual environment
    if [ ! -d "venv" ]; then
        echo -e "\n${YELLOW}Creating virtual environment...${NC}"
        python3 -m venv venv
        echo -e "${GREEN}✓ Virtual environment created${NC}"
    fi
    
    # Activate virtual environment
    echo -e "\n${YELLOW}Activating virtual environment...${NC}"
    source venv/bin/activate
    
    # Install dependencies
    echo -e "\n${YELLOW}Installing Python dependencies...${NC}"
    pip install --upgrade pip
    pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
    echo -e "${GREEN}✓ Dependencies installed${NC}"
    
    # Check for PostgreSQL
    echo -e "\n${YELLOW}Checking PostgreSQL...${NC}"
    if ! command -v psql &> /dev/null; then
        echo -e "${RED}✗ PostgreSQL not found${NC}"
        echo -e "${YELLOW}Please install PostgreSQL or use Docker${NC}"
        echo -e "${YELLOW}Or update DB settings in .env to use SQLite for development${NC}"
    else
        echo -e "${GREEN}✓ PostgreSQL found${NC}"
    fi
    
    # Check for Redis
    echo -e "\n${YELLOW}Checking Redis...${NC}"
    if ! command -v redis-cli &> /dev/null; then
        echo -e "${RED}✗ Redis not found${NC}"
        echo -e "${YELLOW}Please install Redis or use Docker${NC}"
    else
        echo -e "${GREEN}✓ Redis found${NC}"
    fi
    
    # Run migrations
    echo -e "\n${YELLOW}Running migrations...${NC}"
    python manage.py makemigrations
    python manage.py migrate
    echo -e "${GREEN}✓ Migrations complete${NC}"
    
    # Create superuser
    echo -e "\n${YELLOW}Creating superuser...${NC}"
    python manage.py createsuperuser || true
    
    echo -e "\n${GREEN}✓ Local setup complete!${NC}"
    echo -e "${GREEN}Run 'python manage.py runserver' to start the server${NC}"
    echo -e "${GREEN}Run 'celery -A config worker -l info' in another terminal for async tasks${NC}"
fi

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}✓ Setup Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo -e "\nNext steps:"
echo -e "1. Edit ${YELLOW}.env${NC} with your configuration"
echo -e "2. Configure storage backend (R2/B2/MinIO)"
echo -e "3. Start the development server"
echo -e "4. Visit http://localhost:8000/admin for admin panel"
echo -e "5. API available at http://localhost:8000/api/"







