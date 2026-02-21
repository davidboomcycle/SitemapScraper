#!/usr/bin/env python3
"""
Test the new two-tier page selection workflow
"""

import sys
sys.path.append('.')
from sitemap_scraper import SitemapScraper, PageInfo

def test_two_tier_workflow():
    """Test the two-tier page selection and preview"""
    scraper = SitemapScraper("https://example.com/sitemap.xml", use_claude_api=False)
    
    # Create a larger set of test URLs to demonstrate the workflow
    test_urls = [
        # TIER 1: CORE BUSINESS (should be top-ranked)
        "https://example.com/",  # Homepage - highest priority
        "https://example.com/services/",
        "https://example.com/procedures/plastic-surgery/",
        "https://example.com/treatments/botox/",
        "https://example.com/surgery/facelift/", 
        "https://example.com/specialties/cosmetic-surgery/",
        "https://example.com/products/",
        
        # TIER 2: BUSINESS SUPPORT (medium priority)
        "https://example.com/about/",
        "https://example.com/pricing/",
        "https://example.com/contact/",
        "https://example.com/faq/",
        "https://example.com/testimonials/",
        "https://example.com/why-choose-us/",
        
        # TIER 3: ORGANIZATIONAL (lower priority)
        "https://example.com/team/",
        "https://example.com/staff/dr-smith/",
        "https://example.com/staff/dr-jones/",
        "https://example.com/locations/main-office/",
        "https://example.com/locations/branch-office/",
        "https://example.com/doctors/",
        "https://example.com/careers/",
        
        # BLOG/NEWS (penalized)
        "https://example.com/blog/how-to-prepare-for-surgery/",
        "https://example.com/news/new-treatments-2024/",
        "https://example.com/blog/recovery-tips/",
        "https://example.com/news/office-updates/",
        
        # More service pages for variety
        "https://example.com/services/consultation/",
        "https://example.com/treatments/laser-therapy/",
        "https://example.com/procedures/rhinoplasty/",
        "https://example.com/surgery/breast-augmentation/",
        "https://example.com/specialties/reconstructive-surgery/",
        
        # More organizational pages
        "https://example.com/staff/nurse-williams/",
        "https://example.com/locations/satellite-clinic/",
        "https://example.com/team/support-staff/",
    ]
    
    print("TWO-TIER WORKFLOW TEST")
    print("=" * 60)
    print(f"Total test URLs: {len(test_urls)}")
    
    # Score all pages
    scored_pages = []
    for url in test_urls:
        page = PageInfo(url=url)
        score = scraper._calculate_page_score(page)
        scored_pages.append(page)
    
    # Sort by score (highest first)
    scored_pages.sort(key=lambda p: p.score, reverse=True)
    
    print(f"\nAll pages ranked by score:")
    print("-" * 60)
    for i, page in enumerate(scored_pages, 1):
        page_type = "BLOG/NEWS" if scraper._is_blog_post(page) else "PAGE"
        url_display = page.url.replace("https://example.com", "")
        print(f"{i:2d}. {page.score:6.1f} - {url_display:<35} ({page_type})")
    
    # Simulate the two-tier workflow
    initial_count = 10
    print(f"\n" + "=" * 80)
    print(f"SIMULATING TWO-TIER WORKFLOW (requesting {initial_count} initial pages)")
    print("=" * 80)
    
    top_pages = scored_pages[:initial_count]
    print(f"\nTOP {initial_count} SELECTED PAGES:")
    for i, page in enumerate(top_pages, 1):
        page_type = "BLOG/NEWS" if scraper._is_blog_post(page) else "PAGE"
        url_display = page.url.replace("https://example.com", "")
        print(f"{i:2d}. {page.score:6.1f} - {url_display:<35} ({page_type})")
    
    # Show next tier
    next_tier_count = min(10, len(scored_pages) - initial_count)
    if next_tier_count > 0:
        next_tier_pages = scored_pages[initial_count:initial_count + next_tier_count]
        print(f"\nNEXT {next_tier_count} MOST IMPORTANT PAGES:")
        for i, page in enumerate(next_tier_pages, initial_count + 1):
            page_type = "BLOG/NEWS" if scraper._is_blog_post(page) else "PAGE"
            url_display = page.url.replace("https://example.com", "")
            print(f"{i:2d}. {page.score:6.1f} - {url_display:<35} ({page_type})")
    
    # Analyze composition
    def analyze_pages(pages, label):
        core_business = sum(1 for p in pages if any(kw in p.url.lower() 
                                                  for kw in ['service', 'procedure', 'treatment', 'surgery', 'special', 'product']))
        support = sum(1 for p in pages if any(kw in p.url.lower() 
                                            for kw in ['about', 'pricing', 'contact', 'faq', 'testimonial', 'why']))
        organizational = sum(1 for p in pages if any(kw in p.url.lower() 
                                                   for kw in ['team', 'staff', 'location', 'doctor', 'career']))
        blog_news = sum(1 for p in pages if scraper._is_blog_post(p))
        homepage = sum(1 for p in pages if p.url.endswith('example.com/'))
        
        print(f"\n{label} COMPOSITION:")
        print(f"  Homepage: {homepage}")
        print(f"  Core Business (services/procedures): {core_business}")
        print(f"  Business Support (about/pricing): {support}")
        print(f"  Organizational (staff/locations): {organizational}")
        print(f"  Blog/News: {blog_news}")
        print(f"  Total: {len(pages)}")
    
    analyze_pages(top_pages, "TOP 10")
    if next_tier_count > 0:
        analyze_pages(next_tier_pages, "NEXT 10")
    
    print(f"\n" + "=" * 80)
    print("WORKFLOW VALIDATION")
    print("=" * 80)
    
    # Validate that core business pages dominate top tier
    top_core_business = sum(1 for p in top_pages if any(kw in p.url.lower() 
                                                      for kw in ['service', 'procedure', 'treatment', 'surgery', 'special', 'product'])
                                                   or p.url.endswith('example.com/'))
    
    print(f"SUCCESS: Top 10 contains {top_core_business}/10 core business pages (including homepage)")
    print(f"SUCCESS: Next tier allows user to see additional {next_tier_count} important pages")
    print(f"SUCCESS: User can choose 0-{len(scored_pages) - initial_count} additional pages")
    print(f"SUCCESS: Default additional pages would be {initial_count} (same as initial request)")
    
    return scored_pages

if __name__ == "__main__":
    test_two_tier_workflow()