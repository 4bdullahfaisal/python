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
    
    TOKEN = " ur_token "  # Replace with your token
    USERNAME = " ur_username "  # Replace with your username
    
    cleaner = GitHubCleaner(TOKEN, USERNAME)
    
    # Find stale repos
    stale = cleaner.find_stale_repos(days_threshold=7)  # 7 days for demo
    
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