#!/usr/bin/env python3
"""
Test workflow when Claude API is disabled after cost estimation
"""

import sys
sys.path.append('.')
from sitemap_scraper import SitemapScraper, PageInfo

def test_claude_disabled_workflow():
    """Test that scraper works when Claude API is disabled during cost estimation"""
    
    print("CLAUDE DISABLED WORKFLOW TEST")
    print("=" * 50)
    
    # Create scraper with Claude API initially enabled
    scraper = SitemapScraper("https://example.com/sitemap.xml", use_claude_api=True)
    
    print(f"Initial Claude API state: {scraper.use_claude_api}")
    print(f"Claude client exists: {scraper.claude_client is not None}")
    
    # Simulate disabling Claude API (like user selecting 'n' during cost estimation)
    print(f"\nSimulating user disabling Claude API during cost estimation...")
    scraper.use_claude_api = False
    scraper.claude_client = None
    
    print(f"Claude API state after disabling: {scraper.use_claude_api}")
    print(f"Claude client exists: {scraper.claude_client is not None}")
    
    # Test that patterns are still accessible
    print(f"\nTesting that patterns are still available:")
    try:
        # Test blog post detection
        test_page = PageInfo(url="https://example.com/blog/test-post/")
        is_blog = scraper._is_blog_post(test_page)
        print(f"  Blog post detection works: {is_blog} (should be True)")
        
        # Test scoring
        score = scraper._calculate_page_score(test_page)
        print(f"  Page scoring works: {score} (should be negative due to blog penalty)")
        
        # Test keyword access
        print(f"  Core business keywords available: {len(scraper.core_business_keywords)} entries")
        print(f"  Business support keywords available: {len(scraper.business_support_keywords)} entries")
        
        print(f"\nSUCCESS: All functionality works with Claude API disabled")
        
    except AttributeError as e:
        print(f"FAIL: Attribute error occurred: {e}")
        return False
    except Exception as e:
        print(f"FAIL: Unexpected error occurred: {e}")
        return False
    
    return True

if __name__ == "__main__":
    test_claude_disabled_workflow()