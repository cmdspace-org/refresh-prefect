"""
Deploy the URL Health Checker flow to Prefect server
"""

from simple_health_checker import url_health_checker

if __name__ == "__main__":
    # Deploy the flow with a work pool
    url_health_checker.serve(
        name="demo-url-health-checker",
        tags=["demo", "health-check", "url-monitoring"],
        description="Demo flow for checking URL health and generating reports",
        version="1.0.0",
        # Define some default parameters for easy testing
        parameters={
            "urls": [
                "https://www.google.com",
                "https://www.github.com",
                "https://httpstat.us/404",
                "https://www.stackoverflow.com"
            ]
        }
    )