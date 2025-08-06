"""
Hello World Flow - Simple 3-task demonstration for Prefect on Azure
This flow demonstrates basic task orchestration with 3 different greeting tasks
"""

from prefect import flow, task
from typing import List
import time


@task(name="hello-task-1", description="First greeting task")
def hello_task_1(name: str = "World") -> str:
    """First task that says hello."""
    message = f"🌟 Hello from Task 1, {name}!"
    print(message)
    time.sleep(1)  # Simulate some work
    return message


@task(name="hello-task-2", description="Second greeting task")
def hello_task_2(name: str = "World") -> str:
    """Second task that says hello."""
    message = f"🚀 Hello from Task 2, {name}!"
    print(message)
    time.sleep(1)  # Simulate some work
    return message


@task(name="hello-task-3", description="Third greeting task")
def hello_task_3(name: str = "World") -> str:
    """Third task that says hello."""
    message = f"⭐ Hello from Task 3, {name}!"
    print(message)
    time.sleep(1)  # Simulate some work
    return message


@task(name="summary-task", description="Summarize all greetings")
def summarize_greetings(greetings: List[str]) -> dict:
    """Summarize all the greeting messages."""
    summary = {
        "total_greetings": len(greetings),
        "messages": greetings,
        "combined_message": " | ".join(greetings)
    }
    
    print("\n" + "=" * 60)
    print("🎉 HELLO WORLD FLOW SUMMARY")
    print("=" * 60)
    print(f"Total greetings: {summary['total_greetings']}")
    print("All messages:")
    for i, msg in enumerate(greetings, 1):
        print(f"  {i}. {msg}")
    print("=" * 60)
    
    return summary


@flow(
    name="hello-world-flow",
    description="A simple hello world flow with 3 greeting tasks running on Azure"
)
def hello_world_flow(target_name: str = "Azure Cloud") -> dict:
    """
    Main hello world flow that runs 3 greeting tasks.
    
    Args:
        target_name: The name to greet (default: "Azure Cloud")
        
    Returns:
        Summary dictionary with all greetings
    """
    print(f"🚀 Starting Hello World Flow for: {target_name}")
    
    # Run all 3 hello tasks concurrently
    hello_1_future = hello_task_1.submit(target_name)
    hello_2_future = hello_task_2.submit(target_name)
    hello_3_future = hello_task_3.submit(target_name)
    
    # Wait for all tasks to complete and collect results
    greeting_1 = hello_1_future.result()
    greeting_2 = hello_2_future.result()
    greeting_3 = hello_3_future.result()
    
    # Combine all greetings
    all_greetings = [greeting_1, greeting_2, greeting_3]
    
    # Create summary
    summary = summarize_greetings(all_greetings)
    
    print(f"✅ Hello World Flow completed successfully!")
    return summary


# This allows the flow to be imported and run
if __name__ == "__main__":
    # Run with default target name
    result = hello_world_flow()
    print("\nFinal result:", result)