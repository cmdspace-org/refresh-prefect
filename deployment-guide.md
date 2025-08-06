# Prefect 3 on Azure - Deployment Guide

This guide provides step-by-step instructions for deploying Prefect 3 on Azure Kubernetes Service (AKS).

## Prerequisites

- Azure CLI installed and configured
- kubectl installed
- Helm 3 installed (for Prefect deployment)
- Azure subscription with appropriate permissions

## Option 1: Deploy using Azure CLI Script

1. Make the deployment script executable:
```bash
chmod +x deploy-azure-cli.sh
```

2. Review and update the script variables if needed (especially the password)

3. Run the deployment script:
```bash
./deploy-azure-cli.sh
```

## Option 2: Deploy using Terraform

1. Navigate to the terraform directory:
```bash
cd terraform
```

2. Initialize Terraform:
```bash
terraform init
```

3. Review the deployment plan:
```bash
terraform plan
```

4. Apply the configuration:
```bash
terraform apply
```

5. Save the outputs (especially the PostgreSQL password):
```bash
terraform output -json > outputs.json
```

## Post-Deployment Steps

### 1. Configure kubectl

```bash
az aks get-credentials --resource-group cs-rg-platform-dev --name cs-aks-platform-dev
```

### 2. Install NGINX Ingress Controller

```bash
kubectl create namespace ingress-nginx
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm repo update
helm install nginx-ingress ingress-nginx/ingress-nginx \
    --namespace ingress-nginx \
    --set controller.service.type=LoadBalancer \
    --set controller.service.externalTrafficPolicy=Local
```

### 3. Create Prefect Namespace

```bash
kubectl create namespace prefect
```

### 4. Create PostgreSQL Connection Secret

```bash
# For Azure CLI deployment
kubectl create secret generic prefect-postgres-credentials \
    --namespace prefect \
    --from-literal=username=prefectadmin \
    --from-literal=password='P@ssw0rd123!' \
    --from-literal=host=cs-psql-platform-dev.postgres.database.azure.com \
    --from-literal=database=prefect

# For Terraform deployment (retrieve password from outputs)
kubectl create secret generic prefect-postgres-credentials \
    --namespace prefect \
    --from-literal=username=prefectadmin \
    --from-literal=password='<terraform-output-password>' \
    --from-literal=host=cs-psql-platform-dev.postgres.database.azure.com \
    --from-literal=database=prefect
```

### 5. Deploy Prefect 3

Create a Prefect values file (`prefect-values.yaml`):

```yaml
postgresql:
  enabled: false
  
externalPostgresql:
  enabled: true
  host: cs-psql-platform-dev.postgres.database.azure.com
  port: 5432
  user: prefectadmin
  database: prefect
  existingSecret: prefect-postgres-credentials
  
server:
  image:
    repository: prefecthq/prefect
    tag: 3-latest
  
  ingress:
    enabled: true
    className: nginx
    host: prefect.yourdomain.com  # Update with your domain
    tls:
      enabled: true
      
worker:
  enabled: true
  replicas: 1
```

Deploy Prefect using Helm:

```bash
helm repo add prefect https://prefecthq.github.io/prefect-helm
helm repo update
helm install prefect prefect/prefect-server \
    --namespace prefect \
    --values prefect-values.yaml
```

### 6. Configure Storage for Flows

Create a ConfigMap with storage configuration:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: prefect-storage-config
  namespace: prefect
data:
  PREFECT_STORAGE_TYPE: "azure"
  AZURE_STORAGE_ACCOUNT_NAME: "csstorplatformdev"
  AZURE_STORAGE_CONTAINER_NAME: "prefect-artifacts"
```

### 7. Access Prefect UI

Get the external IP of the ingress controller:

```bash
kubectl get service -n ingress-nginx nginx-ingress-ingress-nginx-controller
```

Update your DNS to point to this IP address, or access directly via IP.

## Monitoring and Maintenance

### Enable Azure Monitor for AKS

```bash
az aks enable-addons \
    --resource-group cs-rg-platform-dev \
    --name cs-aks-platform-dev \
    --addons monitoring
```

### Set up Log Analytics

```bash
# Create Log Analytics workspace
az monitor log-analytics workspace create \
    --resource-group cs-rg-platform-dev \
    --workspace-name cs-log-platform-dev
```

### Configure Alerts

1. Set up alerts for AKS node health
2. Configure PostgreSQL performance alerts
3. Monitor storage account usage

## Cost Optimization Tips

1. **Stop PostgreSQL when not in use**:
```bash
az postgres flexible-server stop \
    --resource-group cs-rg-platform-dev \
    --name cs-psql-platform-dev
```

2. **Scale down AKS nodes during off-hours**:
```bash
az aks nodepool scale \
    --resource-group cs-rg-platform-dev \
    --cluster-name cs-aks-platform-dev \
    --name system \
    --node-count 0
```

3. **Review and clean up unused resources regularly**

## Troubleshooting

### Check AKS cluster status
```bash
az aks show --resource-group cs-rg-platform-dev --name cs-aks-platform-dev
```

### View Prefect logs
```bash
kubectl logs -n prefect -l app=prefect-server
```

### Test PostgreSQL connection
```bash
kubectl run -it --rm psql-test --image=postgres:15 --restart=Never -- \
    psql -h cs-psql-platform-dev.postgres.database.azure.com \
    -U prefectadmin -d prefect
```

## Clean Up Resources

To remove all resources and avoid charges:

```bash
# Using Azure CLI
az group delete --name cs-rg-platform-dev --yes --no-wait

# Using Terraform
cd terraform
terraform destroy
```