"""
Deploy the Hello World flow to run on Azure Kubernetes
"""

from hello_world_flow import hello_world_flow

if __name__ == "__main__":
    # Create deployment for Kubernetes execution
    deployment = hello_world_flow.to_deployment(
        name="azure-hello-world-k8s",
        description="Hello World flow running on Azure Kubernetes Service",
        tags=["demo", "hello-world", "azure", "kubernetes", "3-tasks"],
        version="1.0.0",
        # USE THE KUBERNETES WORK POOL
        work_pool_name="azure-k8s-pool",
        parameters={
            "target_name": "Azure Kubernetes"
        },
        # Configure job variables for Kubernetes
        job_variables={
            "namespace": "prefect",
            "image": "prefecthq/prefect:3-latest",
            "env": {
                "PREFECT_API_URL": "http://prefect-server:4200/api"
            },
            # Embed the flow code in the job
            "command": [
                "python", "-c",
                """
import time
from prefect import flow, task

@task(name="hello-task-1")
def hello_task_1(name="World"):
    message = f"🌟 Hello from Task 1, {name}!"
    print(message)
    time.sleep(1)
    return message

@task(name="hello-task-2")
def hello_task_2(name="World"):
    message = f"🚀 Hello from Task 2, {name}!"
    print(message)
    time.sleep(1)
    return message

@task(name="hello-task-3")
def hello_task_3(name="World"):
    message = f"⭐ Hello from Task 3, {name}!"
    print(message)
    time.sleep(1)
    return message

@task(name="summary-task")
def summarize_greetings(greetings):
    summary = {
        "total_greetings": len(greetings),
        "messages": greetings,
        "combined_message": " | ".join(greetings)
    }
    print("\\n" + "=" * 60)
    print("🎉 HELLO WORLD FLOW SUMMARY")
    print("=" * 60)
    print(f"Total greetings: {summary['total_greetings']}")
    print("All messages:")
    for i, msg in enumerate(greetings, 1):
        print(f"  {i}. {msg}")
    print("=" * 60)
    return summary

@flow(name="hello-world-flow")
def hello_world_flow(target_name="Azure Cloud"):
    print(f"🚀 Starting Hello World Flow for: {target_name}")
    
    hello_1_future = hello_task_1.submit(target_name)
    hello_2_future = hello_task_2.submit(target_name)
    hello_3_future = hello_task_3.submit(target_name)
    
    greeting_1 = hello_1_future.result()
    greeting_2 = hello_2_future.result()
    greeting_3 = hello_3_future.result()
    
    all_greetings = [greeting_1, greeting_2, greeting_3]
    summary = summarize_greetings(all_greetings)
    
    print(f"✅ Hello World Flow completed successfully!")
    return summary

# Run the flow
if __name__ == "__main__":
    hello_world_flow()
"""
            ]
        }
    )
    
    # Deploy to the server
    deployment.apply()
    print(f"✅ Deployment created: {deployment.name}")
    print(f"🎯 Hello World flow deployed to Kubernetes work pool!")
    print(f"🌐 View in UI: http://20.185.215.249/deployments")
    print(f"")
    print(f"🚀 To run on Kubernetes:")
    print(f"   poetry run prefect deployment run 'hello-world-flow/azure-hello-world-k8s'")
    print(f"")
    print(f"⚡ This will:")
    print(f"   1. Create a Kubernetes Job in the 'prefect' namespace")
    print(f"   2. Run the flow with 3 tasks inside the pod")
    print(f"   3. Show logs and results in the Prefect UI")