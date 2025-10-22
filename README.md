# social_link_pool_v2 (Multi-platform starter with Playwright)

## Overview
This project collects **low-engagement English posts** across Twitter (snscrape), Instagram and TikTok (Playwright + login).
It filters out posts containing NSFW keywords and exports results to `data/social_links.csv`.

## Quickstart
1. Create and activate virtualenv:
   ```bash
   python -m venv venv
   source venv/bin/activate   # or `venv\\Scripts\\activate` on Windows PowerShell
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```
3. Copy `.env.example` to `.env` and paste your session cookies for Instagram and TikTok.
4. Edit `config.json` if needed (keywords, limits, thresholds).
5. Run:
   ```bash
   python sample_run.py
   ```
   or
   ```bash
   python main.py
   ```

## Notes on login
- Provide cookies as `NAME=VALUE; NAME2=VALUE2` in `.env` (see `.env.example`).
- Playwright will inject cookies into the browser context for the given platform domain.

## Hosting
- For Playwright use a VPS or Render with Playwright support. GitHub Actions can also run Playwright with setup steps.

## License

MIT

