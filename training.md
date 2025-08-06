# Azure Infrastructure & Prefect 3 Training Guide

## 📋 Training Overview

This training covers the complete setup of Azure infrastructure for hosting Prefect 3 workflows and other applications on Azure Kubernetes Service (AKS).

### 🎯 Learning Objectives
By the end of this training, participants will:
- Understand Azure resource architecture for container platforms
- Know how to deploy and manage AKS clusters
- Be able to deploy Prefect 3 on Kubernetes
- Understand cost optimization strategies
- Know troubleshooting techniques

---

## 🏗️ Part 1: Azure Infrastructure Architecture

### 1.1 Resource Overview

We created a **platform architecture** that can host multiple applications, not just Prefect:

```
cs-rg-platform-dev (Resource Group)
├── cs-vnet-platform-dev (Virtual Network)
│   ├── aks-subnet (10.0.1.0/24)
│   └── psql-subnet (10.0.2.0/24)
├── cs-aks-platform-dev (AKS Cluster)
├── cs-psql-platform-dev (PostgreSQL Server)
├── csacrplatformdev (Container Registry)
├── csstorplatformdev (Storage Account)
├── cs-mi-platform-dev (Managed Identity)
└── Network Security Groups
```

### 1.2 Naming Convention Strategy

**Pattern**: `cs-{resource}-{purpose}-{environment}`

| Resource Type | Example | Explanation |
|---------------|---------|-------------|
| Resource Group | `cs-rg-platform-dev` | Company prefix + resource group + platform + environment |
| AKS Cluster | `cs-aks-platform-dev` | Generic platform name (not prefect-specific) |
| PostgreSQL | `cs-psql-platform-dev` | Can host multiple databases |
| Storage | `csstorplatformdev` | No hyphens (storage naming restriction) |

**Why this approach?**
- **Scalable**: Can add more applications to the same infrastructure
- **Cost-effective**: Shared resources reduce overall costs
- **Maintainable**: Clear separation between shared and application-specific resources

### 1.3 Network Architecture

```
Virtual Network: 10.0.0.0/16
├── AKS Subnet: 10.0.1.0/24 (254 IPs)
├── PostgreSQL Subnet: 10.0.2.0/24 (delegated)
└── Service CIDR: 10.0.3.0/24 (Kubernetes services)
```

**Security Features:**
- Private PostgreSQL with subnet delegation
- Network Security Groups (NSGs) for traffic control
- Azure CNI for pod networking

---

## 🚀 Part 2: Deployment Process

### 2.1 Prerequisites Checklist

Before starting deployment:
- [ ] Azure CLI installed and logged in
- [ ] kubectl installed
- [ ] Helm 3 installed
- [ ] Proper Azure subscription permissions
- [ ] Resource providers registered

### 2.2 Resource Provider Registration

**Critical Step**: New subscriptions need resource providers registered:

```bash
az provider register --namespace Microsoft.ContainerService --wait
az provider register --namespace Microsoft.DBforPostgreSQL --wait
az provider register --namespace Microsoft.Storage --wait
az provider register --namespace Microsoft.Network --wait
az provider register --namespace Microsoft.ContainerRegistry --wait
```

**Common Error**: `SubscriptionNotFound` usually means providers aren't registered.

### 2.3 Infrastructure Deployment Steps

#### Step 1: Deploy Azure Infrastructure
```bash
chmod +x deploy-azure-cli.sh
./deploy-azure-cli.sh
```

**What it creates:**
1. Resource Group and networking
2. PostgreSQL database server
3. AKS cluster with autoscaling
4. Container registry
5. Storage account

#### Step 2: Deploy Prefect 3 using Helm Charts
```bash
chmod +x deploy-prefect.sh
./deploy-prefect.sh
```

**What it deploys:**
1. NGINX Ingress Controller (via Helm)
2. Prefect Server (API + UI) using official Helm chart
3. Prefect Worker with Kubernetes integration
4. PostgreSQL secrets and storage configs
5. External LoadBalancer with ingress rules

