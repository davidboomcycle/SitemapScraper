#!/usr/bin/env python3
"""
Test Claude API cost estimation functionality
"""

import sys
sys.path.append('.')
from sitemap_scraper import SitemapScraper

def test_cost_estimation():
    """Test cost estimation for different page counts"""
    
    # Test with Claude API enabled
    scraper = SitemapScraper("https://example.com/sitemap.xml", use_claude_api=True)
    
    print("CLAUDE API COST ESTIMATION TEST")
    print("=" * 60)
    
    # Test different page counts
    test_cases = [10, 25, 50, 100, 187, 500]
    
    print(f"{'Pages':<6} {'Input Tokens':<12} {'Output Tokens':<13} {'Total Cost':<12}")
    print(f"{'-'*6} {'-'*12} {'-'*13} {'-'*12}")
    
    for page_count in test_cases:
        cost_data = scraper.estimate_claude_cost(page_count)
        print(f"{page_count:<6} {cost_data['input_tokens']:<12,} {cost_data['output_tokens']:<13,} ${cost_data['total_cost']:<11.4f}")
    
    print(f"\nCost Analysis:")
    print(f"- Claude 3.5 Haiku: $0.80 per million input tokens, $4.00 per million output tokens")
    print(f"- Estimated ~200 input tokens + ~3 output tokens per page analysis")
    print(f"- Very affordable for most use cases!")
    
    # Test specific scenarios user mentioned
    print(f"\n" + "=" * 60)
    print("SPECIFIC SCENARIOS")
    print("=" * 60)
    
    scenario_187 = scraper.estimate_claude_cost(187)
    print(f"User's example (187 URLs): ${scenario_187['total_cost']:.4f}")
    
    # Cost categories
    cost_levels = [
        (0.01, "Very affordable (under 1 cent)"),
        (0.10, "Quite affordable (under 10 cents)"), 
        (1.00, "Moderate cost (under $1)"),
        (5.00, "Higher cost (under $5)"),
        (float('inf'), "Expensive ($5+)")
    ]
    
    for page_count in [25, 100, 187, 500, 1000]:
        cost_data = scraper.estimate_claude_cost(page_count)
        cost = cost_data['total_cost']
        
        for threshold, description in cost_levels:
            if cost < threshold:
                category = description
                break
        
        print(f"{page_count:4d} pages: ${cost:.4f} - {category}")
    
    # Test without Claude API
    print(f"\n" + "=" * 60)
    print("WITHOUT CLAUDE API")
    print("=" * 60)
    
    scraper_no_claude = SitemapScraper("https://example.com/sitemap.xml", use_claude_api=False)
    no_claude_cost = scraper_no_claude.estimate_claude_cost(187)
    print(f"187 pages without Claude API: ${no_claude_cost['total_cost']:.4f}")
    print("Standard scoring algorithm only - no API costs!")

if __name__ == "__main__":
    test_cost_estimation()