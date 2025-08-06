"""
Simple URL Health Checker - Prefect 3 Example
A concise example demonstrating Prefect tasks and flows
"""

import httpx
from prefect import flow, task
from typing import List, Dict


@task(retries=2)
def check_url(url: str) -> Dict[str, any]:
    """Check if a URL is healthy and return basic stats."""
    try:
        response = httpx.get(url, timeout=10, follow_redirects=True)
        return {
            "url": url,
            "healthy": 200 <= response.status_code < 300,
            "status_code": response.status_code,
            "response_time_ms": response.elapsed.total_seconds() * 1000
        }
    except Exception as e:
        return {"url": url, "healthy": False, "error": str(e)}


@task
def analyze_results(results: List[Dict]) -> str:
    """Analyze results and create a simple report."""
    total = len(results)
    healthy = sum(1 for r in results if r.get("healthy", False))
    
    report = f"Health Check Report\n{'='*20}\n"
    report += f"Total URLs: {total}\n"
    report += f"Healthy: {healthy} ({healthy/total*100:.1f}%)\n"
    report += f"Failed: {total-healthy}\n\n"
    
    for result in results:
        status = "✅" if result.get("healthy") else "❌"
        report += f"{status} {result['url']} - {result.get('status_code', 'ERROR')}\n"
    
    return report


@flow
def url_health_checker(urls: List[str]) -> str:
    """Main flow: check URLs and generate report."""
    results = [check_url(url) for url in urls]
    report = analyze_results(results)
    print(report)
    return report


# Example usage
if __name__ == "__main__":
    test_urls = [
        "https://www.google.com",
        "https://httpstat.us/404",
        "https://www.github.com"
    ]
    url_health_checker(test_urls)