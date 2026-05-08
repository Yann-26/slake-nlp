#!/bin/bash
# S-LakeNLP Docker Startup Script

set -e

echo "========================================="
echo "  S-LakeNLP - Docker Deployment"
echo "  Streaming Lakehouse with Embedded NLP"
echo "========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Check Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo -e "${RED}❌ Docker Compose is not installed${NC}"
    exit 1
fi

# Determine docker compose command
if docker compose version &> /dev/null 2>&1; then
    DOCKER_COMPOSE="docker compose"
else
    DOCKER_COMPOSE="docker-compose"
fi

case "${1:-up}" in
    up|start)
        echo -e "${GREEN}🚀 Starting S-LakeNLP services...${NC}"
        $DOCKER_COMPOSE up -d
        
        echo ""
        echo -e "${GREEN}✅ Services starting!${NC}"
        echo ""
        echo "📊 Dashboard: http://localhost:8501"
        echo ""
        echo "Useful commands:"
        echo "  ./run.sh logs     - View all logs"
        echo "  ./run.sh status   - Check service status"
        echo "  ./run.sh down     - Stop all services"
        ;;
    
    down|stop)
        echo -e "${YELLOW}🛑 Stopping S-LakeNLP services...${NC}"
        $DOCKER_COMPOSE down
        echo -e "${GREEN}✅ Services stopped${NC}"
        ;;
    
    restart)
        echo -e "${YELLOW}🔄 Restarting S-LakeNLP services...${NC}"
        $DOCKER_COMPOSE restart
        echo -e "${GREEN}✅ Services restarted${NC}"
        ;;
    
    logs)
        $DOCKER_COMPOSE logs -f ${2:-}
        ;;
    
    status|ps)
        $DOCKER_COMPOSE ps
        ;;
    
    build)
        echo -e "${GREEN}🔨 Building S-LakeNLP images...${NC}"
        $DOCKER_COMPOSE build --no-cache
        echo -e "${GREEN}✅ Build complete${NC}"
        ;;
    
    clean)
        echo -e "${RED}🧹 Cleaning up S-LakeNLP...${NC}"
        $DOCKER_COMPOSE down -v
        echo -e "${GREEN}✅ Cleanup complete${NC}"
        ;;
    
    *)
        echo "Usage: ./run.sh {up|down|restart|logs|status|build|clean}"
        exit 1
        ;;
esac
