# Prefect 3 Demo: URL Health Checker Flow

This demo showcases how to create, deploy, and run Prefect 3 flows using our Azure Kubernetes Service (AKS) infrastructure.

## 🎯 Demo Objectives

By the end of this demo, you will understand:
- How to create Prefect 3 flows with tasks
- How to deploy flows to a Prefect server running on Azure
- How to monitor and manage flow runs through the Prefect UI
- How to handle errors, retries, and logging in Prefect
- How workflows can be triggered and scheduled

---

## 📋 Demo Agenda (15-20 minutes)

### 1. **Introduction** (2 minutes)
- What is Prefect and why use it for workflow orchestration
- Overview of our Azure infrastructure setup
- Demo flow: URL Health Checker

### 2. **Code Walkthrough** (3 minutes)
- Explain the simple flow structure
- Show tasks, flows, and error handling
- Highlight Prefect 3 features

### 3. **Local Development** (3 minutes)
- Install dependencies and run flow locally
- Show logging and task execution

### 4. **Deployment to Azure** (5 minutes)
- Connect to Prefect server running on AKS
- Deploy the flow
- Show deployment in Prefect UI

### 5. **Flow Execution & Monitoring** (5 minutes)
- Trigger flow runs from UI
- Monitor execution in real-time
- Show logs, metrics, and error handling

### 6. **Q&A and Next Steps** (2-3 minutes)

---

## 🚀 Demo Steps & Commands

### Prerequisites Check

Ensure you have access to:
- Azure Prefect server: `http://20.185.215.249`
- Python 3.9+ with Poetry installed
- Internet connectivity for URL testing

---

### Step 1: Introduction & Setup

**Talk Track:**
> "Today we'll demonstrate Prefect 3, a modern workflow orchestration platform. Our infrastructure runs on Azure Kubernetes Service, providing scalable and reliable workflow execution. We'll deploy a URL health checker that monitors website availability."

**Show the infrastructure:**
```bash
# Show our Prefect server is running
kubectl get pods -n prefect

# Show external access
kubectl get service -n ingress-nginx
```

**Expected Output:**
```
NAME                              READY   STATUS    RESTARTS   AGE
prefect-server-6bcfcff848-f6lsx   1/1     Running   0          2h

nginx-ingress-ingress-nginx-controller   LoadBalancer   20.185.215.249
```

---

### Step 2: Code Walkthrough

**Talk Track:**
> "Let's examine our URL health checker flow. This demonstrates key Prefect concepts: tasks for individual work units, flows for orchestration, and built-in error handling."

**Show the code:**
```bash
cd prefect-examples/url-health-checker
cat simple_health_checker.py
```

**Key Points to Highlight:**
- `@task` decorator with retry configuration
- `@flow` decorator for orchestration
- Error handling with try/catch
- Return values and data passing between tasks
- Type hints for better code quality

```python
@task(retries=2)  # ← Built-in retry mechanism
def check_url(url: str) -> Dict[str, any]:
    # Task logic here

@flow  # ← Flow orchestration
def url_health_checker(urls: List[str]) -> str:
    # Flow logic here
```

---

### Step 3: Local Development & Testing

**Talk Track:**
> "Before deploying to production, let's test locally. This shows how Prefect provides rich logging and execution feedback during development."

**Install dependencies:**
```bash
# Install dependencies
poetry install

# Or with pip if Poetry not available
pip install prefect httpx
```

**Run the flow locally:**
```bash
python simple_health_checker.py
```

**Expected Output:**
```
14:23:45.123 | INFO    | prefect.engine - Created flow run 'url-health-checker' for flow 'url-health-checker'
14:23:45.124 | INFO    | Flow run 'url-health-checker' - Created task run 'check_url-0' for task 'check_url'
14:23:45.456 | INFO    | Task run 'check_url-0' - Finished in state Completed()
...
Health Check Report
====================
Total URLs: 3
Healthy: 2 (66.7%)
Failed: 1

✅ https://www.google.com - 200
❌ https://httpstat.us/404 - 404
✅ https://www.github.com - 200
```

**Key Points to Explain:**
- Rich logging with timestamps
- Task state tracking (Created → Running → Completed)
- Clear output formatting
- Error handling in action

