# Sitemap Scraper

Intelligent sitemap-based web scraper that analyzes page importance and extracts content from the most valuable pages on any website. Includes special support for Shopify and other e-commerce platforms.

## Features

- **Sitemap Parsing** - Automatically discovers and parses sitemap.xml files, including sitemap index files with multiple sub-sitemaps
- **Intelligent Page Scoring** - Business-first algorithm ranks pages by importance (services, about, contact) over blog posts and low-value pages
- **Homepage Navigation Analysis** - Extracts main navigation links to boost priority of linked pages
- **Shopify / E-commerce Mode** - Skips individual product pages while keeping collections, blog articles, and core business pages
- **AI-Powered Analysis** (optional) - Uses Claude API for smarter page importance scoring and business summary generation
- **GUI Application** - Full desktop GUI built with CustomTkinter for easy point-and-click operation
- **CLI Mode** - Command-line interface for scripting and automation
- **Cancel Support** - Stop a scrape mid-run without losing already-collected data
- **Content Extraction** - Cleans HTML to readable text, outputs consolidated Markdown files
- **Cost Estimation** - Shows estimated Claude API costs before running, with hard spending limits

## Installation

```bash
pip install -r requirements.txt
```

### Requirements

- Python 3.8+
- `requests` - HTTP client
- `beautifulsoup4` - HTML parsing
- `brotli` - Brotli decompression for compressed sitemaps
- `anthropic` - Claude API (optional, for AI features)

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
2. Set target page count and toggle Claude API
3. Enable **Shopify Mode** for e-commerce sites to skip product pages
4. Click **Start Analysis & Preview**
5. Review the scored page list in the preview dialog
6. Click **Proceed with Scraping** or **Cancel Scrape** to stop mid-run

### CLI Mode

```bash
python sitemap_scraper.py
```

Follow the interactive prompts to:
1. Enter a website URL
2. Confirm or correct the auto-detected site type
3. Choose whether to skip product pages (for e-commerce sites)
4. Set number of pages to scrape
5. Optionally enable Claude API

### Programmatic Usage

```python
from sitemap_scraper import SitemapScraper, find_sitemap_url, run_scraper

sitemap_url = find_sitemap_url("example.com")
scraper = SitemapScraper(
    sitemap_url,
    use_claude_api=False,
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
- **Business Summary** - AI-generated executive summary (when Claude API is enabled)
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
| `use_claude_api` | `False` | Enable AI-powered scoring and summaries |
| Target pages | `10` | Number of top-scored pages to scrape |

## Environment Variables

- `ANTHROPIC_API_KEY` - Required for Claude API features
