#!/usr/bin/env python3
"""
Test NLP-driven homepage analysis and scoring
"""

import sys
sys.path.append('.')
from sitemap_scraper import SitemapScraper, PageInfo
from bs4 import BeautifulSoup

def test_nlp_homepage_analysis():
    """Test that NLP analysis properly identifies core business focus"""
    
    print("NLP HOMEPAGE ANALYSIS TEST")
    print("=" * 60)
    
    # Create scraper
    scraper = SitemapScraper("https://example.com/sitemap.xml", use_claude_api=False)
    
    # Create mock homepage HTML with semantic hierarchy
    mock_homepage_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>BoomCycle Digital Marketing - SEO Services & Web Design Company</title>
        <meta name="description" content="Professional SEO services, web design, and digital marketing solutions. Boost your online presence with our expert search engine optimization and custom website design.">
    </head>
    <body>
        <header>
            <nav>
                <a href="/services/seo-services/">SEO Services</a>
                <a href="/services/web-design/">Web Design</a>
                <a href="/services/digital-marketing/">Digital Marketing</a>
                <a href="/services/google-ads/">Google Ads</a>
                <a href="/about/">About</a>
                <a href="/contact/">Contact</a>
            </nav>
        </header>
        <main>
            <h1>Professional SEO & Web Design Services</h1>
            <div class="hero">
                <p>Transform your online presence with our comprehensive SEO services and custom web design solutions. We help businesses increase their search engine rankings and drive more organic traffic.</p>
            </div>
            <section>
                <h2>Search Engine Optimization (SEO)</h2>
                <p>Our SEO experts will optimize your website for search engines, improve your rankings, and increase organic traffic to drive more leads and sales.</p>
                
                <h2>Custom Web Design & Development</h2>
                <p>We create responsive, mobile-friendly websites that convert visitors into customers. Our web design team specializes in WordPress development and e-commerce solutions.</p>
                
                <h2>Digital Marketing Strategy</h2>
                <p>Comprehensive digital marketing services including Google Ads management, social media marketing, and content marketing to grow your business online.</p>
                
                <h3>Why Choose Our SEO Services?</h3>
                <p>Our proven SEO strategies have helped hundreds of businesses improve their search engine visibility and increase revenue.</p>
                
                <h3>Professional Web Design Process</h3>
                <p>From initial consultation to final launch, our web design process ensures your website meets your business goals and user expectations.</p>
            </section>
            
            <section class="services-summary">
                <h2>Our Core Services</h2>
                <ul>
                    <li>Search Engine Optimization (SEO)</li>
                    <li>Web Design & Development</li>
                    <li>Google Ads Management</li>
                    <li>Digital Marketing Consulting</li>
                    <li>E-commerce Development</li>
                </ul>
            </section>
        </main>
    </body>
    </html>
    """
    
    # Parse the mock HTML
    soup = BeautifulSoup(mock_homepage_html, 'html.parser')
    
    print("Testing NLP analysis on mock BoomCycle homepage...")
    print("-" * 60)
    
    # Test the NLP extraction
    core_terms = scraper._extract_homepage_core_terms(soup, "https://boomcycle.com")
    
    print(f"\nNLP Analysis Results:")
    print(f"Core terms extracted: {len(core_terms)}")
    print(f"Terms: {', '.join(core_terms[:15])}")
    
    # Test that key business terms were identified
    expected_terms = ['seo', 'web-design', 'digital-marketing', 'search-engine-optimization', 'google-ads']
    found_terms = []
    
    for term in expected_terms:
        # Check for exact match or semantic variations
        if term in core_terms:
            found_terms.append(term)
        elif term == 'seo' and any('search' in t and 'engine' in t for t in core_terms):
            found_terms.append(f"{term} (via search-engine)")
        elif term == 'web-design' and any('web' in t and 'design' in t for t in core_terms):
            found_terms.append(f"{term} (via web-design)")
    
    print(f"\nExpected core business terms found: {len(found_terms)}/{len(expected_terms)}")
    for term in found_terms:
        print(f"  + {term}")
    
    missing_terms = [t for t in expected_terms if t not in [f.split(' (')[0] for f in found_terms]]
    if missing_terms:
        print(f"\nMissing expected terms:")
        for term in missing_terms:
            print(f"  - {term}")
    
    # Now test scoring with these homepage terms
    print(f"\n" + "=" * 60)
    print("TESTING HOMEPAGE-DRIVEN SCORING")
    print("=" * 60)
    
    # Set the homepage core terms
    scraper.homepage_core_terms = core_terms
    
    # Create test pages for scoring
    test_pages = [
        # Homepage (should always be #1)
        PageInfo(url="https://boomcycle.com/"),
        
        # Pages that should match homepage terms (high scores)
        PageInfo(url="https://boomcycle.com/services/seo-services/"),
        PageInfo(url="https://boomcycle.com/services/web-design/"),
        PageInfo(url="https://boomcycle.com/services/digital-marketing/"),
        PageInfo(url="https://boomcycle.com/services/google-ads/"),
        
        # Pages that should NOT match strongly (lower scores)
        PageInfo(url="https://boomcycle.com/services/video-production/"),
        PageInfo(url="https://boomcycle.com/services/social-media-management/"),
        PageInfo(url="https://boomcycle.com/about/team/"),
        PageInfo(url="https://boomcycle.com/blog/latest-news/"),
    ]
    
    print(f"Testing scoring on {len(test_pages)} pages...")
    
    # First score pages individually to show debug info
    for page in test_pages:
        page.score = scraper._calculate_page_score(page)
        # Debug which homepage terms are being used
        if "seo-services" in page.url or "video-production" in page.url:
            print(f"  DEBUG: {page.url} scored {page.score}")
            print(f"    Available homepage terms: {scraper.homepage_core_terms[:10]}")
            
            # Check which terms would match for each page
            for term in scraper.homepage_core_terms:
                if term in page.url.lower():
                    print(f"    HOMEPAGE MATCH: '{term}' found in URL")
            
            # Check if this page has homepage matches to see if core business scoring would be skipped
            has_homepage_match = any(term in page.url.lower() for term in scraper.homepage_core_terms)
            
            if has_homepage_match:
                print(f"    CORE BUSINESS SCORING: SKIPPED (homepage match takes priority)")
            else:
                print(f"    CORE BUSINESS SCORING: APPLIED")
                # Check which core business keywords would match
                path_lower = page.url.lower()
                for keyword, points in scraper.core_business_keywords.items():
                    if f'/{keyword}' in path_lower or f'{keyword}/' in path_lower:
                        print(f"      CORE BUSINESS MATCH: '{keyword}' gives {points * 2.0} points")
                    elif keyword in path_lower:
                        print(f"      CORE BUSINESS PARTIAL: '{keyword}' gives {points * 1.5} points")
    
    print(f"\nApplying full importance calculation with homepage forcing...")
    # Save the core terms we extracted from the mock homepage
    saved_core_terms = scraper.homepage_core_terms.copy()
    
    # Mock the navigation extraction to avoid overriding our homepage terms
    scraper.navigation_urls = []  # Empty navigation to skip that analysis
    
    # Temporarily replace the extract_navigation_urls method to preserve our terms
    original_extract_nav = scraper.extract_navigation_urls
    def mock_extract_nav(base_url):
        return []  # Return empty navigation
    scraper.extract_navigation_urls = mock_extract_nav
    
    # Now use the full calculate_page_importance method which includes homepage forcing
    test_pages = scraper.calculate_page_importance(test_pages)
    
    # Restore original method and terms
    scraper.extract_navigation_urls = original_extract_nav
    scraper.homepage_core_terms = saved_core_terms
    
    print(f"\nSCORING RESULTS:")
    print(f"{'Rank':<4} {'Score':<8} {'URL':<50} {'Match'}")
    print("-" * 80)
    
    for i, page in enumerate(test_pages, 1):
        url_short = page.url.replace("https://boomcycle.com", "")
        
        # Check if it matches homepage terms
        homepage_match = any(term in page.url.lower() for term in scraper.homepage_core_terms)
        match_indicator = "HOMEPAGE MATCH" if homepage_match else ""
        
        if page.url.endswith("boomcycle.com/"):
            match_indicator = "HOMEPAGE (forced #1)"
        
        print(f"{i:<4} {page.score:<8.1f} {url_short:<50} {match_indicator}")
    
    # Validation tests
    print(f"\n" + "=" * 60)
    print("VALIDATION TESTS")
    print("=" * 60)
    
    # Test 1: Homepage is #1
    homepage_rank = next((i for i, p in enumerate(test_pages, 1) if p.url.endswith("boomcycle.com/")), None)
    if homepage_rank == 1:
        print("+ TEST 1 PASSED: Homepage is ranked #1")
    else:
        print(f"- TEST 1 FAILED: Homepage is ranked #{homepage_rank}")
    
    # Test 2: SEO services ranks higher than video production
    seo_page = next((p for p in test_pages if 'seo-services' in p.url), None)
    video_page = next((p for p in test_pages if 'video-production' in p.url), None)
    
    if seo_page and video_page:
        if seo_page.score > video_page.score:
            print(f"+ TEST 2 PASSED: SEO services ({seo_page.score:.1f}) > Video production ({video_page.score:.1f})")
        else:
            print(f"- TEST 2 FAILED: SEO services ({seo_page.score:.1f}) < Video production ({video_page.score:.1f})")
    
    # Test 3: Homepage-matching pages score higher on average than non-matching
    matching_pages = [p for p in test_pages if any(term in p.url.lower() for term in scraper.homepage_core_terms)]
    non_matching_pages = [p for p in test_pages if not any(term in p.url.lower() for term in scraper.homepage_core_terms)]
    
    # Exclude homepage from average calculation
    matching_pages = [p for p in matching_pages if not p.url.endswith("boomcycle.com/")]
    
    if matching_pages and non_matching_pages:
        avg_matching = sum(p.score for p in matching_pages) / len(matching_pages)
        avg_non_matching = sum(p.score for p in non_matching_pages) / len(non_matching_pages)
        
        if avg_matching > avg_non_matching:
            print(f"+ TEST 3 PASSED: Homepage-matching pages average ({avg_matching:.1f}) > Non-matching ({avg_non_matching:.1f})")
        else:
            print(f"- TEST 3 FAILED: Homepage-matching pages average ({avg_matching:.1f}) < Non-matching ({avg_non_matching:.1f})")
    
    # Test 4: NLP identified key business terms
    critical_terms_found = len([t for t in ['seo', 'web-design', 'digital-marketing'] if any(ct in core_terms for ct in [t, t.replace('-', ''), t.replace('-', '_')])])
    
    if critical_terms_found >= 2:
        print(f"+ TEST 4 PASSED: NLP identified {critical_terms_found}/3 critical business terms")
    else:
        print(f"- TEST 4 FAILED: NLP only identified {critical_terms_found}/3 critical business terms")
    
    return all([
        homepage_rank == 1,
        seo_page and video_page and seo_page.score > video_page.score,
        matching_pages and non_matching_pages and avg_matching > avg_non_matching,
        critical_terms_found >= 2
    ])

if __name__ == "__main__":
    success = test_nlp_homepage_analysis()
    print(f"\n" + "=" * 60)
    if success:
        print("SUCCESS: ALL TESTS PASSED - NLP Analysis Working Correctly!")
    else:
        print("FAILURE: SOME TESTS FAILED - NLP Analysis Needs Improvement")
    print("=" * 60)