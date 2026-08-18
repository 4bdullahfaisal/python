# Python — For DevOps

---

## What is Python?

Python is a high-level, interpreted programming language known for its readability and simplicity.

**Analogy:** Python is like writing instructions in plain English that the computer understands.

---

## Why Python for DevOps?

| What You've Been Doing | What Python Lets You Do |
| :--- | :--- |
| Manually typing `ls`, `grep`, `awk` | Write scripts that do it automatically every hour |
| Checking logs by opening files | Build a dashboard that watches logs in real-time |
| Manually restarting services | Write a script that checks health and auto-restarts |
| Clicking in AWS console | Write code that provisions 50 servers in seconds |

### Python is the #1 language for DevOps because:
- It's installed on almost every Linux server
- It has libraries for EVERYTHING (AWS, Kubernetes, Docker, APIs)
- It's readable — your team can understand your code
- It works on Windows, Mac, and Linux

---

## Python vs Bash | When to Use What

| Use Bash When | Use Python When |
| :--- | :--- |
| Simple one-liners | Complex logic (if/else, loops) |
| Gluing commands together | Working with APIs and JSON |
| Quick file operations | Building CLI tools |
| String manipulation | Handling many data formats |
| Running other commands | Writing production-grade automation |

---

## Phase 3.1: Python Basics Refresher

## 1: Setting Up Python

```bash
# Check if Python is installed
python3 --version
# Should be 3.8 or higher

# Create a project folder
mkdir ~/devops-learning/python-devops
cd ~/devops-learning/python-devops

# Create a virtual environment (best practice)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Your prompt should now show (venv)
# Upgrade pip
pip install --upgrade pip
```

### Virtual Environment Explained

| Concept | Meaning |
|---------|---------|
| Virtual Environment | Isolated Python environment per project |
| Why use it? | Prevents conflicts between project dependencies |
| How to activate | `source venv/bin/activate` |
| How to deactivate | `deactivate` |
| How to install packages | `pip install package-name` |

---

## 2: Python Fundamentals Quick Refresher

```python
# Variables and Data Types
name = "Abdullah"          # String
age = 22                   # Integer
height = 5.9               # Float
is_devops = True           # Boolean
skills = ["Linux", "Docker", "Python"]  # List

# Conditional Statements
if age >= 18:
    print("You are an adult")
elif age >= 13:
    print("You are a teenager")
else:
    print("You are a child")

# Loops
# For loop - iterating over a list
for skill in skills:
    print(f"I know {skill}")

# While loop - runs until condition is false
counter = 0
while counter < 5:
    print(f"Count: {counter}")
    counter += 1

# Functions
def greet(name, greeting="Hello"):
    """This is a docstring explaining the function"""
    return f"{greeting}, {name}!"

# Calling the function
message = greet("Abdullah")
print(message)  # Hello, Abdullah!

# With custom greeting
message = greet("Ali", "Assalam-o-Alaikum")
print(message)  # Assalam-o-Alaikum, Ali!

# Lists and Dictionaries
# List (ordered, indexed)
servers = ["web1", "web2", "db1"]
servers.append("cache1")
print(servers[0])  # web1

# Dictionary (key-value pairs)
server_config = {
    "name": "web1",
    "ip": "192.168.1.10",
    "role": "web",
    "status": "running"
}
print(server_config["ip"])  # 192.168.1.10

# List Comprehension (Pythonic way to create lists)
squares = [x**2 for x in range(5)]
print(squares)  # [0, 1, 4, 9, 16]

# Error Handling
try:
    result = 10 / 0
except ZeroDivisionError:
    print("Cannot divide by zero!")
except Exception as e:
    print(f"Unexpected error: {e}")
finally:
    print("This always runs")
```

---

## 3: File Operations (Critical for DevOps)

**Why this matters:** You'll constantly read/write config files, logs, and deployment manifests.

```python
# Create a file: file_operations.py

import os
import json

# 1. Reading files
def read_log_file(filepath):
    """Read and return all lines from a log file"""
    try:
        with open(filepath, 'r') as file:
            return file.readlines()
    except FileNotFoundError:
        print(f"Error: {filepath} not found")
        return []

# 2. Writing files
def write_config(data, filepath):
    """Write configuration data to a file"""
    with open(filepath, 'w') as file:
        file.write(data)

# 3. Appending to files
def append_to_log(message, filepath):
    """Add a new line to a log file"""
    with open(filepath, 'a') as file:
        file.write(f"{message}\n")

# 4. Checking if file exists
def file_exists(filepath):
    return os.path.exists(filepath)

# 5. Reading JSON files
def read_json(filepath):
    with open(filepath, 'r') as f:
        return json.load(f)

# 6. Writing JSON files
def write_json(data, filepath):
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)

# Practice!
if __name__ == "__main__":
    # Create a test log
    write_config("INFO: Server started\n", "app.log")
    append_to_log("INFO: User logged in", "app.log")
    
    # Read it back
    lines = read_log_file("app.log")
    for line in lines:
        print(f"Log: {line.strip()}")
    
    # Check if file exists
    print(f"App.log exists? {file_exists('app.log')}")
```

