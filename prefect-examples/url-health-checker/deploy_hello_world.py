"""
Deploy the Hello World flow to Azure Prefect server
"""

from hello_world_flow import hello_world_flow

if __name__ == "__main__":
    # Create deployment for the hello world flow
    deployment = hello_world_flow.to_deployment(
        name="azure-hello-world-local",
        description="Simple Hello World flow with 3 tasks - local execution",
        tags=["demo", "hello-world", "azure", "simple", "3-tasks"],
        version="1.0.0",
        # Use default work pool (no Kubernetes dependencies needed)
        work_pool_name=None,
        parameters={
            "target_name": "Azure Prefect Demo"
        }
    )
    
    # Deploy to the server
    deployment.apply()
    print(f"✅ Deployment created: {deployment.name}")
    print(f"🎯 Hello World flow deployed successfully!")
    print(f"🌐 View in UI: http://20.185.215.249/deployments")
    print(f"")
    print(f"🚀 To run the flow:")
    print(f"   poetry run prefect deployment run 'hello-world-flow/azure-hello-world'")
    print(f"")
    print(f"📋 This flow includes:")
    print(f"   • hello-task-1: First greeting task")
    print(f"   • hello-task-2: Second greeting task") 
    print(f"   • hello-task-3: Third greeting task")
    print(f"   • summary-task: Combines all greetings")