**Helm Benefits:**
- **Standardized deployment**: Uses official Prefect Helm charts
- **Easy upgrades**: `helm upgrade` for version updates
- **Configuration management**: Values files for environment-specific settings
- **Rollback capability**: `helm rollback` if issues occur

### 2.4 Verification Commands

```bash
# Check all Azure resources
az resource list --resource-group cs-rg-platform-dev --output table

# Check AKS cluster
kubectl get nodes
kubectl get pods --all-namespaces

# Check Helm deployments
helm list --all-namespaces

# Check Prefect deployment
kubectl get pods -n prefect
kubectl get services -n prefect
kubectl get ingress -n prefect

# Check Helm release details
helm status prefect -n prefect
helm get values prefect -n prefect
```

---

## 💰 Part 3: Cost Management

### 3.1 Current Cost Breakdown

| Resource | Monthly Cost | Optimization Options |
|----------|-------------|---------------------|
| AKS (2 B2s nodes) | ~$73 | Scale down when not used |
| PostgreSQL B1ms | ~$15 | Stop/start as needed |
| Container Registry | ~$5 | Basic tier sufficient |
| Storage Account | ~$2 | Lifecycle policies |
| Networking | ~$5 | Monitor bandwidth |
| **Total** | **~$100** | |

### 3.2 Cost Optimization Strategies

#### Immediate Savings:
```bash
# Stop PostgreSQL when not in use
az postgres flexible-server stop \
    --resource-group cs-rg-platform-dev \
    --name cs-psql-platform-dev

# Scale down AKS nodes
az aks nodepool scale \
    --resource-group cs-rg-platform-dev \
    --cluster-name cs-aks-platform-dev \
    --name nodepool1 \
    --node-count 0
```

#### Long-term Strategies:
- **Reserved Instances**: 35% savings for 1-year commitment
- **Spot Instances**: Up to 90% savings for non-critical workloads
- **Auto-shutdown**: Schedule resources to stop during off-hours

### 3.3 Scaling for More Applications

#### Horizontal Scaling (Add Nodes):
```bash
# Increase autoscaler limits
az aks nodepool update \
    --resource-group cs-rg-platform-dev \
    --cluster-name cs-aks-platform-dev \
    --name nodepool1 \
    --max-count 5
```

#### Vertical Scaling (Bigger Nodes):
```bash
# Add node pool with larger VMs
az aks nodepool add \
    --resource-group cs-rg-platform-dev \
    --cluster-name cs-aks-platform-dev \
    --name largepool \
    --node-vm-size Standard_D4s_v3 \
    --node-count 1 \
    --enable-cluster-autoscaler \
    --min-count 1 \
    --max-count 3
```

---

## ⚡ Part 4: Helm Chart Management

### 4.1 Understanding Prefect Helm Deployment

Our Prefect deployment uses the official Helm chart with custom values:

**Chart Structure:**
```
prefect/prefect-server
├── Server Deployment (API + UI)
├── Worker Deployment (optional)
├── Services (ClusterIP)
├── Ingress (NGINX)
├── ConfigMaps
└── Secrets
```

**Key Files:**
- `prefect-values.yaml`: Custom configuration
- `deploy-prefect.sh`: Automated deployment script

### 4.2 Helm Operations

#### Upgrading Prefect
```bash
# Update Helm repositories
helm repo update

# Upgrade to latest version
helm upgrade prefect prefect/prefect-server \
    --namespace prefect \
    --values prefect-values.yaml

# Upgrade to specific version
helm upgrade prefect prefect/prefect-server \
    --namespace prefect \
    --values prefect-values.yaml \
    --version 2024.1.0
```

#### Configuration Changes
```bash
# Edit prefect-values.yaml with your changes
vim prefect-values.yaml

# Apply configuration changes
helm upgrade prefect prefect/prefect-server \
    --namespace prefect \
    --values prefect-values.yaml
```