---

## 4: Environment Variables (The DevOps Standard)

**Why this matters:** Never hardcode passwords, API keys, or config values. Use environment variables.

```python
# Create env_reader.py

import os
import sys

# Read environment variables
def get_env_var(key, default=None):
    """Safely get an environment variable"""
    value = os.environ.get(key)
    if value is None:
        if default is not None:
            return default
        else:
            print(f"Error: {key} environment variable not set")
            sys.exit(1)
    return value

# Example usage
if __name__ == "__main__":
    # Set environment variable first:
    # export DATABASE_URL="postgresql://localhost/mydb"
    # On Windows: set DATABASE_URL=postgresql://localhost/mydb
    
    db_url = get_env_var("DATABASE_URL", "postgresql://localhost/default")
    print(f"Using database: {db_url}")
    
    # For sensitive data (like API keys)
    api_key = get_env_var("API_KEY")
    print(f"API Key: {api_key[:4]}... (redacted)")
```

**Test it:**
```bash
export API_KEY="my-super-secret-key-12345"
python3 env_reader.py
```

---

## 5: Subprocess (Running Linux Commands from Python)

**This is the MOST IMPORTANT DevOps pattern.** You'll use this daily to interact with the OS.

```python
# Create subprocess_demo.py

import subprocess
import sys

def run_command(cmd):
    """Run a shell command and return output"""
    try:
        result = subprocess.run(
            cmd, 
            shell=True, 
            capture_output=True, 
            text=True,
            check=True
        )
        return result.stdout, result.stderr, result.returncode
    except subprocess.CalledProcessError as e:
        print(f"Command failed with exit code {e.returncode}")
        print(f"Error: {e.stderr}")
        return None, e.stderr, e.returncode

def run_command_safe(cmd):
    """Run command and return stdout or None if fails"""
    try:
        result = subprocess.run(
            cmd, 
            shell=True, 
            capture_output=True, 
            text=True,
            check=False
        )
        if result.returncode == 0:
            return result.stdout.strip()
        else:
            print(f"Command failed: {cmd}")
            return None
    except Exception as e:
        print(f"Error running command: {e}")
        return None

# Examples
if __name__ == "__main__":
    # 1. List files
    stdout, stderr, code = run_command("ls -la /tmp")
    print("Files in /tmp:")
    print(stdout)
    
    # 2. Check disk usage
    stdout, _, _ = run_command("df -h /")
    print("\nDisk usage:")
    print(stdout)
    
    # 3. Check if a process is running
    process = "nginx"
    stdout, _, _ = run_command(f"ps aux | grep {process} | grep -v grep")
    if stdout:
        print(f"\n{process} is running:")
        print(stdout)
    else:
        print(f"\n{process} is NOT running")
    
    # 4. Create a file via command
    run_command("echo 'Hello from Python' > test.txt")
    stdout, _, _ = run_command("cat test.txt")
    print(f"\nFile contents: {stdout}")
    
    # 5. Safe command execution
    docker_version = run_command_safe("docker --version")
    if docker_version:
        print(f"Docker is installed: {docker_version}")
    else:
        print("Docker is not installed")
```

---

## 6: Working with JSON and YAML

**Why this matters:** Kubernetes, Terraform, Ansible, and Cloud APIs all use JSON/YAML.

```python
# Create json_yaml_demo.py

import json
import yaml  # pip install pyyaml

# 1. JSON (used by AWS, Docker, GitHub APIs)
def json_demo():
    # Python dict → JSON string
    config = {
        "app_name": "devops-app",
        "version": "1.0.0",
        "environments": ["dev", "staging", "prod"],
        "database": {
            "host": "localhost",
            "port": 5432
        }
    }
    
    json_string = json.dumps(config, indent=2)
    print("JSON Output:")
    print(json_string)
    
    # Write to file
    with open("config.json", "w") as f:
        json.dump(config, f, indent=2)
    
    # Read back from file
    with open("config.json", "r") as f:
        loaded_config = json.load(f)
    print(f"\nLoaded JSON: {loaded_config['app_name']}")
    
    return config

# 2. YAML (used by Kubernetes, Docker Compose, Ansible)
def yaml_demo():
    # Python dict → YAML string
    k8s_deployment = {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": {
            "name": "my-app",
            "labels": {"app": "my-app"}
        },
        "spec": {
            "replicas": 3,
            "selector": {"matchLabels": {"app": "my-app"}},
            "template": {
                "metadata": {"labels": {"app": "my-app"}},
                "spec": {
                    "containers": [{
                        "name": "app",
                        "image": "nginx:latest",
                        "ports": [{"containerPort": 80}]
                    }]
                }
            }
        }
    }
    
    yaml_string = yaml.dump(k8s_deployment, default_flow_style=False)
    print("\nYAML Output:")
    print(yaml_string)
    
    # Write to file
    with open("deployment.yaml", "w") as f:
        yaml.dump(k8s_deployment, f, default_flow_style=False)
    
    # Read back from file
    with open("deployment.yaml", "r") as f:
        loaded_yaml = yaml.safe_load(f)
    print(f"\nLoaded YAML: Deployment name = {loaded_yaml['metadata']['name']}")

if __name__ == "__main__":
    json_demo()
    yaml_demo()
```

