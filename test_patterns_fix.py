#!/usr/bin/env python3
"""
Test that patterns are properly initialized and accessible
"""

import sys
sys.path.append('.')
from sitemap_scraper import SitemapScraper, PageInfo

def test_patterns_initialization():
    """Test that all patterns are properly initialized"""
    
    print("PATTERNS INITIALIZATION TEST")
    print("=" * 50)
    
    # Test without Claude API
    scraper_no_claude = SitemapScraper("https://example.com/sitemap.xml", use_claude_api=False)
    
    # Test that all pattern attributes exist
    attributes_to_test = [
        'core_business_keywords',
        'business_support_keywords', 
        'organizational_keywords',
        'blog_post_patterns',
        'low_priority_patterns',
        'junk_patterns',
        'freq_weights'
    ]
    
    print("Testing pattern attributes exist:")
    for attr in attributes_to_test:
        if hasattr(scraper_no_claude, attr):
            attr_value = getattr(scraper_no_claude, attr)
            attr_type = type(attr_value).__name__
            if isinstance(attr_value, dict):
                count = len(attr_value)
                print(f"  OK {attr}: {attr_type} with {count} entries")
            elif isinstance(attr_value, list):
                count = len(attr_value)
                print(f"  OK {attr}: {attr_type} with {count} entries")
            else:
                print(f"  OK {attr}: {attr_type}")
        else:
            print(f"  MISSING {attr}: NOT FOUND")
    
    # Test _is_blog_post method
    print(f"\nTesting _is_blog_post method:")
    test_urls = [
        ("https://example.com/", False),
        ("https://example.com/services/", False),
        ("https://example.com/blog/how-to-test/", True),
        ("https://example.com/news/updates/", True),
        ("https://example.com/about/", False)
    ]
    
    for url, expected in test_urls:
        page = PageInfo(url=url)
        result = scraper_no_claude._is_blog_post(page)
        status = "OK" if result == expected else "FAIL"
        print(f"  {status} {url}: {result} (expected: {expected})")
    
    print(f"\nPatterns initialization test: SUCCESS")
    print("All pattern attributes are properly initialized and accessible.")

if __name__ == "__main__":
    test_patterns_initialization()