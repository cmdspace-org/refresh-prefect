# Azure Infrastructure Plan for Prefect 3

## Overview
This document outlines the Azure resources required to deploy Prefect 3 on Azure Kubernetes Service (AKS) with cost optimization as the primary consideration.

**Region**: US East  
**Environment**: Development  
**Naming Convention**: cs-{resource}-{purpose}-dev

## Required Azure Resources

### 1. Resource Group
- **Name**: `cs-rg-platform-dev`
- **Purpose**: Container for all platform resources
- **Cost**: Free

### 2. Azure Kubernetes Service (AKS)
- **Name**: `cs-aks-platform-dev`
- **Configuration**:
  - **Node Pool**: System node pool (required)
    - VM Size: Standard_B2s (2 vCPUs, 4 GB RAM)
    - Node Count: 1 (minimum for dev)
    - OS Disk: 30 GB
  - **User Node Pool**: 
    - VM Size: Standard_B2s
    - Node Count: 1-3 (autoscaling)
    - OS Disk: 30 GB
  - **Networking**: Azure CNI
  - **Load Balancer**: Standard SKU
- **Estimated Cost**: ~$73/month (1 system + 1 user node)

### 3. Azure Database for PostgreSQL - Flexible Server
- **Name**: `cs-psql-platform-dev`
- **Configuration**:
  - **Compute**: Burstable B1ms (1 vCore, 2 GB RAM)
  - **Storage**: 32 GB (minimum)
  - **Backup**: 7 days retention
  - **High Availability**: Disabled (dev environment)
  - **Version**: PostgreSQL 15
- **Estimated Cost**: ~$15/month

### 4. Azure Container Registry (ACR)
- **Name**: `csacrplatformdev` (no hyphens allowed)
- **Configuration**:
  - **SKU**: Basic
  - **Storage**: 10 GB included
  - **Geo-replication**: Disabled
- **Estimated Cost**: ~$5/month

### 5. Virtual Network
- **Name**: `cs-vnet-platform-dev`
- **Configuration**:
  - **Address Space**: 10.0.0.0/16
  - **Subnets**:
    - AKS Subnet: 10.0.1.0/24
    - PostgreSQL Subnet: 10.0.2.0/24
- **Cost**: Free

### 6. Storage Account
- **Name**: `csstorplatformdev` (no hyphens allowed)
- **Configuration**:
  - **Performance**: Standard
  - **Replication**: LRS (Locally Redundant Storage)
  - **Access Tier**: Hot
  - **Kind**: StorageV2
- **Purpose**: Store application artifacts, logs, and results
- **Estimated Cost**: ~$2/month (minimal usage)

### 7. Network Security Groups (NSG)
- **Names**: 
  - `cs-nsg-aks-dev`
  - `cs-nsg-psql-dev`
- **Purpose**: Control network traffic
- **Cost**: Free

### 8. Managed Identity
- **Name**: `cs-mi-platform-dev`
- **Purpose**: Secure access between services
- **Cost**: Free

## Total Estimated Monthly Cost

| Resource | Monthly Cost (USD) |
|----------|-------------------|
| AKS (2 B2s nodes) | $73 |
| PostgreSQL Flexible Server | $15 |
| Container Registry (Basic) | $5 |
| Storage Account | $2 |
| Other (Load Balancer, Bandwidth) | ~$5 |
| **Total** | **~$100/month** |

*Note: Costs are estimates based on US East region pricing as of 2025. Actual costs may vary based on usage.*

## Cost Optimization Strategies

1. **Auto-scaling**: Configure node autoscaler to scale down during low usage
2. **Spot Instances**: Consider using Spot VMs for user node pool (up to 90% discount)
3. **Reserved Instances**: For production, 1-year reserved instances save ~35%
4. **PostgreSQL Pausing**: Flexible Server can be stopped when not in use
5. **Storage Lifecycle**: Implement policies to move old data to cool/archive tiers

## Prefect 3 Specific Requirements

### Prefect Server Components
- **API Server**: Deployed on AKS
- **UI Server**: Deployed on AKS
- **Database**: PostgreSQL for metadata storage
- **Work Queue**: In-memory or Redis (optional)

### Prefect Agent/Worker
- **Deployment**: Kubernetes Job or Deployment
- **Scaling**: Horizontal Pod Autoscaler (HPA)
- **Storage**: Azure Storage for flow code and results

### Network Requirements
- **Ingress**: NGINX Ingress Controller
- **TLS**: Let's Encrypt certificates
- **DNS**: Azure DNS or external provider

## Security Considerations

1. **Network Isolation**: Private endpoints for PostgreSQL
2. **RBAC**: Azure AD integration for AKS
3. **Secrets**: Azure Key Vault for sensitive data
4. **Encryption**: Enable encryption at rest for all services
5. **Monitoring**: Azure Monitor and Log Analytics

## Next Steps

1. Create Azure resources using Terraform or ARM templates
2. Configure AKS with required add-ons
3. Deploy Prefect 3 using Helm charts
4. Set up monitoring and alerting
5. Configure backup and disaster recovery