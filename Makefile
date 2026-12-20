# Detect Python and virtualenv tools
ifeq ($(OS),Windows_NT)
    PYTHON = python
    AUTOPEP8 = autopep8
    ISORT = isort
    PRE_COMMIT = pre-commit
else
    VENV_BIN = $(wildcard ../.venv/bin)
    ifneq ($(VENV_BIN),)
        PYTHON = $(abspath $(VENV_BIN)/python3)
        AUTOPEP8 = $(abspath $(VENV_BIN)/autopep8)
        ISORT = $(abspath $(VENV_BIN)/isort)
        PRE_COMMIT = $(abspath $(VENV_BIN)/pre-commit)
    else
        PYTHON = python3
        AUTOPEP8 = autopep8
        ISORT = isort
        PRE_COMMIT = pre-commit
    endif
endif

PY_FILES = subreddit_config.py subreddit_config_test.py refresh_year_subreddits.py reddit_scraper_tests.py reddit_analytics.py reddit_analytics_test.py merge_reddit_logs.py merge_reddit_logs_test.py sync_to_ytmusic.py sync_to_ytmusic_test.py
YEAR ?= 2026

.PHONY: help run dry-run merge yt-match yt-grade yt-upload report test test-auth format clean

help:
	@echo "========================================================="
	@echo "Reddit Scraper Automation Console"
	@echo "========================================================="
	@echo "Scraping:"
	@echo "  make run        - Run yearly Reddit scrape via refresh_year_subreddits.py"
	@echo "  make dry-run    - Preview active subreddit list and command without scraping"
	@echo "  make merge      - Merge raw YEAR logs into db/new_YEAR"
	@echo "  make yt-match   - Match db/new_YEAR entries against YouTube Music"
	@echo "  make yt-grade   - Grade scored YEAR matches and update manual labels DB"
	@echo "  make yt-upload  - Upload passing YEAR tracks and albums to YouTube Music"
	@echo "  make report     - Consolidate scrape_history.tsv and regenerate reports/plots"
	@echo ""
	@echo "Maintenance:"
	@echo "  make test       - Run offline unit tests"
	@echo "  make test-auth  - Smoke-test Reddit API credentials (1 post, read-only)"
	@echo "  make format     - Format Python files (2-space indent, Google isort)"
	@echo "  make clean      - Remove caches and temporary files"
	@echo "========================================================="

run:
	@echo "Starting Reddit Scraper (Yearly Update)..."
	@$(PYTHON) refresh_year_subreddits.py

dry-run:
	@$(PYTHON) refresh_year_subreddits.py --dry-run

merge:
	@$(PYTHON) merge_reddit_logs.py --year $(YEAR)

yt-match:
	@$(PYTHON) sync_to_ytmusic.py --phase match --year $(YEAR)

yt-grade:
	@$(PYTHON) sync_to_ytmusic.py --phase grade --year $(YEAR)

yt-upload:
	@$(PYTHON) sync_to_ytmusic.py --phase upload --year $(YEAR)

report:
	@$(PYTHON) reddit_analytics.py

test:
	@echo "Running Reddit Scraper unit tests..."
	@$(PYTHON) reddit_scraper_tests.py
	@$(PYTHON) subreddit_config_test.py
	@$(PYTHON) reddit_analytics_test.py
	@$(PYTHON) merge_reddit_logs_test.py
	@$(PYTHON) sync_to_ytmusic_test.py

test-auth:
	@$(PYTHON) -c "import praw, secret; r = praw.Reddit(client_id=secret.CLIENT, client_secret=secret.SECRET, user_agent=secret.APPNAME); posts = list(r.subreddit('indieheads').top(time_filter='year', limit=1)); print('REDDIT AUTH OK! Sample:', posts[0].title[:60] if posts else 'no posts')"

format:
	@echo "Formatting code with AUTOPEP8 & ISORT (2-space indent)..."
	-@$(AUTOPEP8) -i --indent-size=2 --max-line-length=80 $(PY_FILES)
	-@$(ISORT) --profile google $(PY_FILES)
	@echo "Running pre-commit validation..."
	-@$(PRE_COMMIT) run --all-files
	@echo "Formatting completed!"

clean:
	@echo "Cleaning temporary files and cache..."
	@$(PYTHON) -c "import pathlib, shutil; [shutil.rmtree(p) for p in pathlib.Path('.').glob('__pycache__')]; [p.unlink() for p in pathlib.Path('.').glob('*.pyc')]"
	@echo "Clean completed!"
