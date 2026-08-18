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
