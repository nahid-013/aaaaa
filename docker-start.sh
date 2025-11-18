#!/bin/bash

echo "🐋 Hunt Game - Docker Startup"
echo "=============================="
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running!"
    echo "   Please start Docker Desktop and try again."
    exit 1
fi

# Check if .env exists, if not copy from .env.docker
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from .env.docker..."
    cp .env.docker .env
    echo "✅ .env file created!"
    echo ""
    echo "⚠️  ВАЖНО: Отредактируйте .env и укажите ваш TELEGRAM_BOT_TOKEN"
    echo ""
fi

# Ask user what to do
echo "Выберите действие:"
echo "1) 🚀 Запустить всё (первый запуск или пересборка)"
echo "2) ▶️  Запустить (быстрый старт)"
echo "3) 🛑 Остановить"
echo "4) 🔄 Перезапустить"
echo "5) 📊 Показать логи"
echo "6) 🧹 Очистить всё (удалить контейнеры и данные)"
echo ""
read -p "Ваш выбор (1-6): " choice

# Function to wait for services and show links
show_ready_message() {
    echo ""
    echo "⏳ Ожидание запуска сервисов..."

    # Wait for backend to be ready (max 30 seconds)
    for i in {1..30}; do
        if curl -s http://localhost:8000/health > /dev/null 2>&1; then
            break
        fi
        echo "   Ждём backend... ($i/30)"
        sleep 1
    done

    echo ""
    echo "╔════════════════════════════════════════════════════════╗"
    echo "║                                                        ║"
    echo "║           ✅ Hunt Game успешно запущен!                ║"
    echo "║                                                        ║"
    echo "╚════════════════════════════════════════════════════════╝"
    echo ""
    echo "🌐 Откройте приложение в браузере:"
    echo ""
    echo "   👉  http://localhost:3000"
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "📚 Дополнительные ссылки:"
    echo "   📡 Backend API: http://localhost:8000"
    echo "   📋 API Docs:    http://localhost:8000/api/v1/docs"
    echo ""
    echo "🛠️  Полезные команды:"
    echo "   📊 Логи:        docker-compose logs -f"
    echo "   🛑 Остановить:  docker-compose down"
    echo "   🔄 Перезапуск:  docker-compose restart"
    echo ""

    # Ask if user wants to open browser
    read -p "🌐 Открыть браузер автоматически? (y/n): " open_browser
    if [ "$open_browser" = "y" ] || [ "$open_browser" = "Y" ]; then
        echo "🚀 Открываю браузер..."
        if [[ "$OSTYPE" == "darwin"* ]]; then
            open http://localhost:3000
        elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
            xdg-open http://localhost:3000 2>/dev/null || echo "❌ Не удалось открыть браузер автоматически"
        elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
            start http://localhost:3000
        fi
    fi
}

case $choice in
    1)
        echo ""
        echo "🔨 Пересборка и запуск..."
        docker-compose down
        docker-compose build --no-cache
        docker-compose up -d
        show_ready_message
        ;;
    2)
        echo ""
        echo "▶️  Запуск..."
        docker-compose up -d
        show_ready_message
        ;;
    3)
        echo ""
        echo "🛑 Остановка..."
        docker-compose down
        echo "✅ Остановлено!"
        ;;
    4)
        echo ""
        echo "🔄 Перезапуск..."
        docker-compose restart
        show_ready_message
        ;;
    5)
        echo ""
        echo "📊 Логи (Ctrl+C для выхода):"
        docker-compose logs -f
        ;;
    6)
        echo ""
        echo "⚠️  ВНИМАНИЕ: Это удалит все контейнеры и данные!"
        read -p "Вы уверены? (yes/no): " confirm
        if [ "$confirm" = "yes" ]; then
            echo "🧹 Очистка..."
            docker-compose down -v
            docker system prune -f
            echo "✅ Очищено!"
        else
            echo "❌ Отменено"
        fi
        ;;
    *)
        echo "❌ Неверный выбор"
        exit 1
        ;;
esac
