<#
.SYNOPSIS
    Reddit Music Scraper - Yearly Update (Windows Wrapper)

    DESCRIPTION:
    Thin wrapper around refresh_year_subreddits.py, which reads all subreddit
    lists and configuration from subreddit_config.py.
#>

$Host.UI.RawUI.WindowTitle = "reddit-scraper-yearly-update"
Write-Host "Starting Reddit Scraper (Yearly Update)..." -ForegroundColor Cyan
Set-Location $PSScriptRoot

python refresh_year_subreddits.py @args 2>&1 |
    Tee-Object -FilePath "reddit_scraper_yearly_update.log"

$exitCode = $LASTEXITCODE
Write-Host "Yearly Update Finished (exit code: $exitCode)."
pause
exit $exitCode
