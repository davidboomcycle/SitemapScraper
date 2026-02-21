#!/usr/bin/env python3
"""
Test the new business-first scoring logic
"""

import sys
sys.path.append('.')
from sitemap_scraper import SitemapScraper, PageInfo

def test_business_scoring():
    """Test scoring logic with example URLs from a medical practice"""
    scraper = SitemapScraper("https://example.com/sitemap.xml", use_claude_api=False)
    
    # Sample medical practice URLs - what should rank highest?
    test_urls = [
        # CORE BUSINESS - Procedures/Services (should be HIGHEST)
        "https://example.com/procedures/",
        "https://example.com/services/plastic-surgery/",
        "https://example.com/treatments/botox/",
        "https://example.com/surgery/facelift/",
        "https://example.com/specialties/cosmetic-surgery/",
        
        # BUSINESS SUPPORT - About/Contact/Pricing (should be MEDIUM)
        "https://example.com/about/",
        "https://example.com/pricing/",
        "https://example.com/contact/",
        
        # ORGANIZATIONAL - Staff/Locations (should be LOWEST)
        "https://example.com/staff/dr-smith/",
        "https://example.com/team/",
        "https://example.com/locations/main-office/",
        "https://example.com/doctors/",
        
        # BLOG POSTS (should get penalty)
        "https://example.com/blog/how-to-prepare-for-surgery/",
        "https://example.com/news/new-treatments-2024/",
    ]
    
    print("BUSINESS-FIRST SCORING TEST")
    print("=" * 60)
    print(f"{'URL':<50} {'Score':<8} {'Category'}")
    print("-" * 60)
    
    scored_pages = []
    for url in test_urls:
        page = PageInfo(url=url)
        score = scraper._calculate_page_score(page)
        scored_pages.append((page, score))
        
        # Determine category - check blog/news first since they override business keywords
        if scraper._is_blog_post(page):
            category = "BLOG/NEWS"
        elif any(kw in url.lower() for kw in ['procedure', 'service', 'treatment', 'surgery', 'specialt']):
            category = "CORE BUSINESS"
        elif any(kw in url.lower() for kw in ['about', 'pricing', 'contact']):
            category = "SUPPORT"
        elif any(kw in url.lower() for kw in ['staff', 'team', 'location', 'doctor']):
            category = "ORGANIZATIONAL"
        else:
            category = "OTHER"
            
        url_display = url.replace("https://example.com", "")
        print(f"{url_display:<50} {score:<8.1f} {category}")
    
    # Sort by score to see ranking
    scored_pages.sort(key=lambda x: x[1], reverse=True)
    
    print("\n" + "=" * 60)
    print("RANKING BY SCORE (Highest to Lowest)")
    print("=" * 60)
    
    for i, (page, score) in enumerate(scored_pages, 1):
        url_display = page.url.replace("https://example.com", "")
        print(f"{i:2d}. {score:6.1f} - {url_display}")
    
    # Validate that core business pages rank highest
    print("\n" + "=" * 60)
    print("VALIDATION RESULTS")
    print("=" * 60)
    
    top_5 = scored_pages[:5]
    core_business_in_top_5 = sum(1 for page, score in top_5 
                                if any(kw in page.url.lower() for kw in 
                                      ['procedure', 'service', 'treatment', 'surgery', 'specialt']))
    
    print(f"Core business pages in top 5: {core_business_in_top_5}/5")
    
    # Check if staff pages rank lower than service pages
    highest_staff_score = max((score for page, score in scored_pages 
                              if any(kw in page.url.lower() for kw in ['staff', 'team', 'doctor'])), 
                             default=0)
    lowest_service_score = min((score for page, score in scored_pages 
                               if any(kw in page.url.lower() for kw in 
                                     ['procedure', 'service', 'treatment', 'surgery', 'specialt'])), 
                              default=0)
    
    print(f"Highest staff page score: {highest_staff_score:.1f}")
    print(f"Lowest service page score: {lowest_service_score:.1f}")
    print(f"Services rank higher than staff: {'YES' if lowest_service_score > highest_staff_score else 'NO'}")
    
    return scored_pages

if __name__ == "__main__":
    test_business_scoring()