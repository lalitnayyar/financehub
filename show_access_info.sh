#!/bin/bash

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo ""
echo "======================================"
echo -e "${BLUE}🌐 MyFinanceHub Network Access Info${NC}"
echo "======================================"
echo ""

# Get all IP addresses
ALL_IPS=$(hostname -I)

# Try to detect the correct local network IP
IP=$(echo $ALL_IPS | tr ' ' '\n' | grep -E '^192\.168\.' | head -1)

# If not found, try 10.x.x.x
if [ -z "$IP" ]; then
    IP=$(echo $ALL_IPS | tr ' ' '\n' | grep -E '^10\.' | head -1)
fi

# Fallback to first IP
if [ -z "$IP" ]; then
    IP=$(echo $ALL_IPS | awk '{print $1}')
fi

echo -e "${CYAN}📍 Detected IP Addresses:${NC}"
for ip in $ALL_IPS; do
    if [[ $ip == 192.168.* ]]; then
        echo -e "   ${GREEN}$ip${NC} ${YELLOW}← Use this for local network${NC}"
        IP=$ip
    elif [[ $ip == 10.* ]]; then
        echo -e "   ${GREEN}$ip${NC} ${YELLOW}← Use this for local network${NC}"
        [ -z "$IP" ] && IP=$ip
    else
        echo -e "   $ip"
    fi
done
echo ""
echo -e "${CYAN}📍 Selected IP for Access:${NC} ${GREEN}$IP${NC}"
echo ""
echo -e "${CYAN}🔗 Access URLs:${NC}"
echo -e "   ${YELLOW}Local Access:${NC}"
echo -e "      Frontend:  ${GREEN}http://localhost:8501${NC}"
echo -e "      Backend:   ${GREEN}http://localhost:8000${NC}"
echo -e "      API Docs:  ${GREEN}http://localhost:8000/docs${NC}"
echo ""
echo -e "   ${YELLOW}Network Access (from other devices):${NC}"
echo -e "      Frontend:  ${GREEN}http://$IP:8501${NC}"
echo -e "      Backend:   ${GREEN}http://$IP:8000${NC}"
echo -e "      API Docs:  ${GREEN}http://$IP:8000/docs${NC}"
echo ""
echo "======================================"
echo ""
echo -e "${CYAN}📱 Share this URL with other devices:${NC}"
echo -e "   ${GREEN}http://$IP:8501${NC}"
echo ""
echo -e "${YELLOW}⚠️  Requirements:${NC}"
echo "   • Devices must be on the same network"
echo "   • Firewall must allow ports 8000 and 8501"
echo ""
echo "======================================"
echo ""

# Check if services are running
echo -e "${CYAN}🔍 Service Status:${NC}"

if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "   Backend:  ${GREEN}✅ Running${NC}"
else
    echo -e "   Backend:  ${YELLOW}❌ Not Running${NC}"
fi

if curl -s http://localhost:8501 > /dev/null 2>&1; then
    echo -e "   Frontend: ${GREEN}✅ Running${NC}"
else
    echo -e "   Frontend: ${YELLOW}❌ Not Running${NC}"
fi

echo ""
echo "======================================"
echo ""
