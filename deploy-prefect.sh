#!/bin/bash

# Prefect 3 Deployment Script for AKS using Helm Charts
# This script deploys Prefect 3 on the existing Azure Kubernetes Service cluster

set -e

# Configuration Variables
RESOURCE_GROUP="cs-rg-platform-dev"
AKS_NAME="cs-aks-platform-dev"
PSQL_HOST="cs-psql-platform-dev.postgres.database.azure.com"
STORAGE_ACCOUNT="csstorplatformdev"
PREFECT_NAMESPACE="prefect"
HELM_RELEASE_NAME="prefect"

# PostgreSQL Configuration
PSQL_ADMIN_USER="prefectadmin"
PSQL_ADMIN_PASSWORD="P@ssw0rd123!" # Change this in production!
PSQL_DATABASE="prefect"

echo "Starting Prefect 3 deployment on AKS using Helm..."

# Verify prerequisites
echo "Verifying prerequisites..."
command -v kubectl >/dev/null 2>&1 || { echo "kubectl is required but not installed. Aborting." >&2; exit 1; }
command -v helm >/dev/null 2>&1 || { echo "Helm is required but not installed. Aborting." >&2; exit 1; }
command -v az >/dev/null 2>&1 || { echo "Azure CLI is required but not installed. Aborting." >&2; exit 1; }

# Verify AKS connection
echo "Verifying AKS cluster connection..."
kubectl cluster-info

# Step 1: Install NGINX Ingress Controller
echo "Installing NGINX Ingress Controller..."
kubectl create namespace ingress-nginx --dry-run=client -o yaml | kubectl apply -f -

# Add NGINX Helm repository
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm repo update

# Install NGINX Ingress
echo "Deploying NGINX Ingress Controller..."
helm upgrade --install nginx-ingress ingress-nginx/ingress-nginx \
    --namespace ingress-nginx \
    --set controller.service.type=LoadBalancer \
    --set controller.service.externalTrafficPolicy=Local \
    --set controller.replicaCount=1 \
    --set controller.nodeSelector."kubernetes\.io/os"=linux \
    --set defaultBackend.nodeSelector."kubernetes\.io/os"=linux \
    --wait --timeout=300s

echo "Waiting for LoadBalancer IP assignment..."
kubectl wait --namespace ingress-nginx \
    --for=condition=ready pod \
    --selector=app.kubernetes.io/component=controller \
    --timeout=120s

# Step 2: Create Prefect Namespace
echo "Creating Prefect namespace..."
kubectl create namespace $PREFECT_NAMESPACE --dry-run=client -o yaml | kubectl apply -f -

# Step 3: Create PostgreSQL Connection Secret
echo "Creating PostgreSQL connection secret..."
kubectl create secret generic prefect-postgres-credentials \
    --namespace $PREFECT_NAMESPACE \
    --from-literal=username=$PSQL_ADMIN_USER \
    --from-literal=password="$PSQL_ADMIN_PASSWORD" \
    --from-literal=host=$PSQL_HOST \
    --from-literal=database=$PSQL_DATABASE \
    --from-literal=connection-url="postgresql+asyncpg://$PSQL_ADMIN_USER:$PSQL_ADMIN_PASSWORD@$PSQL_HOST:5432/$PSQL_DATABASE" \
    --dry-run=client -o yaml | kubectl apply -f -

# Step 4: Create Storage Configuration
echo "Creating storage configuration..."
STORAGE_KEY=$(az storage account keys list --resource-group $RESOURCE_GROUP --account-name $STORAGE_ACCOUNT --query '[0].value' -o tsv)

kubectl create configmap prefect-storage-config \
    --namespace $PREFECT_NAMESPACE \
    --from-literal=AZURE_STORAGE_ACCOUNT_NAME=$STORAGE_ACCOUNT \
    --from-literal=AZURE_STORAGE_CONTAINER_NAME="prefect-artifacts" \
    --dry-run=client -o yaml | kubectl apply -f -

kubectl create secret generic prefect-storage-credentials \
    --namespace $PREFECT_NAMESPACE \
    --from-literal=AZURE_STORAGE_ACCOUNT_KEY="$STORAGE_KEY" \
    --dry-run=client -o yaml | kubectl apply -f -

# Step 5: Add Prefect Helm Repository
echo "Adding Prefect Helm repository..."
helm repo add prefect https://prefecthq.github.io/prefect-helm
helm repo update

