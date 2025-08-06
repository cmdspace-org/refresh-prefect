"""
URL Health Checker Flow

This Prefect flow checks the health of multiple URLs and generates a report.
It demonstrates:
- Task definition with Prefect 3
- Error handling and retries
- Parallel task execution
- Result aggregation and reporting
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional
import httpx
from prefect import flow, task, get_run_logger
from prefect.task_runners import ConcurrentTaskRunner
import json


@task(
    name="check-url-health",
    description="Check if a URL is reachable and measure response time",
    retries=2,
    retry_delay_seconds=5,
)
async def check_url_health(url: str, timeout: int = 10) -> Dict[str, any]:
    """
    Check the health of a single URL.
    
    Args:
        url: The URL to check
        timeout: Request timeout in seconds
        
    Returns:
        Dictionary containing health check results
    """
    logger = get_run_logger()
    logger.info(f"Checking health of {url}")
    
    result = {
        "url": url,
        "timestamp": datetime.now().isoformat(),
        "healthy": False,
        "status_code": None,
        "response_time_ms": None,
        "error": None,
        "headers": {}
    }
    
    try:
        async with httpx.AsyncClient() as client:
            start_time = datetime.now()
            response = await client.get(url, timeout=timeout, follow_redirects=True)
            end_time = datetime.now()
            
            response_time_ms = (end_time - start_time).total_seconds() * 1000
            
            result.update({
                "healthy": 200 <= response.status_code < 300,
                "status_code": response.status_code,
                "response_time_ms": round(response_time_ms, 2),
                "headers": {
                    "content-type": response.headers.get("content-type", ""),
                    "server": response.headers.get("server", ""),
                    "cache-control": response.headers.get("cache-control", "")
                }
            })
            
            logger.info(f"✅ {url} - Status: {response.status_code}, Response time: {response_time_ms:.2f}ms")
            
    except httpx.TimeoutException:
        result["error"] = f"Timeout after {timeout} seconds"
        logger.warning(f"⏱️ {url} - Timeout exceeded")
        
    except httpx.ConnectError:
        result["error"] = "Connection failed"
        logger.error(f"❌ {url} - Connection failed")
        
    except Exception as e:
        result["error"] = f"Unexpected error: {str(e)}"
        logger.error(f"❌ {url} - Error: {str(e)}")
    
    return result


@task(
    name="analyze-results",
    description="Analyze health check results and generate summary statistics"
)
def analyze_results(results: List[Dict[str, any]]) -> Dict[str, any]:
    """
    Analyze the health check results and generate a summary report.
    
    Args:
        results: List of health check results
        
    Returns:
        Dictionary containing analysis summary
    """
    logger = get_run_logger()
    logger.info("Analyzing health check results")
    
    total_urls = len(results)
    healthy_urls = sum(1 for r in results if r["healthy"])
    failed_urls = sum(1 for r in results if not r["healthy"])
    
    # Calculate average response time for healthy URLs
    healthy_response_times = [r["response_time_ms"] for r in results 
                             if r["healthy"] and r["response_time_ms"] is not None]
    avg_response_time = sum(healthy_response_times) / len(healthy_response_times) if healthy_response_times else 0
    
    # Group by status code
    status_codes = {}
    for result in results:
        if result["status_code"]:
            status_code = result["status_code"]
            status_codes[status_code] = status_codes.get(status_code, 0) + 1
    
    # Find slowest and fastest URLs
    sorted_by_response = sorted(
        [r for r in results if r["response_time_ms"] is not None],
        key=lambda x: x["response_time_ms"]
    )
    
    analysis = {
        "summary": {
            "total_urls": total_urls,
            "healthy_urls": healthy_urls,
            "failed_urls": failed_urls,
            "success_rate": f"{(healthy_urls / total_urls * 100):.1f}%",
            "average_response_time_ms": round(avg_response_time, 2)
        },
        "status_codes": status_codes,
        "performance": {
            "fastest": {
                "url": sorted_by_response[0]["url"],
                "response_time_ms": sorted_by_response[0]["response_time_ms"]
            } if sorted_by_response else None,
            "slowest": {
                "url": sorted_by_response[-1]["url"],
                "response_time_ms": sorted_by_response[-1]["response_time_ms"]
            } if sorted_by_response else None
        },
        "failures": [
            {
                "url": r["url"],
                "error": r["error"],
                "status_code": r["status_code"]
            }
            for r in results if not r["healthy"]
        ]
    }
    
    return analysis


@task(
    name="generate-report",
    description="Generate a formatted report from the analysis"
)
def generate_report(analysis: Dict[str, any], results: List[Dict[str, any]]) -> str:
    """
    Generate a formatted report from the analysis results.
    
    Args:
        analysis: Analysis summary
        results: Raw health check results
        
    Returns:
        Formatted report string
    """
    logger = get_run_logger()
    logger.info("Generating health check report")
    
    report = []
    report.append("=" * 60)
    report.append("URL HEALTH CHECK REPORT")
    report.append("=" * 60)
    report.append(f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("")
    
    # Summary section
    report.append("SUMMARY")
    report.append("-" * 30)
    summary = analysis["summary"]
    report.append(f"Total URLs checked: {summary['total_urls']}")
    report.append(f"Healthy URLs: {summary['healthy_urls']}")
    report.append(f"Failed URLs: {summary['failed_urls']}")
    report.append(f"Success Rate: {summary['success_rate']}")
    report.append(f"Average Response Time: {summary['average_response_time_ms']}ms")
    report.append("")
    
    # Performance section
    if analysis["performance"]["fastest"]:
        report.append("PERFORMANCE")
        report.append("-" * 30)
        report.append(f"Fastest: {analysis['performance']['fastest']['url']} ({analysis['performance']['fastest']['response_time_ms']}ms)")
        report.append(f"Slowest: {analysis['performance']['slowest']['url']} ({analysis['performance']['slowest']['response_time_ms']}ms)")
        report.append("")
    
    # Status codes distribution
    if analysis["status_codes"]:
        report.append("STATUS CODES")
        report.append("-" * 30)
        for code, count in sorted(analysis["status_codes"].items()):
            report.append(f"{code}: {count} occurrence(s)")
        report.append("")
    
    # Failures section
    if analysis["failures"]:
        report.append("FAILURES")
        report.append("-" * 30)
        for failure in analysis["failures"]:
            report.append(f"❌ {failure['url']}")
            if failure["status_code"]:
                report.append(f"   Status Code: {failure['status_code']}")
            if failure["error"]:
                report.append(f"   Error: {failure['error']}")
            report.append("")
    
    # Detailed results
    report.append("DETAILED RESULTS")
    report.append("-" * 30)
    for result in sorted(results, key=lambda x: x["url"]):
        status = "✅" if result["healthy"] else "❌"
        report.append(f"{status} {result['url']}")
        if result["status_code"]:
            report.append(f"   Status: {result['status_code']}")
        if result["response_time_ms"]:
            report.append(f"   Response Time: {result['response_time_ms']}ms")
        if result["error"]:
            report.append(f"   Error: {result['error']}")
        report.append("")
    
    report.append("=" * 60)
    
    return "\n".join(report)


@task(
    name="save-results",
    description="Save results to a JSON file"
)
async def save_results(results: List[Dict], analysis: Dict, report: str, output_dir: str = "./results"):
    """
    Save the results, analysis, and report to files.
    
    Args:
        results: Raw health check results
        analysis: Analysis summary
        report: Text report
        output_dir: Directory to save results
    """
    logger = get_run_logger()
    
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save raw results
    results_file = f"{output_dir}/health_check_results_{timestamp}.json"
    with open(results_file, "w") as f:
        json.dump(results, f, indent=2)
    logger.info(f"Saved raw results to {results_file}")
    
    # Save analysis
    analysis_file = f"{output_dir}/health_check_analysis_{timestamp}.json"
    with open(analysis_file, "w") as f:
        json.dump(analysis, f, indent=2)
    logger.info(f"Saved analysis to {analysis_file}")
    
    # Save report
    report_file = f"{output_dir}/health_check_report_{timestamp}.txt"
    with open(report_file, "w") as f:
        f.write(report)
    logger.info(f"Saved report to {report_file}")


@flow(
    name="url-health-checker",
    description="Check the health of multiple URLs and generate a comprehensive report",
    task_runner=ConcurrentTaskRunner(),
)
async def url_health_checker_flow(
    urls: List[str],
    timeout: int = 10,
    save_to_file: bool = True
) -> Dict[str, any]:
    """
    Main flow to check health of multiple URLs.
    
    Args:
        urls: List of URLs to check
        timeout: Request timeout in seconds
        save_to_file: Whether to save results to files
        
    Returns:
        Dictionary containing analysis results
    """
    logger = get_run_logger()
    logger.info(f"Starting health check for {len(urls)} URLs")
    
    # Check health of all URLs concurrently
    health_check_tasks = []
    for url in urls:
        health_check_tasks.append(
            check_url_health.submit(url, timeout=timeout)
        )
    
    # Wait for all health checks to complete
    results = []
    for task in health_check_tasks:
        result = await task
        results.append(result)
    
    # Analyze results
    analysis = await analyze_results.submit(results)
    analysis_result = await analysis
    
    # Generate report
    report_task = await generate_report.submit(analysis_result, results)
    report = await report_task
    
    # Print report
    print("\n" + report)
    
    # Save results if requested
    if save_to_file:
        await save_results(results, analysis_result, report)
    
    logger.info("Health check flow completed successfully")
    
    return {
        "analysis": analysis_result,
        "results": results
    }


# Example usage
if __name__ == "__main__":
    # Example URLs to check
    urls_to_check = [
        "https://www.google.com",
        "https://www.github.com",
        "https://www.stackoverflow.com",
        "https://httpstat.us/200",  # Always returns 200
        "https://httpstat.us/404",  # Always returns 404
        "https://httpstat.us/500",  # Always returns 500
        "https://www.example-nonexistent-domain-12345.com",  # Non-existent domain
        "https://jsonplaceholder.typicode.com/posts/1",
        "https://api.github.com/users/github",
        "https://www.wikipedia.org"
    ]
    
    # Run the flow
    asyncio.run(url_health_checker_flow(urls_to_check))