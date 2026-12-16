# Sitemap Scraper

Intelligent sitemap-based web scraper that analyzes page importance and extracts content from the most valuable pages on any website. Includes special support for Shopify and other e-commerce platforms.

## Features

- **Sitemap Parsing** - Automatically discovers and parses sitemap.xml files, including sitemap index files with multiple sub-sitemaps
- **Intelligent Page Scoring** - Business-first algorithm ranks pages by importance (services, about, contact) over blog posts and low-value pages
- **Homepage Navigation Analysis** - Extracts main navigation links to boost priority of linked pages
- **Shopify / E-commerce Mode** - Skips individual product pages while keeping collections, blog articles, and core business pages
- **AI-Powered Analysis** (optional) - Uses Codex with your signed-in ChatGPT plan by default, with Claude API as a legacy option
- **GUI Application** - Full desktop GUI built with CustomTkinter for easy point-and-click operation
- **CLI Mode** - Command-line interface for scripting and automation
- **Cancel Support** - Stop a scrape mid-run without losing already-collected data
- **Content Extraction** - Cleans HTML to readable text, outputs consolidated Markdown files
- **Efficient AI Batching** - Uses one low-effort Codex classification pass over the strongest candidates instead of one call per sitemap URL
- **Claude API Cost Controls** - Shows estimated costs and spending limits when the usage-billed Claude option is selected

## Installation

```bash
pip install -r requirements.txt
```

### Requirements

- Python 3.8+
- `requests` - HTTP client
- `beautifulsoup4` - HTML parsing
- `brotli` - Brotli decompression for compressed sitemaps
- Codex CLI signed in with ChatGPT - recommended for subscription-backed AI features
- `anthropic` - optional, only for the usage-billed Claude API mode

For the GUI, also install:

```bash
pip install -r gui_requirements.txt
```

## Usage

### GUI Mode

```bash
python scraper_gui.py
```

1. Enter a website URL (e.g., `example.com`)
2. Set the target page count and choose Codex, Claude API, or AI off
3. Enable **Shopify Mode** for e-commerce sites to skip product pages
4. Click **Start Analysis & Preview**
5. Choose Top 10/custom, Top 100, Top 500, Core Pages Only, or Everything
6. Review the scored page list in the preview dialog
7. Click **Proceed with Scraping** or **Cancel Scrape** to stop mid-run

### CLI Mode

```bash
python sitemap_scraper.py
```

Follow the interactive prompts to:
1. Enter a website URL
2. Confirm or correct the auto-detected site type
3. Choose whether to skip product pages (for e-commerce sites)
4. Set number of pages to scrape
5. Choose Codex, Claude API, or AI off

### Programmatic Usage

```python
from sitemap_scraper import SitemapScraper, find_sitemap_url, run_scraper

sitemap_url = find_sitemap_url("example.com")
scraper = SitemapScraper(
    sitemap_url,
    ai_provider="codex",
    shopify_mode=True,
    skip_products=True
)
results, summary = run_scraper(scraper, sitemap_url, num_pages=10, use_claude=False)
```

## Shopify Mode

When scraping Shopify or other e-commerce sites, enable Shopify Mode to:

- **Skip** individual product pages (`/products/widget-name`)
- **Keep** collection/category pages (`/collections/summer-sale`)
- **Keep** blog articles (`/blogs/news/article-title`)
- **Keep** core pages (homepage, about, contact, FAQ, etc.)
- **Skip** system pages (cart, checkout, account, admin)

This dramatically reduces scrape time on stores with thousands of products while capturing all the important business content.

## Output

- **Consolidated Markdown** - `domain_com_complete_content.md` with all scraped content
- **Business Summary** - AI-generated executive summary when Codex or Claude API is enabled
- **Scraper Log** - `scraper.log` with detailed debug information

## Building the Desktop App

```bash
pip install pyinstaller customtkinter
python build_app.py
```

This creates a standalone `.exe` in the `dist/` folder with a desktop shortcut.

## Configuration

| Option | Default | Description |
|--------|---------|-------------|
| `shopify_mode` | `False` | Enable e-commerce filtering |
| `skip_products` | `True` | Skip individual product pages (requires shopify_mode) |
| `ai_provider` | `none` in code; Codex in GUI | `codex`, `anthropic`, or `none` |
| `ai_candidate_limit` | `60` | Maximum top heuristic candidates sent in one Codex classification batch |
| `use_claude_api` | `False` | Backward-compatible switch for legacy callers |
| Target pages | `10` | Number of top-scored pages to scrape |

## Environment Variables

- Run `codex login` once to use your ChatGPT plan through Codex
- `ANTHROPIC_API_KEY` - required only for the optional Claude API mode
