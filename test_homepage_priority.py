#!/usr/bin/env python3
"""
Test homepage priority and legal page demotion
"""

import sys
sys.path.append('.')
from sitemap_scraper import SitemapScraper, PageInfo

def test_homepage_and_legal_fixes():
    """Test that homepage is always #1 and legal pages are heavily penalized"""
    
    print("HOMEPAGE PRIORITY & LEGAL PAGE DEMOTION TEST")
    print("=" * 60)
    
    # Create scraper
    scraper = SitemapScraper("https://example.com/sitemap.xml", use_claude_api=False)
    
    # Create test pages similar to your boomcycle.com results
    test_pages = [
        # Services pages (high-scoring)
        PageInfo(url="https://example.com/services/video-production/"),
        PageInfo(url="https://example.com/services/seo-services/"),
        PageInfo(url="https://example.com/services/web-design/"),
        
        # Homepage (should be forced to #1)
        PageInfo(url="https://example.com/"),
        
        # Legal pages (should be heavily penalized)
        PageInfo(url="https://example.com/terms-and-conditions/"),
        PageInfo(url="https://example.com/privacy-policy/"),
        PageInfo(url="https://example.com/legal/"),
        
        # Normal business pages
        PageInfo(url="https://example.com/about/"),
        PageInfo(url="https://example.com/contact/"),
        PageInfo(url="https://example.com/services/"),
    ]
    
    print(f"Testing with {len(test_pages)} pages...")
    print("\nBefore fixes:")
    print("- Homepage could rank anywhere based on scoring")
    print("- Legal pages might rank highly if they got navigation bonuses")
    
    # Process pages
    print(f"\nRunning page importance calculation...")
    scored_pages = scraper.calculate_page_importance(test_pages)
    
    print(f"\nRESULTS AFTER FIXES:")
    print("=" * 40)
    
    # Check homepage is #1
    if scored_pages[0].url.endswith("example.com/"):
        print(f"SUCCESS: Homepage is ranked #1 (score: {scored_pages[0].score})")
    else:
        print(f"FAIL: Homepage not #1. Position #1 is: {scored_pages[0].url}")
    
    # Show all rankings
    print(f"\nFull ranking:")
    for i, page in enumerate(scored_pages, 1):
        url_short = page.url.replace("https://example.com", "")
        page_type = ""
        
        # Check if it's a legal page
        if any(pattern in page.url.lower() for pattern in ['terms', 'privacy', 'legal']):
            page_type = " [LEGAL]"
        elif page.url.endswith("example.com/"):
            page_type = " [HOMEPAGE]"
        elif "/services/" in page.url:
            page_type = " [SERVICE]"
            
        print(f"  {i:2d}. {page.score:6.1f} - {url_short:<30} {page_type}")
    
    # Check legal pages are penalized
    legal_pages = [p for p in scored_pages if any(pattern in p.url.lower() for pattern in ['terms', 'privacy', 'legal'])]
    if legal_pages:
        highest_legal_score = max(p.score for p in legal_pages)
        print(f"\nLegal page analysis:")
        print(f"  Highest legal page score: {highest_legal_score}")
        if highest_legal_score < 0:
            print(f"  SUCCESS: Legal pages have negative scores (heavily penalized)")
        else:
            print(f"  WARNING: Legal pages still have positive scores")
    
    return scored_pages

if __name__ == "__main__":
    test_homepage_and_legal_fixes()