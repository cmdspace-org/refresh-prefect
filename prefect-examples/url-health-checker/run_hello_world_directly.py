"""
Run the Hello World flow directly on the Azure Prefect server
This bypasses deployment and runs the flow immediately
"""

from hello_world_flow import hello_world_flow
from prefect import get_client
import asyncio

async def run_flow_on_azure():
    """Run the flow directly on Azure Prefect server."""
    # Run the flow directly - this will register it with the server
    # and execute it immediately
    return hello_world_flow(target_name="Direct Azure Execution")

if __name__ == "__main__":
    # Run the flow
    print("🚀 Running Hello World flow directly on Azure Prefect server...")
    result = asyncio.run(run_flow_on_azure())
    print(f"\n✅ Flow completed! Check the UI at http://20.185.215.249/flow-runs")
    print(f"📊 Result: {result}")