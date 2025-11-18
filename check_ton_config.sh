#!/bin/bash

echo "🔍 Проверка конфигурации TON Connect..."
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check backend .env
echo "📁 Проверка backend/.env..."
if [ -f "backend/.env" ]; then
    if grep -q "PUBLIC_BASE_URL=https://" backend/.env; then
        BACKEND_URL=$(grep "PUBLIC_BASE_URL=" backend/.env | cut -d '=' -f2)
        echo -e "${GREEN}✓${NC} PUBLIC_BASE_URL: $BACKEND_URL"
    else
        echo -e "${RED}✗${NC} PUBLIC_BASE_URL не настроен или не HTTPS!"
        echo "  Установите: PUBLIC_BASE_URL=https://ваш-backend.ngrok-free.app"
    fi

    if grep -q "FRONTEND_BASE_URL=https://" backend/.env; then
        FRONTEND_URL=$(grep "FRONTEND_BASE_URL=" backend/.env | cut -d '=' -f2)
        echo -e "${GREEN}✓${NC} FRONTEND_BASE_URL: $FRONTEND_URL"
    else
        echo -e "${RED}✗${NC} FRONTEND_BASE_URL не настроен или не HTTPS!"
        echo "  Установите: FRONTEND_BASE_URL=https://ваш-frontend.ngrok-free.app"
    fi
else
    echo -e "${RED}✗${NC} backend/.env не найден!"
fi

echo ""

# Check frontend .env
echo "📁 Проверка frontend/.env..."
if [ -f "frontend/.env" ]; then
    if grep -q "VITE_MANIFEST_URL=https://" frontend/.env; then
        MANIFEST_URL=$(grep "VITE_MANIFEST_URL=" frontend/.env | cut -d '=' -f2)
        echo -e "${GREEN}✓${NC} VITE_MANIFEST_URL: $MANIFEST_URL"
    else
        echo -e "${RED}✗${NC} VITE_MANIFEST_URL не настроен или не HTTPS!"
        echo "  Установите: VITE_MANIFEST_URL=https://ваш-backend.ngrok-free.app/tonconnect-manifest.json"
    fi
else
    echo -e "${RED}✗${NC} frontend/.env не найден!"
fi

echo ""
echo "📝 Инструкции:"
echo "1. Запустите ngrok для backend: ngrok http 8000"
echo "2. Запустите ngrok для frontend: ngrok http 3000"
echo "3. Скопируйте HTTPS URLs из ngrok"
echo "4. Обновите backend/.env и frontend/.env"
echo "5. Перезапустите оба сервера"
echo ""

# Test manifest if backend URL is set
if [ ! -z "$BACKEND_URL" ] && [[ $BACKEND_URL == https://* ]]; then
    echo "🌐 Проверка доступности манифеста..."
    MANIFEST_URL="$BACKEND_URL/tonconnect-manifest.json"

    HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$MANIFEST_URL")

    if [ "$HTTP_CODE" = "200" ]; then
        echo -e "${GREEN}✓${NC} Манифест доступен по адресу: $MANIFEST_URL"
        echo ""
        echo "Содержимое манифеста:"
        curl -s "$MANIFEST_URL" | python3 -m json.tool 2>/dev/null || curl -s "$MANIFEST_URL"
    else
        echo -e "${RED}✗${NC} Манифест недоступен (HTTP $HTTP_CODE)"
        echo "  URL: $MANIFEST_URL"
        echo "  Убедитесь, что backend сервер запущен"
    fi
fi

echo ""
echo "✅ Проверка завершена!"
