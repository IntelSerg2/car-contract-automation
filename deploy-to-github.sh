#!/bin/bash

# =============================================================================
# Скрипт для загрузки проекта на GitHub
# =============================================================================

set -e  # Выход при любой ошибке

echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║  🚀 ЗАГРУЗКА ПРОЕКТА НА GITHUB                                     ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# =============================================================================
# ШАГ 1: Проверка требований
# =============================================================================

echo -e "${BLUE}ШАГ 1: Проверка требований...${NC}"
echo ""

# Проверить git
if ! command -v git &> /dev/null; then
    echo -e "${RED}❌ Git не установлен!${NC}"
    echo "Установите git: https://git-scm.com/download"
    exit 1
fi
echo -e "${GREEN}✅ Git установлен: $(git --version)${NC}"

# Проверить GitHub CLI
if command -v gh &> /dev/null; then
    echo -e "${GREEN}✅ GitHub CLI установлен: $(gh --version)${NC}"
    HAS_GH=true
else
    echo -e "${YELLOW}⚠️  GitHub CLI не установлен (опционально)${NC}"
    echo "   Установите: brew install gh (macOS) или sudo apt install gh (Linux)"
    HAS_GH=false
fi

echo ""

# =============================================================================
# ШАГ 2: Получить информацию от пользователя
# =============================================================================

echo -e "${BLUE}ШАГ 2: Введите информацию для GitHub${NC}"
echo ""

read -p "📝 GitHub username (например: john-doe): " GITHUB_USERNAME

if [ -z "$GITHUB_USERNAME" ]; then
    echo -e "${RED}❌ Username не может быть пустым!${NC}"
    exit 1
fi

read -p "📧 GitHub email: " GITHUB_EMAIL

if [ -z "$GITHUB_EMAIL" ]; then
    echo -e "${RED}❌ Email не может быть пустым!${NC}"
    exit 1
fi

REPO_NAME="car-contract-automation"

echo ""
echo -e "${BLUE}Информация для загрузки:${NC}"
echo "  Username: $GITHUB_USERNAME"
echo "  Email: $GITHUB_EMAIL"
echo "  Repository: $REPO_NAME"
echo ""

# =============================================================================
# ШАГ 3: Настроить git конфигурацию
# =============================================================================

echo -e "${BLUE}ШАГ 3: Настройка git...${NC}"

git config --global user.email "$GITHUB_EMAIL"
git config --global user.name "$GITHUB_USERNAME"

echo -e "${GREEN}✅ Git конфигурирован${NC}"
echo ""

# =============================================================================
# ШАГ 4: Загрузить на GitHub
# =============================================================================

echo -e "${BLUE}ШАГ 4: Загрузка на GitHub...${NC}"
echo ""

if [ "$HAS_GH" = true ]; then
    # Способ 1: С GitHub CLI
    echo -e "${YELLOW}Используется GitHub CLI для создания репозитория...${NC}"
    echo ""
    echo "Вам нужно:"
    echo "1. Авторизоваться в GitHub (если еще не авторизованы)"
    echo "2. Разрешить доступ этому приложению"
    echo ""
    
    # Проверить авторизацию
    if ! gh auth status &> /dev/null; then
        echo -e "${YELLOW}Требуется авторизация в GitHub...${NC}"
        gh auth login
    fi
    
    # Создать репозиторий и загрузить
    gh repo create "$REPO_NAME" \
        --source=. \
        --remote=origin \
        --push \
        --public \
        --description "Multi-agent system for automating car purchase agreement creation" \
        --homepage "https://github.com/$GITHUB_USERNAME/$REPO_NAME"
    
    REPO_URL="https://github.com/$GITHUB_USERNAME/$REPO_NAME"
    
else
    # Способ 2: Ручной способ
    echo -e "${YELLOW}GitHub CLI не найден. Используется ручной способ...${NC}"
    echo ""
    echo -e "${YELLOW}⚠️  ВАЖНО: Выполните эти шаги в браузере:${NC}"
    echo ""
    echo "1. Откройте: https://github.com/new"
    echo "2. Repository name: $REPO_NAME"
    echo "3. Description: Multi-agent system for automating car purchase agreements"
    echo "4. Visibility: Public"
    echo "5. Нажмите 'Create repository'"
    echo ""
    read -p "Нажмите Enter когда создадите репозиторий на GitHub..."
    
    REPO_URL="https://github.com/$GITHUB_USERNAME/$REPO_NAME"
    
    echo ""
    echo -e "${YELLOW}Загружаю локальный код...${NC}"
    
    git remote add origin "$REPO_URL.git" 2>/dev/null || true
    git branch -M main
    git push -u origin main
fi

echo ""
echo -e "${GREEN}✅ Репозиторий загружен на GitHub!${NC}"
echo ""

# =============================================================================
# ШАГ 5: Итоги
# =============================================================================

echo -e "${BLUE}ШАГ 5: Итоговая информация${NC}"
echo ""
echo -e "${GREEN}✅ ВСЁ ГОТОВО!${NC}"
echo ""
echo "📍 Ваш репозиторий находится здесь:"
echo "   ${BLUE}$REPO_URL${NC}"
echo ""
echo "🔗 Быстрые ссылки:"
echo "   📌 Главная: $REPO_URL"
echo "   📝 Issues: $REPO_URL/issues"
echo "   🔀 Pull Requests: $REPO_URL/pulls"
echo "   ⚙️  Settings: $REPO_URL/settings"
echo ""
echo "📚 Документация:"
echo "   📖 Основное: $REPO_URL#readme"
echo "   🗺️  План: $REPO_URL/blob/main/NEXT_STEPS.md"
echo "   👨‍💻 Разработка: $REPO_URL/blob/main/CONTRIBUTING.md"
echo ""
echo "🚀 Следующие шаги:"
echo "   1. Настроить GitHub Settings (по желанию)"
echo "   2. Создать ветку 'develop' для разработки"
echo "   3. Начать разработку первого агента"
echo ""
echo "💡 Советы:"
echo "   - Используйте branches для новых фич (feature/*, bugfix/*)"
echo "   - Пишите хорошие commit messages"
echo "   - Регулярно push'ьте изменения"
echo "   - Используйте Pull Requests для code review"
echo ""

# =============================================================================
# ШАГ 6: Дополнительная настройка (опционально)
# =============================================================================

echo -e "${BLUE}ШАГ 6: Дополнительная настройка (опционально)${NC}"
echo ""

read -p "Создать ветку 'develop' для разработки? (y/n): " CREATE_DEVELOP

if [ "$CREATE_DEVELOP" = "y" ] || [ "$CREATE_DEVELOP" = "Y" ]; then
    git checkout -b develop
    git push -u origin develop
    echo -e "${GREEN}✅ Ветка 'develop' создана${NC}"
fi

echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║  ✅ ПРОЕКТ УСПЕШНО ЗАГРУЖЕН НА GITHUB!                             ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════════════╝${NC}"
echo ""

# =============================================================================
