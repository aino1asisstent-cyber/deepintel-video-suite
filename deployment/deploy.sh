#!/bin/bash
# Production Deployment Script
# Usage: ./deploy.sh

set -e

echo "🚀 Starting production deployment..."

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Load environment
if [ -f .env.production ]; then
    source .env.production
    echo -e "${GREEN}✅${NC} Environment loaded"
else
    echo -e "${RED}❌${NC} .env.production not found"
    exit 1
fi

# Pull latest code
echo -e "${YELLOW}→${NC} Pulling latest code..."
git pull origin main

# Install dependencies
echo -e "${YELLOW}→${NC} Installing dependencies..."
pip install -q -r requirements.txt

# Run tests
echo -e "${YELLOW}→${NC} Running tests..."
python -m unittest discover -s tests -p "*test*.py" -q

# Set permissions
echo -e "${YELLOW}→${NC} Setting permissions..."
sudo chown -R www-data:www-data /opt/video-downloader
sudo chown -R www-data:www-data /data/downloads
sudo chown -R www-data:www-data /var/log/video-downloader

# Restart services
echo -e "${YELLOW}→${NC} Restarting services..."
sudo systemctl restart video-downloader
sleep 2

# Verify health
echo -e "${YELLOW}→${NC} Verifying health..."
STATUS=$(curl -s http://localhost:8000/health | grep -c "healthy")
if [ $STATUS -eq 1 ]; then
    echo -e "${GREEN}✅${NC} Deployment completed successfully!"
else
    echo -e "${RED}❌${NC} Health check failed!"
    sudo systemctl restart video-downloader
    exit 1
fi

echo -e "${YELLOW}→${NC} Reloading nginx..."
sudo systemctl reload nginx

echo -e "${GREEN}✅${NC} Production deployment completed!"
