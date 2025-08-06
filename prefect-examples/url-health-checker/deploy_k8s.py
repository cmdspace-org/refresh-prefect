"""
Deploy the URL Health Checker flow to Azure Kubernetes Service
"""

from prefect import flow
from simple_health_checker import url_health_checker

if __name__ == "__main__":
    # Create a deployment that uses the Kubernetes work pool
    deployment = url_health_checker.to_deployment(
        name="azure-k8s-health-checker",
        work_pool_name="azure-k8s-pool",
        tags=["demo", "kubernetes", "azure", "health-check"],
        description="URL Health Checker running on Azure Kubernetes Service",
        version="1.0.0",
        parameters={
            "urls": [
                "https://www.google.com",
                "https://www.github.com",
                "https://httpstat.us/404",
                "https://www.stackoverflow.com"
            ]
        },
        # Configure job variables for Kubernetes
        job_variables={
            "namespace": "prefect",
            "image": "prefecthq/prefect:3-latest",
            "env": {
                "PREFECT_API_URL": "http://prefect-server:4200/api"
            }
        }
    )
    
    # Deploy to the server
    deployment.apply()
    print(f"✅ Deployment created: {deployment.name}")
    print(f"🔗 Work Pool: {deployment.work_pool_name}")
    print(f"🌐 View in UI: http://20.185.215.249/deployments")