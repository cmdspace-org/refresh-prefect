#!/bin/bash

# Deployment Verification Script
# This script verifies that all Azure resources and Prefect deployment are working correctly

set -e

# Configuration Variables
RESOURCE_GROUP="cs-rg-platform-dev"
AKS_NAME="cs-aks-platform-dev"
PSQL_NAME="cs-psql-platform-dev"
PREFECT_NAMESPACE="prefect"

echo "🔍 Starting deployment verification..."
echo "=================================="

# Function to print status
print_status() {
    if [ $1 -eq 0 ]; then
        echo "✅ $2"
    else
        echo "❌ $2"
        ERRORS=$((ERRORS + 1))
    fi
}

# Initialize error counter
ERRORS=0

echo ""
echo "📋 Part 1: Azure Infrastructure Verification"
echo "============================================"

# Check if logged into Azure
echo "Checking Azure CLI login..."
az account show > /dev/null 2>&1
print_status $? "Azure CLI is logged in"

# Check resource group
echo "Checking resource group..."
az group show --name $RESOURCE_GROUP > /dev/null 2>&1
print_status $? "Resource group '$RESOURCE_GROUP' exists"

# Check AKS cluster
echo "Checking AKS cluster..."
AKS_STATE=$(az aks show --resource-group $RESOURCE_GROUP --name $AKS_NAME --query "powerState.code" -o tsv 2>/dev/null)
if [ "$AKS_STATE" = "Running" ]; then
    print_status 0 "AKS cluster '$AKS_NAME' is running"
else
    print_status 1 "AKS cluster '$AKS_NAME' is not running (State: $AKS_STATE)"
fi

# Check PostgreSQL
echo "Checking PostgreSQL server..."
PSQL_STATE=$(az postgres flexible-server show --resource-group $RESOURCE_GROUP --name $PSQL_NAME --query "state" -o tsv 2>/dev/null)
if [ "$PSQL_STATE" = "Ready" ]; then
    print_status 0 "PostgreSQL server '$PSQL_NAME' is ready"
else
    print_status 1 "PostgreSQL server '$PSQL_NAME' is not ready (State: $PSQL_STATE)"
fi

# Check Container Registry
echo "Checking Container Registry..."
az acr show --name csacrplatformdev > /dev/null 2>&1
print_status $? "Container Registry 'csacrplatformdev' exists"

# Check Storage Account
echo "Checking Storage Account..."
az storage account show --name csstorplatformdev --resource-group $RESOURCE_GROUP > /dev/null 2>&1
print_status $? "Storage Account 'csstorplatformdev' exists"

echo ""
echo "🎯 Part 2: Kubernetes Cluster Verification"
echo "=========================================="

# Check kubectl connection
echo "Checking kubectl connection..."
kubectl cluster-info > /dev/null 2>&1
print_status $? "kubectl can connect to AKS cluster"

# Check nodes
echo "Checking cluster nodes..."
NODE_COUNT=$(kubectl get nodes --no-headers 2>/dev/null | wc -l)
if [ $NODE_COUNT -gt 0 ]; then
    print_status 0 "Cluster has $NODE_COUNT node(s)"
    kubectl get nodes
else
    print_status 1 "No nodes found in cluster"
fi

# Check node readiness
echo "Checking node readiness..."
NOT_READY_NODES=$(kubectl get nodes --no-headers 2>/dev/null | grep -v " Ready " | wc -l)
if [ $NOT_READY_NODES -eq 0 ]; then
    print_status 0 "All nodes are ready"
else
    print_status 1 "$NOT_READY_NODES node(s) are not ready"
fi

# Check system pods
echo "Checking system pods..."
SYSTEM_PODS_NOT_RUNNING=$(kubectl get pods -n kube-system --no-headers 2>/dev/null | grep -v "Running\|Completed" | wc -l)
if [ $SYSTEM_PODS_NOT_RUNNING -eq 0 ]; then
    print_status 0 "All system pods are running"