# Step 6: Deploy Prefect using Helm Chart
echo "Deploying Prefect 3 using Helm chart..."
if [ ! -f "prefect-values-simple-working.yaml" ]; then
    echo "Error: prefect-values-simple-working.yaml file not found. Please ensure it exists in the current directory."
    exit 1
fi

# Deploy Prefect with custom values
helm upgrade --install $HELM_RELEASE_NAME prefect/prefect-server \
    --namespace $PREFECT_NAMESPACE \
    --values prefect-values-simple-working.yaml \
    --wait --timeout=600s

# Step 7: Wait for deployments to be ready
echo "Waiting for Prefect deployments to be ready..."
kubectl wait --namespace $PREFECT_NAMESPACE \
    --for=condition=available deployment/$HELM_RELEASE_NAME-server \
    --timeout=300s

if helm get values $HELM_RELEASE_NAME -n $PREFECT_NAMESPACE | grep -q "enabled: true" | head -1; then
    echo "Waiting for Prefect Worker to be ready..."
    kubectl wait --namespace $PREFECT_NAMESPACE \
        --for=condition=available deployment/$HELM_RELEASE_NAME-worker \
        --timeout=300s
fi

# Step 8: Get external IP
echo "Getting external access information..."
EXTERNAL_IP=$(kubectl get service -n ingress-nginx nginx-ingress-ingress-nginx-controller -o jsonpath='{.status.loadBalancer.ingress[0].ip}')

# Wait for external IP if not immediately available
if [ -z "$EXTERNAL_IP" ] || [ "$EXTERNAL_IP" = "null" ]; then
    echo "Waiting for LoadBalancer external IP assignment..."
    for i in {1..60}; do
        sleep 5
        EXTERNAL_IP=$(kubectl get service -n ingress-nginx nginx-ingress-ingress-nginx-controller -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
        if [ ! -z "$EXTERNAL_IP" ] && [ "$EXTERNAL_IP" != "null" ]; then
            break
        fi
        echo "Still waiting for external IP... ($i/60)"
    done
fi

echo ""
echo "=============================================="
echo "Prefect 3 deployment completed successfully!"
echo "=============================================="
echo ""
echo "🚀 Deployment Information:"
echo "- Helm Release: $HELM_RELEASE_NAME"
echo "- Namespace: $PREFECT_NAMESPACE"
echo "- Chart: prefect/prefect-server"
echo ""
echo "🌐 Access Information:"
if [ ! -z "$EXTERNAL_IP" ] && [ "$EXTERNAL_IP" != "null" ]; then
    echo "- External IP: $EXTERNAL_IP"
    echo "- Prefect UI: http://$EXTERNAL_IP"
    echo "- API Endpoint: http://$EXTERNAL_IP/api"
else
    echo "- External IP: Pending (check later with: kubectl get svc -n ingress-nginx)"
    echo "- Once IP is assigned, access Prefect UI at: http://[EXTERNAL-IP]"
fi
echo ""
echo "💾 Database Information:"
echo "- PostgreSQL Host: $PSQL_HOST"
echo "- Database: $PSQL_DATABASE"
echo "- Username: $PSQL_ADMIN_USER"
echo ""
echo "📦 Storage Information:"
echo "- Storage Account: $STORAGE_ACCOUNT"
echo "- Container: prefect-artifacts"
echo ""
echo "☸️  Kubernetes Resources:"
echo "- Ingress Controller: nginx-ingress (ingress-nginx namespace)"
echo "- Prefect Server: $HELM_RELEASE_NAME-server"
echo "- Prefect Worker: $HELM_RELEASE_NAME-worker"
echo ""
echo "📋 Useful Commands:"
echo "- Check Helm release: helm list -n $PREFECT_NAMESPACE"
echo "- Check pods: kubectl get pods -n $PREFECT_NAMESPACE"
echo "- Check logs: kubectl logs -n $PREFECT_NAMESPACE deployment/$HELM_RELEASE_NAME-server"
echo "- Check ingress: kubectl get ingress -n $PREFECT_NAMESPACE"
echo "- Port forward for testing: kubectl port-forward -n $PREFECT_NAMESPACE svc/$HELM_RELEASE_NAME-server 4200:4200"
echo ""
echo "🎯 Next Steps:"
echo "1. Access Prefect UI and create your first flow"
echo "2. Configure work pools and workers"
echo "3. Set up monitoring and alerting"
echo "4. Review security settings for production"
echo "5. Configure backups and disaster recovery"
echo ""
echo "📚 Documentation:"
echo "- Training guide: See training.md"
echo "- Troubleshooting: See troubleshoot.md"
echo "- Helm values: See prefect-values-simple-working.yaml"