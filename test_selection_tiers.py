import pytest

from scraper_gui import ScraperGUI
from sitemap_scraper import PageInfo


class ValueStub:
    def __init__(self, value):
        self.value = value

    def get(self):
        return self.value


class ScraperStub:
    @staticmethod
    def _is_blog_post(page):
        return page.is_post


def make_gui(choice, custom_limit="10"):
    gui = ScraperGUI.__new__(ScraperGUI)
    gui.radio_var = ValueStub(choice)
    gui.num_pages_entry = ValueStub(custom_limit)
    gui.active_scraper = ScraperStub()
    gui.analyzed_pages = [
        PageInfo(f"https://example.com/page-{index}", is_post=index >= 600)
        for index in range(750)
    ]
    return gui


@pytest.mark.parametrize(
    ("choice", "expected_count"),
    [(0, 10), (100, 100), (500, 500), (-1, 600), (-2, 750)],
)
def test_selection_tiers(choice, expected_count):
    pages, _description = make_gui(choice).get_selected_target_pages()
    assert len(pages) == expected_count


def test_custom_top_page_count_is_still_supported():
    pages, description = make_gui(0, custom_limit="37").get_selected_target_pages()
    assert len(pages) == 37
    assert description == "TOP 37 PRIORITY PAGES"

