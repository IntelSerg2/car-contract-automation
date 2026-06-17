# 🚀 Инструкция по загрузке проекта на GitHub

## Способ 1: Создание нового репозитория (Рекомендуется)

### Шаг 1: Создать репозиторий на GitHub

1. Перейти на [github.com](https://github.com)
2. Нажать кнопку **"New repository"** (зеленая кнопка с плюсом)
3. Заполнить форму:
   - **Repository name:** `car-contract-automation`
   - **Description:** `Multi-agent system for automating car purchase agreement creation`
   - **Visibility:** Public (или Private если нужно)
   - **Initialize with:** ❌ Не выбирайте ничего (README, .gitignore, License)
4. Нажать **"Create repository"**

### Шаг 2: Инициализировать git локально

```bash
# Перейти в папку проекта
cd car-contract-automation

# Инициализировать git
git init

# Добавить все файлы
git add .

# Сделать первый commit
git commit -m "Initial commit: Project structure and documentation"

# Добавить remote репозиторий (замените USERNAME на ваше имя)
git remote add origin https://github.com/USERNAME/car-contract-automation.git

# Создать и переключиться на main ветку
git branch -M main

# Отправить на GitHub
git push -u origin main
```

### Шаг 3: Проверить результат

```bash
# Проверить remote
git remote -v

# Проверить статус
git status
```

## Способ 2: Использование GitHub CLI (Быстрый способ)

### Установка GitHub CLI

```bash
# macOS
brew install gh

# Ubuntu/Debian
sudo apt install gh

# Или скачать отсюда: https://github.com/cli/cli/releases
```

### Создание репозитория

```bash
# Авторизоваться в GitHub
gh auth login

# Перейти в папку проекта
cd car-contract-automation

# Инициализировать git
git init

# Создать репозиторий на GitHub
gh repo create car-contract-automation \
  --source=. \
  --remote=origin \
  --push \
  --public \
  --description "Multi-agent system for automating car purchase agreements"
```

## Способ 3: Через веб-интерфейс GitHub

1. Нажать **"Upload files"** на странице нового репозитория
2. Перетащить все файлы из папки
3. Написать commit message: "Initial commit"
4. Нажать "Commit changes"

> ⚠️ Это медленнее и не рекомендуется для большого количества файлов

## ✅ После загрузки

### Проверить репозиторий

```bash
# Посетить страницу репозитория
https://github.com/USERNAME/car-contract-automation
```

### Включить дополнительные функции GitHub

1. **Settings → General**
   - [x] Issues
   - [x] Projects
   - [x] Wiki
   - [x] Discussions

2. **Settings → Pages**
   - Для документации (опционально)

3. **Settings → Branches**
   - Установить `main` как default branch
   - Требовать pull request reviews

4. **Settings → Actions**
   - Включить GitHub Actions для CI/CD

### Создать ветки

```bash
# Создать develop ветку
git checkout -b develop
git push -u origin develop

# Установить как default (опционально)
# На GitHub: Settings → Branches → Default branch → выбрать develop
```

## 📋 Проверочный список

- [x] Репозиторий создан на GitHub
- [x] Все файлы проекта загружены
- [x] README видим на главной странице
- [x] .gitignore работает правильно
- [x] Лицензия установлена
- [x] Описание репозитория заполнено
- [x] Topics добавлены (tags)

## 🏷️ Рекомендуемые Topics/Tags

На странице репозитория в разделе "About" добавить:
- `python`
- `ai`
- `claude`
- `multi-agent`
- `automation`
- `document-processing`
- `ocr`

## 🔐 Защита веток (опционально)

```bash
# Требовать pull requests для merge в main
# Settings → Branches → Add rule → Branch name pattern: main
# Require pull request reviews before merging
# Require status checks to pass
```

## 🚀 Далее: CI/CD с GitHub Actions

### Создать файл `.github/workflows/ci.yml`

```yaml
name: CI

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      run: pytest tests/
    
    - name: Run linting
      run: |
        pip install flake8
        flake8 .
```

## 📚 Дополнительные ресурсы

- [GitHub Docs](https://docs.github.com)
- [Git Cheat Sheet](https://github.github.com/training-kit/downloads/github-git-cheat-sheet.pdf)
- [GitHub CLI Docs](https://cli.github.com/manual)

## 💡 Советы

1. **Регулярно коммитьте:** Маленькие, логические commits легче отследить
2. **Пишите хорошие commit messages:** 
   ```
   Add feature X (good)
   fix (bad)
   ```
3. **Используйте pull requests:** Даже для личных проектов
4. **Код review:** Попросите других посмотреть ваш код

## ❓ Решение проблем

### "fatal: not a git repository"
```bash
git init
```

### "permission denied" при push
```bash
# Проверить SSH ключи
ssh -T git@github.com

# Или использовать HTTPS с token
git remote set-url origin https://github.com/USERNAME/repo.git
```

### "everything up-to-date"
```bash
# Убедитесь, что вы на правильной ветке
git branch

# Проверьте статус
git status
```

---

**Готово! Ваш проект теперь на GitHub 🎉**
