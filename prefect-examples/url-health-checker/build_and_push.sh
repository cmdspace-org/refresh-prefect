#!/bin/bash

# Build and push Good Morning flow Docker image to Azure Container Registry

set -e

# Configuration
ACR_NAME="csacrplatformdev"
ACR_LOGIN_SERVER="${ACR_NAME}.azurecr.io"
IMAGE_NAME="good-morning-flow"
IMAGE_TAG="1.0.0"
FULL_IMAGE_NAME="${ACR_LOGIN_SERVER}/${IMAGE_NAME}:${IMAGE_TAG}"

echo "🔨 Building Docker image for Good Morning Flow..."
echo "Registry: ${ACR_LOGIN_SERVER}"
echo "Image: ${FULL_IMAGE_NAME}"

# Get ACR credentials
echo "🔐 Getting ACR credentials..."
ACR_USERNAME=$(az acr credential show --name $ACR_NAME --query username -o tsv)
ACR_PASSWORD=$(az acr credential show --name $ACR_NAME --query passwords[0].value -o tsv)

# Login to ACR using docker
echo "🔑 Logging in to Azure Container Registry..."
echo $ACR_PASSWORD | docker login $ACR_LOGIN_SERVER -u $ACR_USERNAME --password-stdin

# Build the Docker image
echo "🏗️ Building Docker image..."
docker build -f Dockerfile.goodmorning -t $IMAGE_NAME:$IMAGE_TAG .
docker tag $IMAGE_NAME:$IMAGE_TAG $FULL_IMAGE_NAME

# Push to ACR
echo "📤 Pushing image to ACR..."
docker push $FULL_IMAGE_NAME

echo "✅ Successfully pushed image to ACR!"
echo "🎯 Image available at: ${FULL_IMAGE_NAME}"
echo ""
echo "📋 Next steps:"
echo "1. Deploy the flow using this image"
echo "2. The Kubernetes pods will pull from ACR"