---

### Step 4: Connect to Azure Prefect Server

**Talk Track:**
> "Now let's connect to our production Prefect server running on Azure. This allows us to deploy flows that can be scheduled, monitored, and scaled."

**Configure Prefect to use Azure server:**
```bash
# Set the API URL to our Azure Prefect server
prefect config set PREFECT_API_URL="http://20.185.215.249/api"

# Verify connection
prefect server database check-health
```

**Expected Output:**
```
Database is healthy!
```

**Show the Prefect UI:**
```bash
# Open browser to Prefect UI
echo "Open: http://20.185.215.249"
```

**In Browser - Show:**
- Dashboard with flow runs
- Flows section (currently empty)
- Work pools and workers
- Clean, modern UI

---

### Step 5: Deploy the Flow

**Talk Track:**
> "Deploying a flow makes it available for scheduling and execution on our Azure infrastructure. Prefect handles the deployment, versioning, and execution environment."

**Create a deployment script:**
```bash
# Create deployment file
cat > deploy_flow.py << 'EOF'
from simple_health_checker import url_health_checker

if __name__ == "__main__":
    # Deploy the flow with a work pool
    url_health_checker.serve(
        name="demo-url-health-checker",
        tags=["demo", "health-check", "url-monitoring"],
        description="Demo flow for checking URL health and generating reports",
        version="1.0.0"
    )
EOF
```

**Deploy the flow:**
```bash
python deploy_flow.py
```

**Expected Output:**
```
Your flow 'url-health-checker' is being served and polling for scheduled runs!
To trigger a run for this flow, use the following command:
    prefect deployment run 'url-health-checker/demo-url-health-checker'

You can also run your flow via the Prefect UI: http://20.185.215.249/flows
```

**In Browser - Show:**
- New flow appears in Flows section
- Deployment details and configuration
- Flow code and structure

---

### Step 6: Execute and Monitor Flow

**Talk Track:**
> "Now let's trigger a flow run and monitor its execution in real-time. This demonstrates Prefect's monitoring capabilities and how we can track workflow progress."

**Trigger a flow run:**
```bash
# Trigger flow run from command line
prefect deployment run 'url-health-checker/demo-url-health-checker'
```

**Alternative - Trigger from UI:**
- Click "Run" button in Prefect UI
- Show quick run options
- Custom parameters (if time permits)

**Monitor execution:**
```bash
# Watch recent flow runs
prefect flow-run ls --limit 5
```

**In Browser - Show:**
- Real-time flow run dashboard
- Task execution progress
- Logs streaming live
- Flow run timeline
- Success/failure states

**Expected UI Elements:**
- ✅ Task completions in real-time
- 📊 Execution timeline
- 📝 Detailed logs for each task
- 🔄 Retry attempts (if any URLs fail)

---

### Step 7: Advanced Features Demo

**Talk Track:**
> "Let's explore some advanced Prefect features that make it powerful for production workflows."

**Show retries in action:**
```bash
# Create a flow with intentional failures to show retries
cat > demo_retries.py << 'EOF'
from simple_health_checker import url_health_checker

# URLs that will trigger retries
problematic_urls = [
    "https://www.google.com",           # Should work
    "https://httpstat.us/500",          # Server error - will retry
    "https://nonexistent-site-12345.com",  # DNS failure - will retry
    "https://httpstat.us/200?sleep=15000",  # Timeout - will retry
]

if __name__ == "__main__":
    result = url_health_checker(problematic_urls)
EOF

python demo_retries.py
```

**In UI - Show:**
- Retry attempts in task details
- Different failure reasons
- Task duration and timing
- Log levels and error messages

**Show flow scheduling (if time permits):**
```bash
# Show how to schedule flows
prefect deployment run 'url-health-checker/demo-url-health-checker' --param urls='["https://www.google.com","https://www.github.com"]'
```

---

### Step 8: Production Features Overview

**Talk Track:**
> "In production, Prefect provides enterprise-grade features for workflow management."

**Show work pools:**
```bash
# List work pools
prefect work-pool ls
```

