# Good Morning Flow - Complete Training Guide

This comprehensive guide explains every component of the Good Morning flow, from code to deployment on Azure Kubernetes Service.

## 📋 Table of Contents

1. [Overview](#overview)
2. [Flow Architecture](#flow-architecture)
3. [The Python Code Explained](#the-python-code-explained)
4. [Docker Containerization](#docker-containerization)
5. [Azure Container Registry (ACR)](#azure-container-registry-acr)
6. [Kubernetes Deployment Process](#kubernetes-deployment-process)
7. [How Prefect Workers Execute Flows](#how-prefect-workers-execute-flows)
8. [End-to-End Execution Flow](#end-to-end-execution-flow)
9. [Monitoring and Debugging](#monitoring-and-debugging)
10. [Best Practices and Tips](#best-practices-and-tips)

---

## 🌟 Overview

The Good Morning flow demonstrates a production-ready Prefect workflow deployment on Azure Kubernetes Service (AKS). It showcases:

- **Multi-task orchestration**: 4 tasks working together
- **Docker containerization**: Flow code packaged in a container
- **Azure Container Registry**: Private image storage
- **Kubernetes execution**: Flows run as Kubernetes jobs
- **Complete observability**: Logs, metrics, and monitoring

### Key Components:
```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Python Flow    │ --> │  Docker Image    │ --> │  Azure ACR      │
│  (Code)         │     │  (Container)     │     │  (Registry)     │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                                                            |
                                                            v
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Prefect UI     │ <-- │  Kubernetes Job  │ <-- │  Prefect Worker │
│  (Monitoring)   │     │  (Execution)     │     │  (Orchestrator) │
└─────────────────┘     └──────────────────┘     └─────────────────┘
```

---

## 🏗️ Flow Architecture

### Component Breakdown:

1. **Flow Code** (`good_morning_flow.py`): Python code with Prefect decorators
2. **Docker Image**: Container with flow code and dependencies
3. **Azure Container Registry**: Stores and serves Docker images
4. **Prefect Server**: Orchestration API running on AKS
5. **Prefect Worker**: Monitors for work and creates Kubernetes jobs
6. **Kubernetes Jobs**: Actual execution environment for flows

### Data Flow:
```
User triggers flow -> Prefect Server schedules -> Worker picks up -> Creates K8s Job -> 
Job pulls image from ACR -> Executes flow -> Reports back to Prefect Server
```

---

## 🐍 The Python Code Explained

### File: `good_morning_flow.py`

```python
from prefect import flow, task
import datetime
import random
```

**Imports explained:**
- `prefect`: Core library providing `@flow` and `@task` decorators
- `datetime`: For getting current time
- `random`: For variety in greetings

### Task 1: Morning Greeting

```python
@task(name="morning-greeting")
def morning_greeting(name: str = "World") -> str:
    """Generate a morning greeting."""
    greetings = [
        f"☀️ Good morning, {name}!",
        f"🌅 Rise and shine, {name}!",
        f"🌞 Beautiful morning, {name}!",
        f"⛅ Morning sunshine, {name}!"
    ]
    greeting = random.choice(greetings)
    print(greeting)
    return greeting
```

**Key concepts:**
- `@task` decorator: Converts function into a Prefect task
- `name` parameter: Human-readable name shown in UI
- **Return value**: Passed to other tasks or stored
- **Logging**: `print()` statements appear in Prefect logs

### Task 2: Get Time of Day

```python
@task(name="get-time-of-day")
def get_time_of_day() -> str:
    """Get the current time of day."""
    now = datetime.datetime.now()
    time_str = now.strftime("%I:%M %p")
    message = f"⏰ Current time: {time_str}"
    print(message)
    return message
```

**Features:**
- **No parameters**: Tasks can be self-contained
- **Time formatting**: `strftime` for human-readable time
- **Execution context**: Uses container's timezone

### Task 3: Morning Motivation

```python
@task(name="morning-motivation")
def morning_motivation() -> str:
    """Provide morning motivation."""
    motivations = [
        "💪 Today is going to be amazing!",
        "🚀 Let's make today count!",
        "✨ New day, new opportunities!",
        "🎯 Focus on your goals today!"
    ]
    motivation = random.choice(motivations)
    print(motivation)
    return motivation
```

**Design pattern:**
- **Randomization**: Makes each run unique
- **Emoji usage**: Visual appeal in logs
- **Positive messaging**: Good UX practice

### Task 4: Create Summary

```python
@task(name="create-morning-summary")
def create_morning_summary(greeting: str, time: str, motivation: str) -> dict:
    """Create a summary of the morning messages."""
    summary = {
        "greeting": greeting,
        "time": time,
        "motivation": motivation,
        "complete_message": f"{greeting} {time} {motivation}"
    }
    
    print("\n" + "=" * 50)
    print("🌟 GOOD MORNING SUMMARY")
    print("=" * 50)
    print(f"Greeting: {greeting}")
    print(f"Time: {time}")
    print(f"Motivation: {motivation}")
    print("=" * 50)
    
    return summary
```

**Advanced features:**
- **Multiple inputs**: Receives outputs from other tasks
- **Dictionary return**: Structured data for downstream use
- **Formatted output**: Pretty printing for logs

### Main Flow

```python
@flow(
    name="good-morning-flow",
    description="A cheerful morning flow that runs properly on Kubernetes"
)
def good_morning_flow(recipient_name: str = "Kubernetes User") -> dict:
    """
    Main flow that generates morning greetings and motivation.
    """
    print(f"🌅 Starting Good Morning Flow for {recipient_name}")
    
    # Execute tasks
    greeting = morning_greeting(recipient_name)
    time_msg = get_time_of_day()
    motivation = morning_motivation()
    
    # Create summary
    summary = create_morning_summary(greeting, time_msg, motivation)
    
    print(f"\n✅ Good Morning Flow completed! Have a great day!")
    
    return summary
```

**Flow orchestration:**
- `@flow` decorator: Defines the workflow
- **Sequential execution**: Tasks run in order
- **Parameter passing**: `recipient_name` flows through tasks
- **Return value**: Complete summary for API/UI access

---

## 🐳 Docker Containerization

### Dockerfile Explained

```dockerfile
# Dockerfile for Good Morning Flow
FROM prefecthq/prefect:3-latest
```
**Base image**: Official Prefect image with all dependencies

```dockerfile
# Set working directory
WORKDIR /opt/prefect/flows
```
**Working directory**: Standard location for flow code

```dockerfile
# Copy the flow code
COPY good_morning_flow.py .
```
**Code packaging**: Flow code becomes part of the image

```dockerfile
# The Prefect worker will execute the flow when triggered
CMD ["echo", "Good Morning Flow container ready"]
```
**Default command**: Placeholder (Prefect overrides this)

### Why Docker?

1. **Isolation**: Each flow runs in its own environment
2. **Reproducibility**: Same image = same behavior
3. **Dependencies**: All requirements packaged together
4. **Scalability**: Easy to run multiple instances
5. **Versioning**: Tag images for different versions

---

## 🏪 Azure Container Registry (ACR)

### What is ACR?

Azure Container Registry is a managed Docker registry service that stores and serves container images.

### Our ACR Setup:
- **Registry Name**: `csacrplatformdev`
- **Login Server**: `csacrplatformdev.azurecr.io`
- **Image Path**: `csacrplatformdev.azurecr.io/good-morning-flow:1.0.0`

### Image Storage Process:

1. **Build Image**:
   ```bash
   az acr build --registry csacrplatformdev --image good-morning-flow:1.0.0 --file Dockerfile.goodmorning .
   ```

2. **What happens**:
   - Code uploaded to Azure
   - Image built in cloud
   - Layers cached for efficiency
   - Image tagged and stored

3. **Storage structure**:
   ```
   csacrplatformdev.azurecr.io/
   └── good-morning-flow/
       ├── 1.0.0 (tag)
       ├── manifest.json
       └── layers/
           ├── base-prefect-image
           ├── workdir-setup
           └── flow-code
   ```

### Security:
- **Private registry**: Not publicly accessible
- **RBAC**: Role-based access control
- **Integration**: AKS has pull permissions

---

## ☸️ Kubernetes Deployment Process

### Step 1: Deployment Configuration

```python
deployment = good_morning_flow.to_deployment(
    name="good-morning-k8s",
    work_pool_name="azure-k8s-pool",
    job_variables={
        "namespace": "prefect",
        "image": "csacrplatformdev.azurecr.io/good-morning-flow:1.0.0",
        "image_pull_policy": "Always",
        "env": {
            "PREFECT_API_URL": "http://prefect-server:4200/api"
        }
    }
)
```

**Key configurations:**
- `work_pool_name`: Links to Kubernetes worker
- `namespace`: Kubernetes namespace for job
- `image`: Full ACR image path
- `image_pull_policy`: Always pull latest
- `env`: Environment variables for job

### Step 2: Deployment Registration

When `deployment.apply()` is called:

1. **API Call**: Sends deployment config to Prefect Server
2. **Storage**: Server stores deployment metadata
3. **Assignment**: Links deployment to work pool
4. **Ready State**: Deployment ready for execution

### Step 3: Job Template

Kubernetes job created with this structure:
```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: defiant-partridge-nv45h
  namespace: prefect
  labels:
    prefect.io/flow-name: good-morning-flow
    prefect.io/deployment-name: good-morning-k8s
spec:
  template:
    spec:
      containers:
      - name: prefect-job
        image: csacrplatformdev.azurecr.io/good-morning-flow:1.0.0
        command: ["prefect", "flow-run", "execute"]
        env:
        - name: PREFECT_API_URL
          value: "http://prefect-server:4200/api"
        - name: PREFECT__FLOW_RUN_ID
          value: "61169284-3690-493c-b023-e57e41ddcbd5"
      restartPolicy: Never
  backoffLimit: 0
```

---

## 👷 How Prefect Workers Execute Flows

### Worker Architecture

The Prefect Worker is a long-running process that:
1. **Polls** for scheduled flow runs
2. **Claims** work from the queue
3. **Creates** Kubernetes jobs
4. **Monitors** job execution
5. **Reports** status back to server

### Worker Pod Configuration:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: prefect-k8s-worker
  namespace: prefect
spec:
  replicas: 1
  template:
    spec:
      containers:
      - name: prefect-worker
        image: prefecthq/prefect:3-latest
        command: ["prefect", "worker", "start", "--pool", "azure-k8s-pool"]
        env:
        - name: PREFECT_API_URL
          value: "http://prefect-server:4200/api"
      serviceAccountName: prefect-worker-sa
```

### Worker Execution Flow:

```mermaid
graph TD
    A[Worker Polls API] --> B{New Flow Run?}
    B -->|Yes| C[Claim Flow Run]
    B -->|No| A
    C --> D[Create K8s Job Manifest]
    D --> E[Submit Job to K8s API]
    E --> F[Monitor Job Status]
    F --> G{Job Complete?}
    G -->|No| F
    G -->|Yes| H[Report Status to Prefect]
    H --> A
```

### Key Worker Responsibilities:

1. **Authentication**: Uses service account for K8s API access
2. **Image Pull Secrets**: Ensures ACR access
3. **Resource Management**: Sets CPU/memory limits
4. **Error Handling**: Reports failures and crashes
5. **Logging**: Streams logs to Prefect Server

---

## 🔄 End-to-End Execution Flow

### Complete Journey of a Flow Run:

1. **User Trigger** (T+0s)
   ```bash
   poetry run prefect deployment run 'good-morning-flow/good-morning-k8s'
   ```

2. **API Request** (T+0.1s)
   - CLI sends request to Prefect Server
   - Server creates flow run record
   - Status: `SCHEDULED`

3. **Worker Pickup** (T+0.5s)
   - Worker polls and finds new run
   - Claims the flow run
   - Status: `PENDING`

4. **Job Creation** (T+1s)
   - Worker creates Kubernetes job manifest
   - Submits to Kubernetes API
   - Job appears in cluster

5. **Pod Scheduling** (T+2s)
   - Kubernetes schedules pod
   - Node selected based on resources
   - Pod status: `Pending`

6. **Image Pull** (T+3s)
   - Kubelet pulls from ACR
   - Uses cached layers if available
   - Pod status: `ContainerCreating`

7. **Container Start** (T+5s)
   - Container starts with Prefect command
   - Connects to Prefect API
   - Pod status: `Running`

8. **Flow Execution** (T+6s)
   - Flow code downloaded and executed
   - Tasks run sequentially
   - Logs streamed to server

9. **Completion** (T+8s)
   - Flow finishes successfully
   - Final status reported
   - Job marked complete

10. **Cleanup** (T+10s)
    - Job remains for inspection
    - Pod logs preserved
    - Resources released

### Visual Timeline:
```
0s    1s    2s    3s    4s    5s    6s    7s    8s    9s    10s
|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
Trigger
      Worker
           K8s Job
                 Schedule
                       Pull
                            Start
                                 Execute
                                       Complete
                                              Cleanup
```

---

## 📊 Monitoring and Debugging

### Where to Look for Information:

#### 1. Prefect UI (http://20.185.215.249)
- **Flow Runs**: See all executions
- **Logs**: Task-by-task output
- **Timeline**: Visual execution flow
- **Errors**: Detailed error messages

#### 2. Kubernetes Commands
```bash
# See all jobs
kubectl get jobs -n prefect

# Check specific job
kubectl describe job defiant-partridge-nv45h -n prefect

# View logs
kubectl logs job/defiant-partridge-nv45h -n prefect

# Watch in real-time
kubectl logs -f job/defiant-partridge-nv45h -n prefect
```

#### 3. Worker Logs
```bash
# Check worker status
kubectl logs deployment/prefect-k8s-worker -n prefect

# See worker activities
kubectl logs deployment/prefect-k8s-worker -n prefect | grep "good-morning"
```

### Common Issues and Solutions:

#### Image Pull Errors
```bash
# Check ACR access
kubectl get secret -n prefect
kubectl describe pod <pod-name> -n prefect
```

#### Flow Not Starting
```bash
# Check worker is running
kubectl get pods -n prefect | grep worker

# Check work pool
poetry run prefect work-pool ls
```

#### Execution Failures
```bash
# Check job events
kubectl describe job <job-name> -n prefect

# Check pod status
kubectl get pods -n prefect -l job-name=<job-name>
```

---

## 💡 Best Practices and Tips

### 1. Code Organization
- **One flow per file**: Easier to manage
- **Clear task names**: Help with debugging
- **Docstrings**: Document purpose
- **Type hints**: Improve code quality

### 2. Docker Best Practices
- **Minimal images**: Only include necessary files
- **Layer caching**: Order Dockerfile efficiently
- **Version tags**: Use semantic versioning
- **Security scanning**: Check for vulnerabilities

### 3. Kubernetes Configuration
- **Resource limits**: Prevent runaway pods
- **Namespaces**: Isolate environments
- **RBAC**: Limit permissions appropriately
- **Labels**: Tag resources for filtering

### 4. Deployment Strategy
- **CI/CD Integration**: Automate image builds
- **Environment separation**: Dev/staging/prod
- **Rollback plan**: Keep previous versions
- **Health checks**: Monitor worker status

### 5. Monitoring
- **Alerts**: Set up for failures
- **Metrics**: Track execution times
- **Logs**: Centralize for analysis
- **Dashboards**: Visualize performance

---

## 🎯 Summary

The Good Morning flow demonstrates a complete production-ready Prefect deployment:

1. **Clean Code**: Well-structured Python with Prefect decorators
2. **Containerization**: Docker image with flow code
3. **Private Registry**: Secure storage in Azure ACR
4. **Orchestration**: Prefect Server managing execution
5. **Execution**: Kubernetes jobs running flows
6. **Monitoring**: Complete visibility through UI and logs

This pattern can be extended for any workflow:
- Data pipelines
- ML model training
- ETL processes
- Scheduled reports
- Infrastructure automation

### Key Takeaways:
- ✅ Flows are just Python code with decorators
- ✅ Docker packages code for consistent execution
- ✅ ACR provides secure, private image storage
- ✅ Workers bridge Prefect and Kubernetes
- ✅ Everything is observable and debuggable

---

## 📚 Additional Resources

- **Prefect Documentation**: https://docs.prefect.io/
- **Kubernetes Jobs**: https://kubernetes.io/docs/concepts/workloads/controllers/job/
- **Azure ACR**: https://docs.microsoft.com/en-us/azure/container-registry/
- **Docker Best Practices**: https://docs.docker.com/develop/dev-best-practices/

---

*This training guide covers the complete Good Morning flow implementation. Use this pattern as a template for deploying your own production workflows on Azure Kubernetes Service with Prefect.*