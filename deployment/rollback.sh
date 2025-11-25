#!/bin/bash
# Emergency Rollback Script
# Usage: ./rollback.sh

set -e

echo "🔄 Initiating emergency rollback..."

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Stop service
echo -e "${YELLOW}→${NC} Stopping service..."
sudo systemctl stop video-downloader

# Revert git
echo -e "${YELLOW}→${NC} Reverting to previous version..."
git reset --hard HEAD~1

# Reinstall dependencies
echo -e "${YELLOW}→${NC} Installing dependencies..."
pip install -q -r requirements.txt

# Start service
echo -e "${YELLOW}→${NC} Starting service..."
sudo systemctl start video-downloader
sleep 2

# Verify
STATUS=$(curl -s http://localhost:8000/health | grep -c "healthy")
if [ $STATUS -eq 1 ]; then
    echo -e "${GREEN}✅${NC} Rollback completed successfully!"
else
    echo -e "${RED}❌${NC} Rollback failed! Check logs."
    exit 1
fi
