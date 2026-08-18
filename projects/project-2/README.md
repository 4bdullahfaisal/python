# GitHub Repository Cleaner

## Overview
A Python script that automatically identifies and archives old, unused GitHub repositories, helping you maintain a clean and organized GitHub profile.

## Project Structure
```
~/github-repo-cleaner/
├── github_cleaner.py
└── stale_repos_report.md
```

## Implementation Steps

### Step 1: Install Required Package

```bash
# Install requests for GitHub API calls
pip install requests
```

### Step 2: Create the Cleaner Script

Create `github_cleaner.py` with the following content:

```python
import requests
import datetime
import json
from typing import List, Dict

class GitHubCleaner:
    def __init__(self, token, username):
        self.token = token
        self.username = username
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        self.base_url = "https://api.github.com"
    
    def get_repos(self) -> List[Dict]:
        """Get all repositories for the user"""
        url = f"{self.base_url}/users/{self.username}/repos"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_repo_details(self, repo_name: str) -> Dict:
        """Get detailed info about a repository"""
        url = f"{self.base_url}/repos/{self.username}/{repo_name}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def find_stale_repos(self, days_threshold=180) -> List[Dict]:
        """Find repos with no activity in X days"""
        repos = self.get_repos()
        stale_repos = []
        cutoff_date = datetime.datetime.now() - datetime.timedelta(days=days_threshold)
        
        for repo in repos:
            # Get last push date
            try:
                last_push = datetime.datetime.strptime(
                    repo['pushed_at'], 
                    "%Y-%m-%dT%H:%M:%SZ"
                )
            except:
                last_push = datetime.datetime.now()
            
            age_days = (datetime.datetime.now() - last_push).days
            
            if age_days > days_threshold:
                stale_repos.append({
                    "name": repo['name'],
                    "last_activity": repo['pushed_at'],
                    "age_days": age_days,
                    "url": repo['html_url'],
                    "description": repo['description']
                })
        
        return stale_repos
    
    def archive_repo(self, repo_name: str) -> bool:
        """Archive a repository (set to private)"""
        url = f"{self.base_url}/repos/{self.username}/{repo_name}"
        data = {"private": True}
        response = requests.patch(url, headers=self.headers, json=data)
        return response.status_code == 200
    
    def generate_report(self, stale_repos: List[Dict]) -> str:
        """Generate a nice report of stale repositories"""
        report = f"""
# Stale Repository Report

Generated: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}

## Summary
Total stale repos: {len(stale_repos)}

## Details
"""
        for repo in stale_repos:
            report += f"""
### {repo['name']}
- **Age:** {repo['age_days']} days inactive
- **Last activity:** {repo['last_activity']}
- **Description:** {repo['description'] or 'No description'}
- **URL:** {repo['url']}
"""
        
        return report

# Usage
if __name__ == "__main__":
    # You'd need a GitHub personal access token
    # Generate one at: Settings → Developer settings → Personal access tokens
    
    TOKEN = "YOUR_GITHUB_TOKEN"  # Replace with your token
    USERNAME = "YOUR_GITHUB_USERNAME"  # Replace with your username
    
    cleaner = GitHubCleaner(TOKEN, USERNAME)
    
    # Find stale repos
    stale = cleaner.find_stale_repos(days_threshold=30)  # 30 days for demo
    
    if stale:
        print(f"Found {len(stale)} stale repositories")
        report = cleaner.generate_report(stale)
        print(report)
        
        # Save report to file
        with open("stale_repos_report.md", "w") as f:
            f.write(report)
        
        # Ask user if they want to archive
        response = input("\nArchive these repositories? (y/N): ")
        if response.lower() == 'y':
            for repo in stale:
                success = cleaner.archive_repo(repo['name'])
                if success:
                    print(f"✅ Archived: {repo['name']}")
                else:
                    print(f"❌ Failed to archive: {repo['name']}")
    else:
        print("No stale repositories found! ✅")
```

### Step 3: Run the Cleaner

```bash
python3 github_cleaner.py
```

## Testing

### View Report Results
```bash
cat stale_repos_report.md
```

### Test With a Lower Threshold
Edit the script to change `days_threshold=30` to a lower number to find more repositories:

```python
stale = cleaner.find_stale_repos(days_threshold=7)  # Test with 7 days
```

Run the cleaner again:
```bash
python3 github_cleaner.py
```

The script should display stale repositories in the console and generate a report file.

## Key Features

- **Stale repository detection** with configurable inactivity threshold
- **Detailed reporting** with Markdown output for easy viewing
- **Automatic archiving** (sets repositories to private)
- **Interactive confirmation** before archiving
- **Timestamped reports** for tracking cleanup history
- **Comprehensive repository details** including age, last activity, and description
- **Error handling** for API failures and missing repositories

## Usage

1. Generate a GitHub Personal Access Token with `repo` scope
2. Replace `YOUR_GITHUB_TOKEN` and `YOUR_GITHUB_USERNAME` in the script
3. Install dependencies: `pip install requests`
4. Run the cleaner: `python3 github_cleaner.py`
5. Review the report displayed in console
6. Check the generated `stale_repos_report.md` file
7. Confirm archiving when prompted
8. Archived repositories will be marked as private

## Configuration Options

The script uses these configurable parameters:

| Setting | Description | Default |
|---------|-------------|---------|
| `days_threshold` | Days of inactivity to consider stale | 30 (demo) / 180 (production) |
| `TOKEN` | GitHub Personal Access Token | Required |
| `USERNAME` | GitHub username | Required |

## Technical Notes

- Uses GitHub REST API v3 for all operations
- Authentication via Personal Access Token with `repo` scope
- Repository age calculated from `pushed_at` timestamp
- Archiving sets repositories to private (not deleted)
- Report saved as Markdown for easy viewing
- Console output shows real-time progress
- API errors are raised as exceptions for debugging

## Learning Outcomes

- GitHub API integration with Python
- API authentication using Personal Access Tokens
- Data filtering and analysis (finding stale repositories)
- Report generation in Markdown format
- Interactive user prompts for confirmation
- JSON data handling from API responses
- File I/O operations for report saving
