#!/usr/bin/env python3
"""
Test homepage-driven scoring logic
"""

import sys
sys.path.append('.')
from sitemap_scraper import SitemapScraper, PageInfo

def test_homepage_driven_scoring():
    """Test that services matching homepage content rank higher"""
    
    print("HOMEPAGE-DRIVEN SCORING TEST")
    print("=" * 60)
    
    # Create scraper (note: won't actually fetch homepage in this test)
    scraper = SitemapScraper("https://boomcycle.com/sitemap.xml", use_claude_api=False)
    
    # Simulate what would be extracted from BoomCycle homepage
    # (Your homepage probably emphasizes SEO, web design, marketing)
    scraper.homepage_core_terms = [
        'seo', 'search-engine-optimization', 'web-design', 'digital-marketing',
        'google-ads', 'ppc', 'marketing', 'website', 'optimization'
    ]
    
    print(f"Simulated homepage core terms: {', '.join(scraper.homepage_core_terms[:5])}...")
    
    # Create test pages based on your actual BoomCycle services
    test_pages = [
        # Homepage (should always be #1)
        PageInfo(url="https://boomcycle.com/"),
        
        # Core services that SHOULD rank high (match homepage terms)
        PageInfo(url="https://boomcycle.com/services/seo-services/"),
        PageInfo(url="https://boomcycle.com/services/web-design/"),
        PageInfo(url="https://boomcycle.com/services/google-ads-management/"),
        PageInfo(url="https://boomcycle.com/services/digital-marketing/"),
        
        # Secondary services (might not match homepage terms as strongly)
        PageInfo(url="https://boomcycle.com/services/video-production/"),
        PageInfo(url="https://boomcycle.com/services/social-media-management/"),
        
        # Support pages
        PageInfo(url="https://boomcycle.com/about/"),
        PageInfo(url="https://boomcycle.com/contact/"),
    ]
    
    print(f"\nTesting {len(test_pages)} pages with homepage-driven scoring...")
    
    # Score pages individually to see the effect
    for page in test_pages:
        page.score = scraper._calculate_page_score(page)
    
    # Sort by score
    test_pages.sort(key=lambda p: p.score, reverse=True)
    
    print(f"\nRESULTS:")
    print("=" * 60)
    
    for i, page in enumerate(test_pages, 1):
        url_short = page.url.replace("https://boomcycle.com", "")
        
        # Check if it matches homepage terms
        homepage_match = any(term in page.url.lower() for term in scraper.homepage_core_terms)
        bonus_indicator = " [HOMEPAGE MATCH]" if homepage_match else ""
        
        print(f"  {i:2d}. {page.score:6.1f} - {url_short:<35} {bonus_indicator}")
    
    # Validation
    print(f"\n" + "=" * 60)
    print("VALIDATION:")
    
    # Check if SEO services ranks higher than video production
    seo_page = next((p for p in test_pages if 'seo-services' in p.url), None)
    video_page = next((p for p in test_pages if 'video-production' in p.url), None)
    
    if seo_page and video_page:
        print(f"SEO Services score: {seo_page.score}")
        print(f"Video Production score: {video_page.score}")
        
        if seo_page.score > video_page.score:
            print("SUCCESS: SEO services ranks higher than video production!")
        else:
            print("FAIL: Video production still ranks higher than SEO services")
    
    # Check that homepage-matching pages dominate
    homepage_matches = [p for p in test_pages if any(term in p.url.lower() for term in scraper.homepage_core_terms)]
    non_matches = [p for p in test_pages if not any(term in p.url.lower() for term in scraper.homepage_core_terms)]
    
    if homepage_matches and non_matches:
        avg_match_score = sum(p.score for p in homepage_matches) / len(homepage_matches)
        avg_non_match_score = sum(p.score for p in non_matches) / len(non_matches)
        
        print(f"Average score for homepage-matching services: {avg_match_score:.1f}")
        print(f"Average score for non-matching services: {avg_non_match_score:.1f}")
        
        if avg_match_score > avg_non_match_score:
            print("SUCCESS: Homepage-matching services score higher on average!")
        else:
            print("FAIL: Non-matching services still score higher")

if __name__ == "__main__":
    test_homepage_driven_scoring()