# PowerShell script for uploading project to GitHub
# Run: .\deploy-to-github.ps1

Write-Host "╔════════════════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║  🚀 UPLOAD PROJECT TO GITHUB                                       ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""

# Check if running as administrator (recommended)
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")
if (-not $isAdmin) {
    Write-Host "⚠️  Note: Running without admin privileges. Some features may not work." -ForegroundColor Yellow
}

# =============================================================================
# STEP 1: Check Requirements
# =============================================================================

Write-Host "STEP 1: Checking requirements..." -ForegroundColor Cyan
Write-Host ""

# Check Git
$gitVersion = git --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Git installed: $gitVersion" -ForegroundColor Green
} else {
    Write-Host "❌ Git not found!" -ForegroundColor Red
    Write-Host "Install Git from: https://git-scm.com/download"
    exit 1
}

# Check GitHub CLI
$ghVersion = gh --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ GitHub CLI installed: $ghVersion" -ForegroundColor Green
    $hasGH = $true
} else {
    Write-Host "⚠️  GitHub CLI not found (optional)" -ForegroundColor Yellow
    Write-Host "   Install: https://github.com/cli/cli/releases"
    $hasGH = $false
}

Write-Host ""

# =============================================================================
# STEP 2: Get User Information
# =============================================================================

Write-Host "STEP 2: Enter GitHub information" -ForegroundColor Cyan
Write-Host ""

$githubUsername = Read-Host "📝 GitHub username (e.g., john-doe)"
if ([string]::IsNullOrEmpty($githubUsername)) {
    Write-Host "❌ Username cannot be empty!" -ForegroundColor Red
    exit 1
}

$githubEmail = Read-Host "📧 GitHub email"
if ([string]::IsNullOrEmpty($githubEmail)) {
    Write-Host "❌ Email cannot be empty!" -ForegroundColor Red
    exit 1
}

$repoName = "car-contract-automation"
$repoUrl = "https://github.com/$githubUsername/$repoName"

Write-Host ""
Write-Host "ℹ️  Upload information:" -ForegroundColor Cyan
Write-Host "  Username: $githubUsername"
Write-Host "  Email: $githubEmail"
Write-Host "  Repository: $repoName"
Write-Host ""

# =============================================================================
# STEP 3: Configure Git
# =============================================================================

Write-Host "STEP 3: Configuring Git..." -ForegroundColor Cyan

git config --global user.email $githubEmail
git config --global user.name $githubUsername

Write-Host "✅ Git configured" -ForegroundColor Green
Write-Host ""

# =============================================================================
# STEP 4: Upload to GitHub
# =============================================================================

Write-Host "STEP 4: Uploading to GitHub..." -ForegroundColor Cyan
Write-Host ""

if ($hasGH) {
    # Method 1: Using GitHub CLI
    Write-Host "🚀 Using GitHub CLI to create repository..." -ForegroundColor Yellow
    Write-Host ""
    
    # Check authentication
    $authStatus = gh auth status 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "⚠️  GitHub authentication required..." -ForegroundColor Yellow
        gh auth login
    }
    
    # Create and upload repository
    gh repo create $repoName `
        --source=. `
        --remote=origin `
        --push `
        --public `
        --description "Multi-agent system for automating car purchase agreements"
    
} else {
    # Method 2: Manual setup
    Write-Host "📋 GitHub CLI not found. Using manual setup..." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "⚠️  IMPORTANT: Follow these steps in your browser:" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "1. Open: https://github.com/new"
    Write-Host "2. Repository name: $repoName"
    Write-Host "3. Description: Multi-agent system for automating car purchase agreements"
    Write-Host "4. Visibility: Public"
    Write-Host "5. Click 'Create repository'"
    Write-Host ""
    
    Read-Host "Press Enter when you've created the repository on GitHub"
    
    Write-Host ""
    Write-Host "🚀 Uploading local code..." -ForegroundColor Yellow
    
    git remote add origin "$repoUrl.git" 2>&1
    git branch -M main
    git push -u origin main
}

Write-Host ""
Write-Host "✅ Repository uploaded to GitHub!" -ForegroundColor Green
Write-Host ""

# =============================================================================
# STEP 5: Summary
# =============================================================================

Write-Host "STEP 5: Summary" -ForegroundColor Cyan
Write-Host ""
Write-Host "✅ ALL DONE!" -ForegroundColor Green
Write-Host ""
Write-Host "📍 Your repository is located here:" -ForegroundColor White
Write-Host "   $repoUrl" -ForegroundColor Cyan
Write-Host ""
Write-Host "🔗 Quick links:" -ForegroundColor White
Write-Host "   📌 Repository: $repoUrl"
Write-Host "   📝 Issues: $repoUrl/issues"
Write-Host "   🔀 Pull Requests: $repoUrl/pulls"
Write-Host "   ⚙️  Settings: $repoUrl/settings"
Write-Host ""
Write-Host "📚 Documentation:" -ForegroundColor White
Write-Host "   📖 Main: $repoUrl#readme"
Write-Host "   🗺️  Plan: $repoUrl/blob/main/NEXT_STEPS.md"
Write-Host "   👨‍💻 Development: $repoUrl/blob/main/CONTRIBUTING.md"
Write-Host ""
Write-Host "🚀 Next steps:" -ForegroundColor White
Write-Host "   1. Configure GitHub Settings (optional)"
Write-Host "   2. Create 'develop' branch for development"
Write-Host "   3. Start developing first agent"
Write-Host ""
Write-Host "💡 Tips:" -ForegroundColor White
Write-Host "   - Use branches for new features (feature/*, bugfix/*)"
Write-Host "   - Write good commit messages"
Write-Host "   - Push changes regularly"
Write-Host "   - Use Pull Requests for code review"
Write-Host ""

# =============================================================================
# STEP 6: Optional Additional Setup
# =============================================================================

Write-Host "STEP 6: Optional setup" -ForegroundColor Cyan
Write-Host ""

$createDevelop = Read-Host "Create 'develop' branch for development? (y/n)"

if ($createDevelop -eq "y" -or $createDevelop -eq "Y") {
    git checkout -b develop
    git push -u origin develop
    Write-Host "✅ 'develop' branch created" -ForegroundColor Green
}

Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║  ✅ PROJECT SUCCESSFULLY UPLOADED TO GITHUB!                        ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""
