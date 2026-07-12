#!/usr/bin/env pwsh
<#
.SYNOPSIS
    KrishiMitra AI — GitHub Push Script
    Run this script from inside the KrishiMitra/ folder after installing Git.

.INSTRUCTIONS
    1. Install Git from https://git-scm.com/download/win
    2. Open a new terminal (PowerShell or Git Bash)
    3. cd to this KrishiMitra folder
    4. Run:  .\push_to_github.ps1
#>

$REPO_URL = "https://github.com/sarthakbehera2007/Krishimitra.ai.git"
$BRANCH   = "main"

Write-Host "🌾 KrishiMitra AI — GitHub Push Script" -ForegroundColor Green
Write-Host "Repository: $REPO_URL" -ForegroundColor Cyan

# ── Init git if not already
if (-not (Test-Path ".git")) {
    Write-Host "Initializing git repository..." -ForegroundColor Yellow
    git init
    git branch -M main
}

# ── Configure git (update with your details)
git config user.email "sarthakbehera2007@gmail.com"
git config user.name  "Sarthak Behera"

# ── Add remote
$remotes = git remote
if ($remotes -notcontains "origin") {
    git remote add origin $REPO_URL
} else {
    git remote set-url origin $REPO_URL
}

# ── Stage ALL files
git add -A

# ── Commit
$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm"
git commit -m "feat: Complete KrishiMitra AI — IBM Granite 4.0 multi-agent farming advisor

🌾 FULL PROJECT — IBM SkillsBuild AICTE 2026

## Backend (FastAPI + Python 3.11)
- 13 autonomous AI agents (Intent, Crop, Disease, Weather, Soil, Fertilizer, Pest, Irrigation, Market, Schemes, Sustainability, Profile, Fusion)
- IBM Granite 4.0 8B Instruct via watsonx.ai
- RAG pipeline with ChromaDB + IBM Slate embeddings
- JWT authentication, role-based access
- MongoDB + Redis + ChromaDB services
- 10 API route modules (auth, chat, farmers, weather, disease, crops, market, schemes, soil, reports)

## Frontend (React 18 + Vite + Tailwind CSS)
- 9 full pages: Dashboard, Chat, Disease Detection, Crop Advisor, Weather, Market, Schemes, Soil, Profile
- Multilingual: English, Hindi (हिंदी), Odia (ଓଡ଼ିଆ)
- Dark mode, responsive design
- Recharts data visualization
- Zustand state management

## IBM Technologies
- IBM Granite 4.0 8B Instruct (primary LLM)
- IBM watsonx.ai (model hosting & inference)
- IBM Slate 125M embeddings (RAG)
- LangFlow visual workflow orchestration

## DevOps
- Docker + Docker Compose (full stack)
- GitHub Actions CI/CD pipeline
- Nginx reverse proxy

Built: $timestamp"

# ── Push to GitHub
Write-Host "`nPushing to GitHub..." -ForegroundColor Yellow
git push -u origin $BRANCH --force

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✅ SUCCESS! KrishiMitra AI pushed to GitHub!" -ForegroundColor Green
    Write-Host "🔗 View at: https://github.com/sarthakbehera2007/Krishimitra.ai" -ForegroundColor Cyan
} else {
    Write-Host "`n❌ Push failed. You may need to authenticate." -ForegroundColor Red
    Write-Host "Run: git config --global credential.helper manager" -ForegroundColor Yellow
    Write-Host "Then run this script again." -ForegroundColor Yellow
}
