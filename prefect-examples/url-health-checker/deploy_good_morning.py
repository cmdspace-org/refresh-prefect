"""
Deploy Good Morning Flow to Azure Kubernetes using ACR image
"""

from good_morning_flow import good_morning_flow

if __name__ == "__main__":
    # Deploy using the Docker image from ACR
    deployment = good_morning_flow.to_deployment(
        name="good-morning-k8s",
        description="Good Morning flow running on AKS with custom Docker image",
        tags=["demo", "good-morning", "azure", "kubernetes", "docker"],
        version="1.0.0",
        # Use the Kubernetes work pool
        work_pool_name="azure-k8s-pool",
        parameters={
            "recipient_name": "Azure Kubernetes User"
        },
        # Configure to use our custom Docker image
        job_variables={
            "namespace": "prefect",
            "image": "csacrplatformdev.azurecr.io/good-morning-flow:1.0.0",
            "image_pull_policy": "Always",
            "env": {
                "PREFECT_API_URL": "http://prefect-server:4200/api"
            }
        }
    )
    
    # Apply the deployment
    deployment.apply()
    
    print("✅ Good Morning Flow deployed successfully!")
    print("🐳 Using Docker image: csacrplatformdev.azurecr.io/good-morning-flow:1.0.0")
    print("☸️  Will run on: azure-k8s-pool")
    print("")
    print("🚀 To run the flow:")
    print("   poetry run prefect deployment run 'good-morning-flow/good-morning-k8s'")
    print("")
    print("📋 This deployment:")
    print("   • Uses a custom Docker image from ACR")
    print("   • Runs on Azure Kubernetes Service")
    print("   • Has all flow code embedded in the image")
    print("   • Will show logs and output in Prefect UI")