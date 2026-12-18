import logging

from sitemap_scraper import PageInfo, SitemapScraper


def make_codex_scraper():
    scraper = SitemapScraper.__new__(SitemapScraper)
    scraper.sitemap_url = "https://example.com/sitemap.xml"
    scraper.ai_provider = "codex"
    scraper.ai_available = True
    scraper.ai_candidate_limit = 10
    scraper.logger = logging.getLogger("test_codex_provider")
    return scraper


def test_extract_json_response_handles_fenced_output():
    parsed = SitemapScraper._extract_json_response(
        '```json\n{"scores":[{"id":0,"adjustment":25}]}\n```'
    )
    assert parsed["scores"][0]["adjustment"] == 25


def test_codex_scores_are_batched_and_clamped():
    scraper = make_codex_scraper()
    prompts = []

    def fake_run(prompt, timeout):
        prompts.append(prompt)
        return '{"scores":[{"id":0,"adjustment":90},{"id":1,"adjustment":-20}]}'

    scraper._run_codex_prompt = fake_run
    pages = [
        PageInfo("https://example.com/", score=100),
        PageInfo("https://example.com/blog/post", score=80),
    ]

    scraper._apply_codex_intelligence_scores(pages)

    assert len(prompts) == 1
    assert pages[0].score == 150
    assert pages[1].score == 60


def test_codex_business_summary_uses_selected_provider():
    scraper = make_codex_scraper()
    scraper._run_codex_prompt = lambda prompt, timeout: "A concise business summary."
    page = PageInfo("https://example.com/", score=100)
    results = {page.url: {"content": "Example Company provides consulting services."}}

    summary = scraper.generate_business_summary([page], results)

    assert summary == "A concise business summary."

