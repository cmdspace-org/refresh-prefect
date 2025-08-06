"""
Demo script to trigger URL health checker with different sets of URLs
"""

import subprocess
import sys

def run_flow_with_urls(urls, description=""):
    """Trigger the flow with custom URLs"""
    print(f"\n🚀 Running flow: {description}")
    print(f"URLs to check: {', '.join(urls)}")
    
    # Format URLs as a JSON string for the command
    urls_json = str(urls).replace("'", '"')
    
    cmd = [
        "poetry", "run", "prefect", "deployment", "run", 
        "url-health-checker/demo-url-health-checker",
        "--param", f"urls={urls_json}"
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print("✅ Flow run created successfully!")
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running flow: {e}")
        print(e.stderr)

if __name__ == "__main__":
    # Demo scenarios for different types of URLs
    
    # Scenario 1: Mix of healthy and unhealthy URLs
    print("=" * 60)
    print("DEMO SCENARIO 1: Mixed Health Status")
    print("=" * 60)
    mixed_urls = [
        "https://www.google.com",      # Should be healthy
        "https://httpstat.us/404",     # Returns 404
        "https://www.github.com",      # Should be healthy
        "https://httpstat.us/500",     # Returns 500
    ]
    run_flow_with_urls(mixed_urls, "Mixed healthy/unhealthy URLs")
    
    # Scenario 2: All healthy URLs
    print("=" * 60)
    print("DEMO SCENARIO 2: All Healthy URLs")
    print("=" * 60)
    healthy_urls = [
        "https://www.google.com",
        "https://www.github.com",
        "https://www.stackoverflow.com",
        "https://jsonplaceholder.typicode.com/posts/1"
    ]
    run_flow_with_urls(healthy_urls, "All healthy URLs")
    
    # Scenario 3: URLs with different response times
    print("=" * 60)
    print("DEMO SCENARIO 3: Performance Testing")
    print("=" * 60)
    performance_urls = [
        "https://www.google.com",
        "https://httpstat.us/200?sleep=1000",   # 1 second delay
        "https://httpstat.us/200?sleep=3000",   # 3 second delay
        "https://www.github.com",
    ]
    run_flow_with_urls(performance_urls, "URLs with different response times")
    
    print("\n" + "=" * 60)
    print("🎯 Demo flows created! Check the Prefect UI for execution details:")
    print("   http://20.185.215.249")
    print("=" * 60)