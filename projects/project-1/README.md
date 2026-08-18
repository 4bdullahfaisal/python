# System Health Monitor

## Overview
A Python script that monitors your system resources (CPU, memory, disk) and critical services, alerting you when thresholds are exceeded or services fail.

## Project Structure
```
~/system-health-monitor/
├── system_monitor.py
├── monitor_config.json
└── system_monitor.log
```

## Implementation Steps

### Step 1: Install Required Package

```bash
# Install psutil for system monitoring
pip install psutil
```

### Step 2: Create the Monitoring Script

Create `system_monitor.py` with the following content:

```python
import subprocess
import psutil
import datetime
import json
import os
from pathlib import Path

class SystemMonitor:
    def __init__(self, config_file="monitor_config.json"):
        self.config = self.load_config(config_file)
        self.log_file = self.config.get("log_file", "system_monitor.log")
        
    def load_config(self, config_file):
        """Load configuration from JSON file"""
        default_config = {
            "cpu_threshold": 80,
            "memory_threshold": 80,
            "disk_threshold": 80,
            "log_file": "system_monitor.log",
            "check_interval": 60,
            "services": ["nginx", "docker", "ssh"]
        }
        
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config = json.load(f)
                return {**default_config, **config}
        else:
            with open(config_file, 'w') as f:
                json.dump(default_config, f, indent=2)
            print(f"Created default config: {config_file}")
            return default_config
    
    def get_cpu_usage(self):
        """Get CPU usage percentage"""
        return psutil.cpu_percent(interval=1)
    
    def get_memory_usage(self):
        """Get memory usage percentage"""
        memory = psutil.virtual_memory()
        return memory.percent
    
    def get_disk_usage(self, path="/"):
        """Get disk usage percentage"""
        disk = psutil.disk_usage(path)
        return disk.percent
    
    def check_service(self, service_name):
        """Check if a service is running"""
        try:
            result = subprocess.run(
                ["systemctl", "is-active", service_name],
                capture_output=True,
                text=True,
                check=False
            )
            return result.stdout.strip() == "active"
        except FileNotFoundError:
            try:
                result = subprocess.run(
                    ["ps", "aux", "|", "grep", service_name, "|", "grep", "-v", "grep"],
                    shell=True,
                    capture_output=True,
                    text=True
                )
                return bool(result.stdout.strip())
            except:
                return False
    
    def log_message(self, message, level="INFO"):
        """Write a message to the log file with timestamp"""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}\n"
        
        with open(self.log_file, "a") as f:
            f.write(log_entry)
        
        print(log_entry.strip())
    
    def check_system(self):
        """Run all health checks"""
        issues_found = False
        
        # Check CPU
        cpu = self.get_cpu_usage()
        if cpu > self.config["cpu_threshold"]:
            self.log_message(f"CPU usage is high: {cpu}%", "WARNING")
            issues_found = True
        else:
            self.log_message(f"CPU usage: {cpu}%", "DEBUG")
        
        # Check Memory
        memory = self.get_memory_usage()
        if memory > self.config["memory_threshold"]:
            self.log_message(f"Memory usage is high: {memory}%", "WARNING")
            issues_found = True
        else:
            self.log_message(f"Memory usage: {memory}%", "DEBUG")
        
        # Check Disk
        disk = self.get_disk_usage()
        if disk > self.config["disk_threshold"]:
            self.log_message(f"Disk usage is high: {disk}%", "WARNING")
            issues_found = True
        else:
            self.log_message(f"Disk usage: {disk}%", "DEBUG")
        
        # Check services
        for service in self.config["services"]:
            if self.check_service(service):
                self.log_message(f"Service {service} is running", "DEBUG")
            else:
                self.log_message(f"Service {service} is NOT running!", "ERROR")
                issues_found = True
        
        if not issues_found:
            self.log_message("All systems healthy ✅", "INFO")
        
        return issues_found

if __name__ == "__main__":
    monitor = SystemMonitor()
    print("Running system health check...")
    monitor.check_system()
    
    print(f"\nCheck the log file: {monitor.log_file}")
    print(f"Config file created: monitor_config.json")
    print("\nTo run continuously, use:")
    print("  while true; do python3 system_monitor.py; sleep 60; done")
```

### Step 3: Run the Monitor

```bash
python3 system_monitor.py
```

## Testing

### View Log Results
```bash
cat system_monitor.log
```

### Test Alert System
Edit `monitor_config.json` and change a threshold to trigger warnings:

```bash
# Change cpu_threshold from 80 to 1
nano monitor_config.json
```

Then run the monitor again:
```bash
python3 system_monitor.py
```

The script should display warning messages in the console and log file.

## Key Features

- **CPU monitoring** with configurable threshold alerts
- **Memory monitoring** with percentage-based warnings
- **Disk usage tracking** with customizable thresholds
- **Service health checks** for critical system services
- **JSON configuration** for easy threshold adjustments
- **Timestamped logging** for audit and debugging
- **Real-time alerts** displayed in console and written to log file

## Usage

1. Install dependencies: `pip install psutil`
2. Run the monitor: `python3 system_monitor.py`
3. Check results in console and `system_monitor.log`
4. Modify thresholds in `monitor_config.json` as needed
5. For continuous monitoring: `while true; do python3 system_monitor.py; sleep 60; done`
6. Press `Ctrl+C` to stop continuous monitoring

## Configuration Options

The `monitor_config.json` file controls all thresholds:

| Setting | Description | Default |
|---------|-------------|---------|
| `cpu_threshold` | CPU usage warning level (%) | 80 |
| `memory_threshold` | Memory usage warning level (%) | 80 |
| `disk_threshold` | Disk usage warning level (%) | 80 |
| `log_file` | Path to log file | system_monitor.log |
| `check_interval` | Seconds between checks | 60 |
| `services` | List of services to monitor | ["nginx", "docker", "ssh"] |

## Technical Notes

- The script uses `psutil` for cross-platform system monitoring
- Service checking uses `systemctl` on Linux, falls back to `ps aux` on other platforms
- Configuration auto-creates with defaults if not present
- Log levels: INFO (healthy), WARNING (threshold exceeded), ERROR (service down), DEBUG (normal status)
- The `check_system()` method returns `True` if any issues are found

## Learning Outcomes

- Python system monitoring with `psutil` library
- JSON configuration management in Python
- Subprocess management for service checking
- File I/O operations for logging
- Class-based Python architecture
- Threshold-based alerting systems
- Cross-platform compatibility considerations