#### Rollback if Issues
```bash
# List release history
helm history prefect -n prefect

# Rollback to previous version
helm rollback prefect -n prefect

# Rollback to specific revision
helm rollback prefect 2 -n prefect
```

#### Scaling Operations
```bash
# Scale server replicas (edit values file)
# server.replicaCount: 2

# Scale worker replicas
# worker.replicaCount: 3

# Apply scaling changes
helm upgrade prefect prefect/prefect-server \
    --namespace prefect \
    --values prefect-values.yaml
```

### 4.3 Monitoring Helm Deployments

```bash
# Check release status
helm status prefect -n prefect

# View current values
helm get values prefect -n prefect

# View all resources created by Helm
helm get manifest prefect -n prefect

# Check deployment history
helm history prefect -n prefect
```

### 4.4 Troubleshooting Helm Issues

#### Common Problems:
1. **Values file syntax errors**
   ```bash
   # Validate values file
   helm lint prefect/prefect-server --values prefect-values.yaml
   ```

2. **Failed upgrades**
   ```bash
   # Check what changed in failed upgrade
   helm diff upgrade prefect prefect/prefect-server --values prefect-values.yaml
   ```

3. **Resource conflicts**
   ```bash
   # Force upgrade (use with caution)
   helm upgrade prefect prefect/prefect-server \
       --namespace prefect \
       --values prefect-values.yaml \
       --force
   ```

---

## 🔧 Part 5: Day-to-Day Operations

### 4.1 Monitoring Commands

```bash
# Check resource usage
kubectl top nodes
kubectl top pods -n prefect

# Check cluster health
az aks show --resource-group cs-rg-platform-dev --name cs-aks-platform-dev --query "powerState"

# Check PostgreSQL status
az postgres flexible-server show --resource-group cs-rg-platform-dev --name cs-psql-platform-dev --query "state"
```

### 4.2 Adding New Applications

When deploying new apps to the same cluster:

1. **Create namespace**: `kubectl create namespace myapp`
2. **Use existing resources**: PostgreSQL, Storage, Container Registry
3. **Create app-specific databases**: 
   ```bash
   az postgres flexible-server db create \
       --resource-group cs-rg-platform-dev \
       --server-name cs-psql-platform-dev \
       --database-name myapp
   ```
4. **Configure ingress**: Add new rules to existing NGINX controller

### 4.3 Backup and Disaster Recovery

#### PostgreSQL Backups:
- **Automatic**: 7-day retention enabled
- **Manual**: 
  ```bash
  az postgres flexible-server backup create \
      --resource-group cs-rg-platform-dev \
      --name cs-psql-platform-dev \
      --backup-name manual-backup-$(date +%Y%m%d)
  ```

#### AKS Backup:
- **Cluster config**: Store Terraform/ARM templates in Git
- **Application data**: Use Velero for Kubernetes backup
- **Persistent volumes**: Azure Disk snapshots

---

## 🚨 Part 5: Troubleshooting Guide

### 5.1 Common Issues Overview

**📋 Important**: For comprehensive troubleshooting, see the dedicated [troubleshoot.md](troubleshoot.md) file which covers:
- Azure subscription and resource provider issues
- PostgreSQL connectivity problems
- Database extension issues (pg_trgm)
- Helm chart configuration errors
- Detailed debugging commands for each issue

### 5.2 Quick Resolution Guide

#### Issue: "SubscriptionNotFound" Error
**Cause**: Resource providers not registered  
**Solution**: 
```bash
az provider register --namespace Microsoft.ContainerService --wait
az provider register --namespace Microsoft.DBforPostgreSQL --wait
az provider register --namespace Microsoft.Storage --wait
```

