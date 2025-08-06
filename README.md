# Azure Platform Infrastructure for Prefect 3

This repository contains Azure infrastructure and Prefect 3 deployment scripts for a platform that can host multiple applications.

## 🚀 Quick Start

### Prerequisites
- Azure CLI installed and logged in
- kubectl installed
- Helm 3 installed
- Azure subscription with proper permissions

### Deployment Steps

1. **Deploy Azure Infrastructure**
   ```bash
   ./deploy-azure-cli.sh
   ```

2. **Deploy Prefect 3**
   ```bash
   ./deploy-prefect.sh
   ```

3. **Access Prefect UI**
   - Get external IP: `kubectl get service -n ingress-nginx`
   - Visit: `http://[EXTERNAL-IP]`

## 📋 Current Deployment Status

**✅ Successfully Deployed:**
- Azure Kubernetes Service (AKS) with autoscaling
- PostgreSQL Flexible Server with private networking
- Prefect 3 server with PostgreSQL backend
- NGINX Ingress Controller
- Azure Container Registry
- Azure Storage Account

**🌐 Access Information:**
- **Prefect UI**: http://20.185.215.249
- **API Endpoint**: http://20.185.215.249/api

## 📁 File Structure

```
├── README.md                           # This file
├── plan.md                            # Infrastructure planning document
├── training.md                        # Comprehensive training guide
├── troubleshoot.md                    # Detailed troubleshooting guide
├── deploy-azure-cli.sh               # Azure infrastructure deployment
├── deploy-prefect.sh                 # Prefect 3 deployment script
├── prefect-values-simple-working.yaml # Working Helm values for Prefect
├── prefect-ingress.yaml              # Ingress configuration
└── todo.md                           # Original requirements
```

## 🔧 Key Resources Created

| Resource | Name | Purpose |
|----------|------|---------|
| Resource Group | `cs-rg-platform-dev` | Container for all resources |
| AKS Cluster | `cs-aks-platform-dev` | Kubernetes cluster |
| PostgreSQL | `cs-psql-platform-dev` | Database server |
| Container Registry | `csacrplatformdev` | Container images |
| Storage Account | `csstorplatformdev` | Blob storage |
| Virtual Network | `cs-vnet-platform-dev` | Network isolation |

## 💰 Monthly Cost Estimate
- **Total**: ~$100/month (development environment)
- **AKS Cluster**: ~$73/month (2 x Standard_B2s nodes)
- **PostgreSQL**: ~$15/month (B1ms instance)
- **Other services**: ~$12/month

## 🚨 Troubleshooting

If you encounter issues, check the [troubleshoot.md](troubleshoot.md) file which covers:

### Common Issues Resolved:
1. **Azure Subscription/Resource Provider Issues**
   - SubscriptionNotFound errors
   - Resource provider registration

2. **PostgreSQL Connectivity Issues**
   - DNS resolution failures
   - Authentication problems
   - SSL configuration errors

3. **PostgreSQL Extension Issues**
   - pg_trgm extension not allowed
   - Azure PostgreSQL extension management

4. **Helm Chart Configuration Issues**
   - Schema validation errors
   - Values file formatting

### Quick Diagnostic Commands:
```bash
# Check infrastructure status
kubectl get pods -n prefect
kubectl get service -n ingress-nginx
az postgres flexible-server show --resource-group cs-rg-platform-dev --name cs-psql-platform-dev

# Test database connectivity
kubectl run pg-test --rm -i --tty --image=postgres:15 --namespace=prefect -- \
    psql "postgresql://prefect_simple:SimplePass123@cs-psql-platform-dev.postgres.database.azure.com:5432/prefect?sslmode=require" -c "SELECT 1;"
```

## 📚 Documentation

- **[training.md](training.md)**: Complete training guide for team members
- **[troubleshoot.md](troubleshoot.md)**: Detailed troubleshooting guide with all issues and solutions
- **[plan.md](plan.md)**: Original infrastructure planning and cost analysis

## 🔐 Security Notes

- PostgreSQL uses private networking (only accessible from within VNet)
- Default admin passwords should be changed for production
- SSL is required for all database connections
- Consider using Azure Key Vault for production secrets

## 📞 Support

For issues not covered in the troubleshooting guide:
1. Check the [troubleshoot.md](troubleshoot.md) file first
2. Review Azure Portal for resource status
3. Check Kubernetes events: `kubectl get events --sort-by='.lastTimestamp' -A`

## 🎯 Next Steps

1. **Access Prefect**: Visit http://20.185.215.249 to start creating workflows
2. **Configure Work Pools**: Set up workers for executing flows
3. **Add Applications**: Use the same infrastructure for additional applications
4. **Production Hardening**: Implement security best practices from training.md

---

*This platform is ready for development use and can be extended for additional applications.*