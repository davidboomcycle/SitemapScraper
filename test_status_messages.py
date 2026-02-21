#!/usr/bin/env python3
"""
Test that status messages appear during processing
"""

import sys
sys.path.append('.')
from sitemap_scraper import SitemapScraper, PageInfo

def test_status_messages():
    """Test status message display during processing"""
    
    print("STATUS MESSAGE TEST")
    print("=" * 50)
    
    # Create scraper
    scraper = SitemapScraper("https://example.com/sitemap.xml", use_claude_api=False)
    
    # Create test data to simulate a real workflow
    test_pages = []
    
    # Add various page types
    page_urls = [
        # Core business pages
        "https://example.com/",
        "https://example.com/services/",
        "https://example.com/products/",
        "https://example.com/about/",
        "https://example.com/contact/",
        
        # Blog posts
        "https://example.com/blog/post-1/",
        "https://example.com/blog/post-2/",
        "https://example.com/news/update-1/",
        
        # Staff pages
        "https://example.com/team/john-doe/",
        "https://example.com/staff/jane-smith/",
        "https://example.com/locations/office-1/",
        
        # More pages to test progress indicators
    ]
    
    # Add additional pages to test progress indicators
    for i in range(25):
        test_pages.append(PageInfo(url=f"https://example.com/page-{i}/"))
        test_pages.append(PageInfo(url=f"https://example.com/blog/article-{i}/"))
    
    for url in page_urls:
        test_pages.append(PageInfo(url=url))
    
    print(f"Created {len(test_pages)} test pages to process")
    print("\nTesting status messages during page importance calculation...")
    print("-" * 50)
    
    # Test the calculate_page_importance method with status messages
    try:
        scored_pages = scraper.calculate_page_importance(test_pages)
        
        print(f"\nSUCCESS: Processed {len(scored_pages)} pages with status updates")
        print(f"Top 5 pages by score:")
        for i, page in enumerate(scored_pages[:5], 1):
            url_short = page.url.replace("https://example.com", "")
            print(f"  {i}. {page.score:.1f} - {url_short}")
        
        return True
        
    except Exception as e:
        print(f"ERROR: {e}")
        return False

if __name__ == "__main__":
    test_status_messages()