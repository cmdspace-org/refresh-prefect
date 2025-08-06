"""
Set up Azure Blob Storage for Prefect flow storage
This allows Kubernetes pods to download and run flow code
"""

from prefect.filesystems import RemoteFileSystem
from prefect.blocks.system import Secret
import asyncio


async def create_azure_storage_block():
    """Create an Azure storage block for flow code."""
    
    # Create a remote file system block for Azure Blob Storage
    # We'll use the Azure Storage account we already created
    azure_storage = RemoteFileSystem(
        basepath="https://csstorplatformdev.blob.core.windows.net/prefect-flows",
        # For demo purposes, we'll use a simple approach
        # In production, use Azure credentials properly
    )
    
    # Save the block
    await azure_storage.save("azure-flow-storage", overwrite=True)
    
    print("✅ Azure storage block created: 'azure-flow-storage'")
    print("📦 Flow code will be stored in Azure Blob Storage")
    
    return azure_storage


if __name__ == "__main__":
    asyncio.run(create_azure_storage_block())