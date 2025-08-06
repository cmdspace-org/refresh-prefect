# Azure Kubernetes Service (AKS) and Prefect Deployment Troubleshooting Guide

This guide documents all the issues encountered during the deployment of Azure infrastructure and Prefect 3, along with their solutions and debugging commands.

## Table of Contents
1. [Azure Subscription and Resource Provider Issues](#azure-subscription-and-resource-provider-issues)
2. [PostgreSQL Connectivity Issues](#postgresql-connectivity-issues)
3. [PostgreSQL Extension Issues](#postgresql-extension-issues)
4. [Helm Chart Configuration Issues](#helm-chart-configuration-issues)
5. [Debugging Commands Reference](#debugging-commands-reference)
6. [Prevention and Best Practices](#prevention-and-best-practices)

---

## 1. Azure Subscription and Resource Provider Issues

### Issue 1.1: SubscriptionNotFound Error

**Problem Description:**
When attempting to deploy Azure resources, encountered the error:
```
The subscription 'XXXXX' could not be found.
```

**Root Cause:**
The Azure CLI was configured with an old or invalid subscription ID that no longer existed.

**Debugging Commands:**
```bash
# Check current subscription
az account show

# List all available subscriptions
az account list --output table

# Check if specific subscription exists
az account show --subscription "subscription-name-or-id"
```

**Solution:**
1. Create a new subscription or identify the correct existing subscription
2. Set the correct subscription:
```bash
az account set --subscription "cs-subscription"
```

**Verification:**
```bash
az account show --query "name" -o tsv
```

### Issue 1.2: Resource Provider Registration

**Problem Description:**
After setting the correct subscription, resource deployment failed with errors like:
```
The subscription is not registered to use namespace 'Microsoft.Storage'
```

**Root Cause:**
New subscriptions don't have all required resource providers registered by default.

**Debugging Commands:**
```bash
# Check registration status of required providers
az provider show --namespace Microsoft.Storage --query "registrationState"
az provider show --namespace Microsoft.DBforPostgreSQL --query "registrationState"
az provider show --namespace Microsoft.ContainerService --query "registrationState"
```

**Solution:**
Register all required resource providers:
```bash
az provider register --namespace Microsoft.Storage
az provider register --namespace Microsoft.DBforPostgreSQL
az provider register --namespace Microsoft.ContainerService
az provider register --namespace Microsoft.Network
az provider register --namespace Microsoft.Compute
```

**Verification:**
```bash
az provider list --query "[?registrationState=='Registered'].namespace" -o table
```

---

## 2. PostgreSQL Connectivity Issues

### Issue 2.1: PostgreSQL DNS Resolution Failure

**Problem Description:**
Prefect server couldn't connect to PostgreSQL with error:
```
asyncpg.exceptions.InvalidCatalogNameError: Name or service not known
```

**Root Cause:**
PostgreSQL Flexible Server was configured with private networking, making it inaccessible from outside the virtual network. Additionally, DNS resolution was failing for the private endpoint.

**Debugging Commands:**
```bash
# Test DNS resolution from within the cluster
kubectl run dns-test --rm -i --tty --image=busybox --namespace=prefect -- nslookup cs-psql-platform-dev.postgres.database.azure.com

# Check PostgreSQL server networking configuration
az postgres flexible-server show --resource-group cs-rg-platform-dev --name cs-psql-platform-dev --query "network"

# List private DNS zones
az network private-dns zone list --resource-group cs-rg-platform-dev --query "[].name" -o table

# Check private DNS zone records
az network private-dns record-set a list --resource-group cs-rg-platform-dev --zone-name privatelink.postgres.database.azure.com
```

**Solution:**
1. Verified that PostgreSQL was correctly configured with private networking
2. Used the private DNS name from within the virtual network
3. Ensured the AKS cluster was in the same virtual network as PostgreSQL

**Connection String Format:**
```bash
postgresql://username:password@cs-psql-platform-dev.postgres.database.azure.com:5432/database?sslmode=require
```

### Issue 2.2: PostgreSQL Authentication Failures

**Problem Description:**
Multiple authentication failures with different error patterns:

**Error A:** Password authentication failed
```bash
FATAL: password authentication failed for user "prefectadmin"
```

**Error B:** Special characters in password causing shell escaping issues
```bash
# Password contained special characters like ! and $ that were being interpreted by shell
```

**Debugging Commands:**
```bash
# Test connection directly from a pod
kubectl run pg-client --rm -i --tty --image=postgres:15 --namespace=prefect -- bash

# Inside the pod, test connection
psql "postgresql://username:password@host:5432/database?sslmode=require" -c "SELECT 1;"

# Check user exists and permissions
psql "postgresql://adminuser:adminpass@host:5432/database?sslmode=require" -c "\du"
```

**Solution:**
1. Created a new user with a simple password to avoid shell escaping issues:
```bash
# Connect as admin user and create new user
psql "postgresql://prefectadmin:P@ssw0rd123!@cs-psql-platform-dev.postgres.database.azure.com:5432/postgres?sslmode=require" -c "CREATE USER prefect_simple WITH PASSWORD 'SimplePass123';"

# Grant necessary permissions
psql "postgresql://prefectadmin:P@ssw0rd123!@cs-psql-platform-dev.postgres.database.azure.com:5432/postgres?sslmode=require" -c "GRANT ALL PRIVILEGES ON DATABASE prefect TO prefect_simple;"
```

### Issue 2.3: SSL Configuration Problems

**Problem Description:**
Connection attempts failed with SSL-related errors:
```
asyncpg.exceptions.ConnectionDoesNotExistError: SSL is required
```

**Root Cause:**
Azure PostgreSQL Flexible Server requires SSL connections, but the connection string format was incorrect for asyncpg driver.

**Debugging Commands:**
```bash
# Check PostgreSQL SSL requirements
az postgres flexible-server parameter show --resource-group cs-rg-platform-dev --server-name cs-psql-platform-dev --name require_secure_transport

# Test different SSL modes
psql "postgresql://user:pass@host:5432/db?sslmode=disable"   # Should fail
psql "postgresql://user:pass@host:5432/db?sslmode=require"   # Should work
```

**Solution:**
Use the correct SSL parameter for asyncpg (used by Prefect):
- ✅ Correct: `sslmode=require`
- ❌ Incorrect: `ssl=require`

**Final Working Connection String:**
```bash
CONNECTION_URL="postgresql+asyncpg://prefect_simple:SimplePass123@cs-psql-platform-dev.postgres.database.azure.com:5432/prefect?sslmode=require"
```

---

## 3. PostgreSQL Extension Issues

### Issue 3.1: pg_trgm Extension Not Allowed

**Problem Description:**
Prefect deployment failed during database migration with:
```
ERROR: extension "pg_trgm" is not allow-listed for users in Azure Database for PostgreSQL
HINT: to learn how to allow an extension or see the list of allowed extensions
```

**Root Cause:**
Azure PostgreSQL Flexible Server restricts which extensions can be created by users. Extensions must be explicitly allowed in the `azure.extensions` parameter.

**Debugging Commands:**
```bash
# Check available extensions
kubectl run pg-client --rm -i --tty --image=postgres:15 --namespace=prefect -- psql "CONNECTION_STRING" -c "SELECT name, default_version, installed_version FROM pg_available_extensions WHERE name LIKE '%trgm%';"

# Check current allowed extensions
az postgres flexible-server parameter show --resource-group cs-rg-platform-dev --server-name cs-psql-platform-dev --name azure.extensions

# List all possible extensions
az postgres flexible-server parameter show --resource-group cs-rg-platform-dev --server-name cs-psql-platform-dev --name azure.extensions --query "allowedValues"
```

**Solution:**
1. Enable pg_trgm in azure.extensions parameter:
```bash
az postgres flexible-server parameter set --resource-group cs-rg-platform-dev --server-name cs-psql-platform-dev --name azure.extensions --value "pg_trgm"
```

2. Create the extension in the database:
```bash
# Create a job to create the extension
kubectl apply -f - <<EOF
apiVersion: batch/v1
kind: Job
metadata:
  name: create-pg-trgm
  namespace: prefect
spec:
  template:
    spec:
      containers:
      - name: postgres-client
        image: postgres:15
        command: ["psql"]
        args:
          - "postgresql://prefect_simple:SimplePass123@cs-psql-platform-dev.postgres.database.azure.com:5432/prefect?sslmode=require"
          - "-c"
          - "CREATE EXTENSION IF NOT EXISTS pg_trgm;"
      restartPolicy: Never
  backoffLimit: 3
EOF

# Check job logs
kubectl logs job/create-pg-trgm --namespace=prefect
```

**Verification:**
```bash
# Verify extension is created
kubectl run pg-client --rm -i --tty --image=postgres:15 --namespace=prefect -- psql "CONNECTION_STRING" -c "SELECT extname FROM pg_extension WHERE extname = 'pg_trgm';"
```

---

## 4. Helm Chart Configuration Issues

### Issue 4.1: Ingress Configuration Schema Errors

**Problem Description:**
Helm deployment failed with:
```
UPGRADE FAILED: values don't meet the specifications of the schema(s) in the following chart(s):
prefect-server:
- ingress: Additional property rules is not allowed
```

**Root Cause:**
The ingress configuration format in the values file didn't match the expected schema for the Prefect Helm chart.

**Debugging Commands:**
```bash
# Check Helm chart schema
helm show values prefect/prefect-server

# Validate values file against schema
helm lint prefect/prefect-server --values prefect-values.yaml

# Get current chart values
helm get values prefect -n prefect
```

**Solution:**
Simplified the ingress configuration and deployed it separately:
1. Disabled ingress in Helm values:
```yaml
ingress:
  enabled: false
```

2. Created separate ingress resource:
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: prefect-ingress
  namespace: prefect
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
spec:
  ingressClassName: nginx
  rules:
  - http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: prefect-server
            port:
              number: 4200
```

### Issue 4.2: Secret Configuration Errors

**Problem Description:**
Helm deployment failed with:
```
UPGRADE FAILED: execution error at (prefect-server/templates/secret.yaml:18:24): .Values.secret.username is required.
```

**Root Cause:**
The Helm chart expected secret configuration even when using an externally created secret.

**Solution:**
Added proper secret configuration to values file:
```yaml
secret:
  create: false
  name: "prefect-postgres-credentials"
```

---

## 5. Debugging Commands Reference

### General Kubernetes Debugging
```bash
# Check pod status and logs
kubectl get pods -n prefect
kubectl describe pod <pod-name> -n prefect
kubectl logs <pod-name> -n prefect

# Check services and endpoints
kubectl get svc -n prefect
kubectl get endpoints -n prefect

# Check ingress status
kubectl get ingress -n prefect
kubectl describe ingress <ingress-name> -n prefect

# Port forward for local testing
kubectl port-forward -n prefect svc/prefect-server 4200:4200
```

### PostgreSQL Connection Testing
```bash
# Test from within cluster
kubectl run pg-client --rm -i --tty --image=postgres:15 --namespace=prefect -- psql "CONNECTION_STRING" -c "SELECT 1;"

# Test DNS resolution
kubectl run dns-test --rm -i --tty --image=busybox --namespace=prefect -- nslookup hostname

# Check connection parameters
kubectl get secret prefect-postgres-credentials -n prefect -o yaml
kubectl get configmap prefect-storage-config -n prefect -o yaml
```

### Azure Resource Debugging
```bash
# Check Azure resource status
az postgres flexible-server show --resource-group <rg> --name <server-name>
az aks show --resource-group <rg> --name <cluster-name>

# Check network configuration
az network vnet list --resource-group <rg>
az network vnet subnet list --resource-group <rg> --vnet-name <vnet-name>

# Check private DNS zones
az network private-dns zone list --resource-group <rg>
```

### Helm Debugging
```bash
# Check Helm releases
helm list -n prefect

# Get release information
helm get values <release-name> -n prefect
helm get manifest <release-name> -n prefect

# Check chart information
helm show values <chart-name>
helm show chart <chart-name>
```

---

## 6. Prevention and Best Practices

### 6.1: Pre-deployment Checklist
- [ ] Verify Azure subscription is active and accessible
- [ ] Ensure all required resource providers are registered
- [ ] Test network connectivity between resources
- [ ] Validate Helm chart values before deployment
- [ ] Use simple passwords to avoid shell escaping issues

### 6.2: Monitoring and Maintenance
```bash
# Regular health checks
kubectl get pods -n prefect
kubectl top nodes
kubectl top pods -n prefect

# Database connection monitoring
kubectl run pg-health --rm -i --tty --image=postgres:15 --namespace=prefect -- psql "CONNECTION_STRING" -c "SELECT version();"

# Check resource usage
az monitor metrics list --resource <resource-id> --metric-names "cpu_percent,memory_percent"
```

### 6.3: Backup and Recovery
```bash
# Backup PostgreSQL database
kubectl run pg-backup --rm -i --tty --image=postgres:15 --namespace=prefect -- pg_dump "CONNECTION_STRING" > backup.sql

# Backup Kubernetes configurations
kubectl get all -n prefect -o yaml > prefect-backup.yaml
```

### 6.4: Security Considerations
- Use Azure Key Vault for sensitive credentials in production
- Enable network policies for pod-to-pod communication
- Regularly update container images and dependencies
- Monitor access logs and audit trails

---

## 7. Contact and Support

For additional support:
- Review Azure PostgreSQL documentation: https://docs.microsoft.com/en-us/azure/postgresql/
- Prefect documentation: https://docs.prefect.io/
- Kubernetes troubleshooting: https://kubernetes.io/docs/tasks/debug-application-cluster/

This troubleshooting guide should be updated as new issues are discovered and resolved.