**In UI - Demonstrate:**
- **Work Pools**: Show how flows execute on different infrastructure
- **Schedules**: How to set up recurring workflows
- **Notifications**: Slack/email alerts for failures
- **Flow Run History**: Historical execution data
- **Metrics Dashboard**: Performance analytics

**Key Production Benefits:**
- **Scalability**: Runs on Kubernetes with auto-scaling
- **Reliability**: Built-in retries, error handling, and recovery
- **Observability**: Comprehensive logging and monitoring
- **Security**: Role-based access control and audit trails

---

## 🎤 Speaking Notes & Key Messages

### Opening (What is Prefect?)
> "Prefect is a workflow orchestration platform that makes it easy to build, deploy, and monitor data pipelines and automation workflows. Unlike traditional cron jobs or simple scripts, Prefect provides built-in retry logic, dependency management, and comprehensive monitoring."

### Why Azure + Prefect?
> "By running Prefect on Azure Kubernetes Service, we get enterprise-grade scalability and reliability. Our infrastructure can automatically scale based on workload demands, and we have built-in high availability and disaster recovery."

### Key Value Propositions:
1. **Developer Experience**: Simple Python decorators turn functions into robust workflows
2. **Operational Excellence**: Rich UI for monitoring, scheduling, and managing workflows
3. **Enterprise Ready**: Scales from development to production with the same codebase
4. **Cost Effective**: Our Azure setup costs ~$100/month but can handle significant workloads

### Demo Transitions:
- **Code → Local**: "Let's see how this works in development..."
- **Local → Azure**: "Now let's deploy this to our production environment..."
- **Deployment → Execution**: "Let's trigger a run and watch it execute..."
- **Execution → Monitoring**: "Here's how we monitor and troubleshoot in production..."

---

## 🔧 Demo Preparation Checklist

### Before the Demo:
- [ ] Verify Prefect server is running: `kubectl get pods -n prefect`
- [ ] Test external access: `curl http://20.185.215.249/api/health`
- [ ] Install dependencies locally: `poetry install`
- [ ] Test flow locally: `python simple_health_checker.py`
- [ ] Prepare demo URLs (mix of working/failing for interest)
- [ ] Clear any old deployments in UI for clean demo

### During Demo Preparation:
- [ ] Have browser tabs ready: Prefect UI, Azure Portal
- [ ] Terminal with proper directory and environment
- [ ] Backup commands ready in case of network issues
- [ ] Screenshot fallbacks for critical UI demonstrations

### Demo Recovery Plans:
- **Network Issues**: Have screenshots of expected outputs
- **Azure Issues**: Fall back to local Prefect server demo
- **Deployment Issues**: Have pre-deployed flow ready as backup
- **Time Constraints**: Focus on core concepts, skip advanced features

---

## 🎯 Learning Outcomes

After this demo, participants should understand:

### Technical Concepts:
- How to structure Prefect flows and tasks
- Deployment process to production infrastructure
- Monitoring and debugging workflow executions
- Error handling and retry mechanisms

### Business Value:
- Workflow automation reduces manual effort
- Built-in monitoring prevents silent failures
- Scalable infrastructure handles growth
- Developer-friendly tools accelerate delivery

### Next Steps:
- Implement workflows for their own use cases
- Explore scheduling and notifications
- Consider integration with existing systems
- Plan production deployment strategy

---

## 📞 Q&A Preparation

### Common Questions:

**Q: How does this compare to Airflow?**
A: Prefect 3 offers a more modern developer experience with native Python, better error handling, and simpler deployment. Our Azure setup provides better scalability than typical Airflow deployments.

**Q: What about costs and scaling?**
A: Our current setup (~$100/month) can handle hundreds of flows. Kubernetes auto-scaling means we only pay for what we use, and can scale to thousands of flows if needed.

**Q: How do we handle sensitive data?**
A: Prefect integrates with Azure Key Vault for secrets management. Our PostgreSQL database is private, and we can implement additional security layers as needed.

**Q: What about backup and disaster recovery?**
A: Our infrastructure includes automated PostgreSQL backups, and the entire setup is defined as Infrastructure as Code for quick recovery.

---

This demo guide provides a structured approach to showcasing Prefect 3's capabilities while highlighting the value of our Azure infrastructure investment.