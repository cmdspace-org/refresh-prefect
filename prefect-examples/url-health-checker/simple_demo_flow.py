"""
Simple demo flow that doesn't require external files
This flow is completely self-contained for demo purposes
"""

from prefect import flow, task
from typing import List
import time
import random


@task(name="demo-task", retries=1)
def demo_task(item: str, delay: float = 0.5) -> dict:
    """A simple demo task that processes an item with some delay."""
    time.sleep(delay)
    
    # Simulate some work with random results
    success = random.choice([True, True, True, False])  # 75% success rate
    
    result = {
        "item": item,
        "success": success,
        "processing_time": delay,
        "timestamp": time.time()
    }
    
    if not success:
        raise Exception(f"Simulated failure for {item}")
    
    return result


@task(name="summarize-results")
def summarize_results(results: List[dict]) -> dict:
    """Summarize the results from all tasks."""
    successful = [r for r in results if r]
    total = len(results)
    success_count = len(successful)
    
    summary = {
        "total_items": total,
        "successful": success_count,
        "failed": total - success_count,
        "success_rate": f"{(success_count/total)*100:.1f}%" if total > 0 else "0%",
        "items_processed": [r["item"] for r in successful] if successful else []
    }
    
    return summary


@flow(name="simple-demo-flow", description="A self-contained demo flow for Prefect on Azure")
def simple_demo_flow(items: List[str] = None) -> dict:
    """
    Main demo flow that processes a list of items.
    """
    if items is None:
        items = ["task-1", "task-2", "task-3", "task-4", "task-5"]
    
    print(f"🚀 Starting demo flow with {len(items)} items")
    
    # Process all items concurrently
    task_futures = []
    for item in items:
        # Add some randomness to delay
        delay = random.uniform(0.1, 1.0)
        future = demo_task.submit(item, delay)
        task_futures.append(future)
    
    # Collect results (successful ones only due to task retries/failures)
    results = []
    for future in task_futures:
        try:
            result = future.result()
            results.append(result)
        except Exception as e:
            print(f"Task failed: {e}")
            results.append(None)
    
    # Filter out None results and summarize
    valid_results = [r for r in results if r is not None]
    summary = summarize_results(valid_results)
    
    print("📊 Demo Flow Results:")
    print(f"   Total: {summary['total_items']}")
    print(f"   Successful: {summary['successful']}")
    print(f"   Failed: {summary['failed']}")
    print(f"   Success Rate: {summary['success_rate']}")
    
    return summary


# This allows the flow to be imported and run
if __name__ == "__main__":
    # Run with default items
    result = simple_demo_flow()
    print("Final result:", result)