"""
Deploy a simple demo flow that will definitely work
"""

from simple_demo_flow import simple_demo_flow

if __name__ == "__main__":
    # Create a simple deployment without external dependencies
    deployment = simple_demo_flow.to_deployment(
        name="azure-demo-flow",
        description="Self-contained demo flow for Azure Prefect demonstration",
        tags=["demo", "azure", "kubernetes", "working"],
        version="1.0.0",
        # Use the default work pool for now
        work_pool_name=None,
        parameters={
            "items": ["demo-item-1", "demo-item-2", "demo-item-3", "demo-item-4"]
        }
    )
    
    # Deploy to the server
    deployment.apply()
    print(f"✅ Deployment created: {deployment.name}")
    print(f"🎯 This flow should be visible in the UI!")
    print(f"🌐 View in UI: http://20.185.215.249/deployments")