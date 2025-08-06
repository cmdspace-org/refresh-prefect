# Dockerfile for Prefect worker with Kubernetes and custom flow dependencies
FROM prefecthq/prefect:3-latest

# Install Kubernetes dependencies for the worker
RUN pip install kubernetes prefect-kubernetes

# Install our flow dependencies
RUN pip install httpx

# Copy our flow code
COPY simple_health_checker.py /opt/prefect/flows/
COPY url_health_checker.py /opt/prefect/flows/

# Set working directory
WORKDIR /opt/prefect/flows

# Default command to start worker
CMD ["prefect", "worker", "start", "--pool", "azure-k8s-pool"]