#### Issue: PostgreSQL Connection Failed
**Symptoms**: Prefect pods can't connect to database  
**Quick Checks**:
```bash
# Check PostgreSQL status
az postgres flexible-server show --resource-group cs-rg-platform-dev --name cs-psql-platform-dev

# Test connection from within cluster
kubectl run pg-test --rm -i --tty --image=postgres:15 --namespace=prefect -- \
    psql "postgresql://prefect_simple:SimplePass123@cs-psql-platform-dev.postgres.database.azure.com:5432/prefect?sslmode=require" -c "SELECT 1;"
```

#### Issue: pg_trgm Extension Error
**Symptoms**: Prefect migration fails with extension not allowed error  
**Solution**:
```bash
# Enable extension in Azure PostgreSQL
az postgres flexible-server parameter set \
    --resource-group cs-rg-platform-dev \
    --server-name cs-psql-platform-dev \
    --name azure.extensions --value "pg_trgm"

# Create extension in database
kubectl run pg-client --rm -i --tty --image=postgres:15 --namespace=prefect -- \
    psql "CONNECTION_STRING" -c "CREATE EXTENSION IF NOT EXISTS pg_trgm;"
```

#### Issue: Helm Chart Schema Errors
**Symptoms**: Helm deployment fails with "values don't meet specifications"  
**Solution**: Use simplified values file and deploy ingress separately  
**Details**: See [troubleshoot.md](troubleshoot.md) for complete Helm troubleshooting

### 5.3 Diagnostic Commands

```bash
# Check all pod status
kubectl get pods --all-namespaces -o wide

# Check recent events
kubectl get events --sort-by='.lastTimestamp' -A

# Check logs
kubectl logs -n prefect deployment/prefect-server
kubectl logs -n prefect deployment/prefect-worker

# Check ingress and services
kubectl get ingress -n prefect
kubectl get svc -n ingress-nginx
```

### 5.4 Performance Tuning

#### Resource Right-sizing:
```yaml
# Adjust resource requests/limits in prefect-values.yaml
resources:
  requests:
    memory: "512Mi"  # Increase if pods are OOMKilled
    cpu: "500m"      # Increase if CPU throttling
  limits:
    memory: "1Gi"
    cpu: "1000m"
```

#### Database Performance:
```bash
# Check database connections
az postgres flexible-server parameter show \
    --resource-group cs-rg-platform-dev \
    --server-name cs-psql-platform-dev \
    --name max_connections
```

### 5.5 Advanced Troubleshooting

For complex issues involving:
- Network connectivity between AKS and PostgreSQL
- SSL/TLS configuration problems
- Azure DNS resolution issues
- Resource provider registration failures
- Detailed Helm chart debugging

**👉 Refer to [troubleshoot.md](troubleshoot.md) for step-by-step resolution guides with all commands and explanations.**

---

## 📚 Part 6: Best Practices and Security

### 6.1 Security Hardening

#### Secrets Management:
- **Never** hardcode passwords in scripts
- Use Azure Key Vault for production secrets
- Rotate credentials regularly

#### Network Security:
- Enable private endpoints for PostgreSQL
- Configure NSG rules restrictively
- Use Azure Policy for compliance

#### RBAC Configuration:
```bash
# Create custom roles for limited access
az role definition create --role-definition '{
  "Name": "AKS Developer",
  "Description": "Limited access to AKS resources",
  "Actions": [
    "Microsoft.ContainerService/managedClusters/read",
    "Microsoft.ContainerService/managedClusters/listClusterUserCredential/action"
  ],
  "AssignableScopes": ["/subscriptions/3fa660d2-2b62-4bfb-acc6-97fdc1ead44d"]
}'
```

### 6.2 Production Readiness Checklist

- [ ] Change default passwords
- [ ] Enable Azure Monitor for AKS
- [ ] Set up Log Analytics workspace
- [ ] Configure alerts for resource usage
- [ ] Implement backup strategy
- [ ] Enable pod security policies
- [ ] Configure resource quotas
- [ ] Set up TLS certificates for ingress
- [ ] Enable Azure Policy
- [ ] Document runbooks

### 6.3 Monitoring and Alerting

