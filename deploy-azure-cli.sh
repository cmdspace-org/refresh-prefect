#!/bin/bash

# Azure Infrastructure Deployment Script for Prefect 3
# This script creates all required Azure resources using Azure CLI

set -e

# Configuration Variables
RESOURCE_GROUP="cs-rg-platform-dev"
LOCATION="eastus"
AKS_NAME="cs-aks-platform-dev"
ACR_NAME="csacrplatformdev"
PSQL_NAME="cs-psql-platform-dev"
VNET_NAME="cs-vnet-platform-dev"
STORAGE_ACCOUNT="csstorplatformdev"
IDENTITY_NAME="cs-mi-platform-dev"

# PostgreSQL Configuration
PSQL_ADMIN_USER="prefectadmin"
PSQL_ADMIN_PASSWORD="P@ssw0rd123!" # Change this in production!

echo "Starting Azure infrastructure deployment for Prefect 3..."

# Create Resource Group
echo "Creating resource group..."
az group create \
    --name $RESOURCE_GROUP \
    --location $LOCATION

# Create Managed Identity
echo "Creating managed identity..."
az identity create \
    --resource-group $RESOURCE_GROUP \
    --name $IDENTITY_NAME

# Create Virtual Network
echo "Creating virtual network..."
az network vnet create \
    --resource-group $RESOURCE_GROUP \
    --name $VNET_NAME \
    --address-prefixes 10.0.0.0/16 \
    --location $LOCATION

# Create AKS Subnet
echo "Creating AKS subnet..."
az network vnet subnet create \
    --resource-group $RESOURCE_GROUP \
    --vnet-name $VNET_NAME \
    --name aks-subnet \
    --address-prefixes 10.0.1.0/24

# Create PostgreSQL Subnet
echo "Creating PostgreSQL subnet..."
az network vnet subnet create \
    --resource-group $RESOURCE_GROUP \
    --vnet-name $VNET_NAME \
    --name psql-subnet \
    --address-prefixes 10.0.2.0/24 \
    --delegations Microsoft.DBforPostgreSQL/flexibleServers

# Create Network Security Groups
echo "Creating network security groups..."
az network nsg create \
    --resource-group $RESOURCE_GROUP \
    --name cs-nsg-aks-dev

az network nsg create \
    --resource-group $RESOURCE_GROUP \
    --name cs-nsg-psql-dev

# Create Container Registry
echo "Creating container registry..."
az acr create \
    --resource-group $RESOURCE_GROUP \
    --name $ACR_NAME \
    --sku Basic \
    --location $LOCATION

# Create Storage Account
echo "Creating storage account..."
az storage account create \
    --resource-group $RESOURCE_GROUP \
    --name $STORAGE_ACCOUNT \
    --location $LOCATION \
    --sku Standard_LRS \
    --kind StorageV2 \
    --access-tier Hot

# Create PostgreSQL Flexible Server
echo "Creating PostgreSQL flexible server..."
az postgres flexible-server create \
    --resource-group $RESOURCE_GROUP \
    --name $PSQL_NAME \
    --location $LOCATION \
    --admin-user $PSQL_ADMIN_USER \
    --admin-password $PSQL_ADMIN_PASSWORD \
    --sku-name Standard_B1ms \
    --tier Burstable \
    --storage-size 32 \
    --version 15 \
    --subnet $(az network vnet subnet show --resource-group $RESOURCE_GROUP --vnet-name $VNET_NAME --name psql-subnet --query id -o tsv) \
    --yes

# Create Prefect database
echo "Creating Prefect database..."
az postgres flexible-server db create \
    --resource-group $RESOURCE_GROUP \
    --server-name $PSQL_NAME \
    --database-name prefect

# Create AKS Cluster
echo "Creating AKS cluster (this may take 10-15 minutes)..."
az aks create \
    --resource-group $RESOURCE_GROUP \
    --name $AKS_NAME \
    --location $LOCATION \
    --node-count 1 \
    --node-vm-size Standard_B2s \
    --enable-managed-identity \
    --network-plugin azure \
    --vnet-subnet-id $(az network vnet subnet show --resource-group $RESOURCE_GROUP --vnet-name $VNET_NAME --name aks-subnet --query id -o tsv) \
    --docker-bridge-address 172.17.0.1/16 \
    --dns-service-ip 10.0.3.10 \
    --service-cidr 10.0.3.0/24 \
    --generate-ssh-keys \
    --enable-cluster-autoscaler \
    --min-count 1 \
    --max-count 3

# Attach ACR to AKS
echo "Attaching ACR to AKS..."
az aks update \
    --resource-group $RESOURCE_GROUP \
    --name $AKS_NAME \
    --attach-acr $ACR_NAME

# Get AKS credentials
echo "Getting AKS credentials..."
az aks get-credentials \
    --resource-group $RESOURCE_GROUP \
    --name $AKS_NAME \
    --overwrite-existing

# Create storage container for Prefect artifacts
echo "Creating storage container..."
STORAGE_KEY=$(az storage account keys list --resource-group $RESOURCE_GROUP --account-name $STORAGE_ACCOUNT --query '[0].value' -o tsv)
az storage container create \
    --name prefect-artifacts \
    --account-name $STORAGE_ACCOUNT \
    --account-key $STORAGE_KEY

echo "Azure infrastructure deployment completed!"
echo ""
echo "Important information:"
echo "Resource Group: $RESOURCE_GROUP"
echo "AKS Cluster: $AKS_NAME"
echo "PostgreSQL Server: $PSQL_NAME"
echo "PostgreSQL Admin User: $PSQL_ADMIN_USER"
echo "Container Registry: $ACR_NAME.azurecr.io"
echo "Storage Account: $STORAGE_ACCOUNT"
echo ""
echo "Next steps:"
echo "1. Update PostgreSQL password in production"
echo "2. Configure PostgreSQL firewall rules if needed"
echo "3. Deploy Prefect 3 to AKS using Helm or kubectl"
echo "4. Set up monitoring and alerting"