else
    print_status 1 "$SYSTEM_PODS_NOT_RUNNING system pod(s) are not running"
fi

echo ""
echo "🚀 Part 3: Prefect Deployment Verification"
echo "========================================="

# Check Prefect namespace
echo "Checking Prefect namespace..."
kubectl get namespace $PREFECT_NAMESPACE > /dev/null 2>&1
print_status $? "Prefect namespace '$PREFECT_NAMESPACE' exists"

# Check Helm deployment
echo "Checking Helm deployment..."
HELM_STATUS=$(helm status prefect -n $PREFECT_NAMESPACE -o json 2>/dev/null | jq -r '.info.status' 2>/dev/null)
if [ "$HELM_STATUS" = "deployed" ]; then
    print_status 0 "Prefect Helm release is deployed"
else
    print_status 1 "Prefect Helm release status: $HELM_STATUS"
fi

# Check Prefect pods
if kubectl get namespace $PREFECT_NAMESPACE > /dev/null 2>&1; then
    echo "Checking Prefect pods..."
    
    # Check Prefect Server (Helm naming convention)
    SERVER_READY=$(kubectl get deployment prefect-server -n $PREFECT_NAMESPACE -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
    if [ -z "$SERVER_READY" ]; then
        # Try alternative naming pattern
        SERVER_READY=$(kubectl get deployment prefect-prefect-server -n $PREFECT_NAMESPACE -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
    fi
    
    if [ "$SERVER_READY" = "1" ]; then
        print_status 0 "Prefect Server is running"
    else
        print_status 1 "Prefect Server is not ready"
    fi
    
    # Check Prefect Worker (if enabled)
    WORKER_READY=$(kubectl get deployment prefect-worker -n $PREFECT_NAMESPACE -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
    if [ -z "$WORKER_READY" ]; then
        # Try alternative naming pattern
        WORKER_READY=$(kubectl get deployment prefect-prefect-worker -n $PREFECT_NAMESPACE -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
    fi
    
    if [ ! -z "$WORKER_READY" ]; then
        if [ "$WORKER_READY" = "1" ]; then
            print_status 0 "Prefect Worker is running"
        else
            print_status 1 "Prefect Worker is not ready"
        fi
    else
        print_status 0 "Prefect Worker is disabled (not deployed)"
    fi
    
    # Check services
    echo "Checking Prefect services..."
    kubectl get service prefect-server -n $PREFECT_NAMESPACE > /dev/null 2>&1
    if [ $? -ne 0 ]; then
        kubectl get service prefect-prefect-server -n $PREFECT_NAMESPACE > /dev/null 2>&1
        print_status $? "Prefect Server service exists"
    else
        print_status 0 "Prefect Server service exists"
    fi
    
    # Check secrets
    echo "Checking Prefect secrets..."
    kubectl get secret prefect-postgres-credentials -n $PREFECT_NAMESPACE > /dev/null 2>&1
    print_status $? "PostgreSQL credentials secret exists"
    
    kubectl get secret prefect-storage-credentials -n $PREFECT_NAMESPACE > /dev/null 2>&1
    print_status $? "Storage credentials secret exists"
fi

echo ""
echo "🌐 Part 4: Ingress and External Access Verification"
echo "================================================="

# Check NGINX Ingress
echo "Checking NGINX Ingress Controller..."
NGINX_READY=$(kubectl get deployment nginx-ingress-ingress-nginx-controller -n ingress-nginx -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [ "$NGINX_READY" = "1" ]; then
    print_status 0 "NGINX Ingress Controller is running"
else
    print_status 1 "NGINX Ingress Controller is not ready"
fi

# Check LoadBalancer service
echo "Checking LoadBalancer service..."
EXTERNAL_IP=$(kubectl get service nginx-ingress-ingress-nginx-controller -n ingress-nginx -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null)
if [ ! -z "$EXTERNAL_IP" ] && [ "$EXTERNAL_IP" != "null" ]; then
    print_status 0 "LoadBalancer has external IP: $EXTERNAL_IP"
else
    print_status 1 "LoadBalancer external IP not assigned"
fi

# Check Prefect ingress
if kubectl get namespace $PREFECT_NAMESPACE > /dev/null 2>&1; then
    echo "Checking Prefect ingress..."
    kubectl get ingress prefect-ingress -n $PREFECT_NAMESPACE > /dev/null 2>&1
    print_status $? "Prefect ingress exists"
fi

echo ""
echo "🔗 Part 5: Connectivity Tests"
echo "============================"

# Test PostgreSQL connectivity (if Prefect is deployed)
if kubectl get namespace $PREFECT_NAMESPACE > /dev/null 2>&1; then
    echo "Testing PostgreSQL connectivity..."
    
    # Create a test pod to check database connection
    kubectl run postgres-test --image=postgres:15 --rm -i --restart=Never --namespace=$PREFECT_NAMESPACE -- \
        psql -h cs-psql-platform-dev.postgres.database.azure.com -U prefectadmin -d prefect -c "SELECT 1;" > /dev/null 2>&1
    
    print_status $? "PostgreSQL database is accessible from pods"
fi

# Test Prefect API (if external IP is available)
if [ ! -z "$EXTERNAL_IP" ] && [ "$EXTERNAL_IP" != "null" ]; then
    echo "Testing Prefect API accessibility..."
    
    # Wait a moment for the service to be ready
    sleep 5
    
    # Test HTTP connection to Prefect API
    HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://$EXTERNAL_IP/api/health --connect-timeout 10 --max-time 30 2>/dev/null || echo "000")
    
    if [ "$HTTP_STATUS" = "200" ]; then
        print_status 0 "Prefect API is accessible at http://$EXTERNAL_IP/api"
    else
        print_status 1 "Prefect API not accessible (HTTP $HTTP_STATUS)"
    fi
fi

echo ""
echo "📊 Part 6: Resource Usage Summary"
echo "================================"

echo "Node resource usage:"
kubectl top nodes 2>/dev/null || echo "Metrics server not available"

echo ""
echo "Pod resource usage in Prefect namespace:"
kubectl top pods -n $PREFECT_NAMESPACE 2>/dev/null || echo "Metrics server not available"

echo ""
echo "Storage usage:"
kubectl get persistentvolumes 2>/dev/null || echo "No persistent volumes found"

echo ""
echo "📋 Part 7: Summary and Next Steps"
echo "================================"

if [ $ERRORS -eq 0 ]; then
    echo "🎉 SUCCESS: All verification checks passed!"
    echo ""
    echo "Your deployment is ready to use:"
    if [ ! -z "$EXTERNAL_IP" ] && [ "$EXTERNAL_IP" != "null" ]; then
        echo "- Prefect UI: http://$EXTERNAL_IP"
        echo "- Prefect API: http://$EXTERNAL_IP/api"
    fi
    echo "- Database: cs-psql-platform-dev.postgres.database.azure.com"
    echo "- Container Registry: csacrplatformdev.azurecr.io"
    echo ""
    echo "Recommended next steps:"
    echo "1. Access the Prefect UI and create your first flow"
    echo "2. Set up monitoring and alerting"
    echo "3. Configure backup procedures"
    echo "4. Review security settings for production use"
else
    echo "⚠️  WARNING: $ERRORS verification check(s) failed!"
    echo ""
    echo "Please review the failed items and fix them before proceeding."
    echo ""
    echo "Common troubleshooting steps:"
    echo "1. Check pod logs: kubectl logs -n $PREFECT_NAMESPACE deployment/prefect-server"
    echo "2. Check events: kubectl get events -n $PREFECT_NAMESPACE --sort-by='.lastTimestamp'"
    echo "3. Check resource usage: kubectl top nodes"
    echo "4. Verify network connectivity: kubectl get ingress -A"
fi

echo ""
echo "For detailed troubleshooting, refer to the training.md file."
echo "For support, check the deployment logs and resource status in Azure Portal."

exit $ERRORS