#### Enable Container Insights:
```bash
az aks enable-addons \
    --resource-group cs-rg-platform-dev \
    --name cs-aks-platform-dev \
    --addons monitoring
```

#### Key Metrics to Monitor:
- Node CPU/Memory utilization
- Pod restart counts
- PostgreSQL connection counts
- Storage usage
- Network ingress/egress

---

## 🎓 Part 7: Hands-On Exercises

### Exercise 1: Deploy a Simple Application
Deploy a sample nginx application to test the platform:

```bash
kubectl create namespace exercise
kubectl create deployment nginx --image=nginx -n exercise
kubectl expose deployment nginx --port=80 --type=ClusterIP -n exercise
```

### Exercise 2: Scale the Cluster
Practice scaling operations:
1. Scale nodes up to 3
2. Deploy multiple replicas of an application
3. Scale back down to 1 node

### Exercise 3: Database Operations
1. Create a new database for a sample application
2. Connect to PostgreSQL from a pod
3. Create tables and insert data

### Exercise 4: Troubleshooting Simulation
1. Delete a Prefect pod and watch it recreate
2. Check logs when a pod fails
3. Simulate resource exhaustion

---

## 📖 Part 8: Reference Materials

### Quick Reference Commands

```bash
# Azure CLI - Resource Management
az resource list --resource-group cs-rg-platform-dev --output table
az aks get-credentials --resource-group cs-rg-platform-dev --name cs-aks-platform-dev

# Kubernetes - Cluster Management
kubectl get pods --all-namespaces
kubectl describe node
kubectl top nodes

# Prefect - Application Management
kubectl get pods -n prefect
kubectl logs -n prefect deployment/prefect-server
kubectl port-forward -n prefect svc/prefect-server 4200:4200
```

### Important URLs and Endpoints

- **Azure Portal**: https://portal.azure.com
- **Kubernetes Dashboard**: `kubectl proxy` then http://localhost:8001/api/v1/namespaces/kubernetes-dashboard/services/https:kubernetes-dashboard:/proxy/
- **Prefect UI**: http://[EXTERNAL-IP]
- **Container Registry**: csacrplatformdev.azurecr.io

### Configuration Files

- **Terraform**: `terraform/main.tf`
- **Azure CLI Script**: `deploy-azure-cli.sh`
- **Prefect Deployment**: `deploy-prefect.sh`
- **Kubernetes Manifests**: `k8s/prefect-deployment.yaml`

---

## ❓ Part 9: Q&A and Additional Resources

### Common Questions

**Q: Can we use this setup for production?**
A: This setup is production-ready with additional hardening (see security checklist).

**Q: How do we add more applications?**
A: Create new namespaces and databases, use the same AKS cluster and supporting services.

**Q: What about disaster recovery?**
A: Implement Velero for Kubernetes backup, use PostgreSQL point-in-time recovery, and maintain Infrastructure as Code.

**Q: How do we monitor costs?**
A: Use Azure Cost Management, set up billing alerts, and implement resource tagging.

### Additional Learning Resources

- **Azure AKS Documentation**: https://docs.microsoft.com/en-us/azure/aks/
- **Prefect Documentation**: https://docs.prefect.io/
- **Kubernetes Documentation**: https://kubernetes.io/docs/
- **Azure Cost Management**: https://docs.microsoft.com/en-us/azure/cost-management-billing/

### Next Steps

1. **Practice**: Deploy the infrastructure in a test environment
2. **Customize**: Modify scripts for your specific requirements
3. **Secure**: Implement production security measures
4. **Monitor**: Set up comprehensive monitoring and alerting
5. **Document**: Create team-specific runbooks and procedures

---

## 📞 Support and Contacts

For questions or issues:
- **Infrastructure Team**: [Your team contact]
- **Azure Support**: Azure Portal Support Tickets
- **Emergency Escalation**: [Emergency contact procedures]

---

*This training guide covers the complete Azure platform setup. Keep this document updated as the infrastructure evolves.*