**Install YAML library:**
```bash
pip install pyyaml
```

---

## 7: HTTP Requests (Talking to APIs)

**Why this matters:** You'll interact with GitHub API, Jenkins API, Cloud APIs, Slack API, etc.

```python
# Create api_client.py

import requests  # pip install requests
import json
import time

# 1. GitHub API - Get repository info
def get_github_repo(repo_name):
    """Fetch repository info from GitHub"""
    url = f"https://api.github.com/repos/{repo_name}"
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raises exception for 4xx/5xx
        data = response.json()
        
        print(f"Repository: {data['full_name']}")
        print(f"Description: {data['description']}")
        print(f"Stars: {data['stargazers_count']}")
        print(f"Forks: {data['forks_count']}")
        return data
    except requests.exceptions.RequestException as e:
        print(f"Error fetching repo: {e}")
        return None

# 2. Send Slack alert
def send_slack_alert(webhook_url, message):
    """Send a message to Slack channel"""
    data = {"text": message}
    try:
        response = requests.post(webhook_url, json=data)
        response.raise_for_status()
        print("Slack alert sent successfully!")
    except requests.exceptions.RequestException as e:
        print(f"Failed to send Slack alert: {e}")

# 3. Check website health
def check_website_health(url, timeout=5):
    """Check if a website is responding"""
    try:
        start_time = time.time()
        response = requests.get(url, timeout=timeout)
        elapsed_time = time.time() - start_time
        
        if response.status_code == 200:
            print(f"✅ {url} is UP (Response time: {elapsed_time:.2f}s)")
            return True, elapsed_time
        else:
            print(f"⚠️ {url} returned status {response.status_code}")
            return False, elapsed_time
    except requests.exceptions.Timeout:
        print(f"❌ {url} TIMEOUT (took longer than {timeout}s)")
        return False, None
    except requests.exceptions.ConnectionError:
        print(f"❌ {url} is DOWN (connection refused)")
        return False, None

if __name__ == "__main__":
    # Test GitHub API
    get_github_repo("kubernetes/kubernetes")
    
    # Test website health checker
    check_website_health("https://google.com")
    check_website_health("https://nonexistent-site-12345.com")
```

**Install requests:**
```bash
pip install requests
```

---

## Python DevOps Cheat Sheet

```python
# Imports you'll use daily
import os
import sys
import json
import yaml          # pip install pyyaml
import requests      # pip install requests
import subprocess
import datetime
import time
import logging

# Read file
with open('file.txt', 'r') as f:
    content = f.read()

# Write file
with open('file.txt', 'w') as f:
    f.write('content')

# Append to file
with open('file.txt', 'a') as f:
    f.write('new line')

# Run command
subprocess.run(['ls', '-la'], capture_output=True, text=True)

# Get env var
os.environ.get('MY_VAR', 'default')

# Parse JSON
data = json.loads('{"key": "value"}')

# Parse YAML
data = yaml.safe_load('key: value')

# HTTP request
response = requests.get('https://api.github.com')
data = response.json()

# Logging
import logging
logging.basicConfig(level=logging.INFO)
logging.info('Application started')

# Error handling
try:
    result = 10 / 0
except ZeroDivisionError:
    print('Cannot divide by zero!')
except Exception as e:
    print(f'Unexpected error: {e}')
finally:
    print('This always runs')

# List comprehension
squares = [x**2 for x in range(5)]

# Check if file exists
if os.path.exists('/path/to/file'):
    print('File exists')

# Get current directory
cwd = os.getcwd()

# Join paths
path = os.path.join('/home/user', 'file.txt')

# Sleep (pause execution)
time.sleep(5)

# Get current time
now = datetime.datetime.now()
print(now.strftime("%Y-%m-%d %H:%M:%S"))
```

---

## Common Interview Questions

| Question | Answer |
| :--- | :--- |
| **Why use Python over Bash?** | Python is more readable, has better error handling, and has libraries for APIs, JSON, YAML |
| **What is `subprocess`?** | Module to run system commands from Python |
| **How do you handle secrets?** | Use environment variables, never hardcode |
| **What's a virtual environment?** | Isolated Python environment per project |
| **How do you parse JSON?** | `json.loads()` for strings, `json.load()` for files |
| **How do you make an HTTP request?** | Use the `requests` library |
| **What is the difference between `subprocess.run()` and `os.system()`?** | `subprocess.run()` gives more control, better security, and captures output |
| **How do you handle errors in Python?** | Use try/except blocks |

---

## Installation Summary

```bash
# Install essential Python libraries
pip install requests
pip install pyyaml
pip install psutil
pip install boto3  # AWS SDK
pip install kubernetes  # Kubernetes client
```

---
