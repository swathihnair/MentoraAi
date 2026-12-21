"""
GitHub Profile Analysis Service

Fetches and analyzes GitHub profiles using GitHub REST API.
"""

import logging
import requests
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from uuid import UUID
from collections import defaultdict

from app.models.career import GitHubAnalysis

logger = logging.getLogger(__name__)


class GitHubService:
    """Service for GitHub profile analysis"""
    
    BASE_URL = "https://api.github.com"
    TIMEOUT = 10
    
    @staticmethod
    def extract_username(input_str: str) -> str:
        """Extract GitHub username from URL or username string"""
        input_str = input_str.strip()
        
        # If it's a URL, extract username
        if "github.com/" in input_str:
            parts = input_str.rstrip('/').split('/')
            return parts[-1]
        
        # Otherwise, treat as username
        return input_str
    
    @staticmethod
    def fetch_user_profile(username: str) -> Optional[Dict]:
        """Fetch user profile from GitHub API"""
        try:
            url = f"{GitHubService.BASE_URL}/users/{username}"
            response = requests.get(url, timeout=GitHubService.TIMEOUT)
            
            if response.status_code == 404:
                logger.warning(f"GitHub user not found: {username}")
                return None
            
            if response.status_code == 403:
                logger.error("GitHub API rate limit exceeded")
                return None
            
            response.raise_for_status()
            return response.json()
            
        except requests.RequestException as e:
            logger.error(f"Error fetching GitHub profile: {str(e)}")
            return None
    
    @staticmethod
    def fetch_user_repositories(username: str, max_repos: int = 100) -> List[Dict]:
        """Fetch user repositories"""
        try:
            repos = []
            page = 1
            per_page = 100
            
            while len(repos) < max_repos:
                url = f"{GitHubService.BASE_URL}/users/{username}/repos"
                params = {
                    "per_page": per_page,
                    "page": page,
                    "type": "owner",
                    "sort": "updated"
                }
                
                response = requests.get(url, params=params, timeout=GitHubService.TIMEOUT)
                
                if response.status_code != 200:
                    break
                
                batch = response.json()
                
                if not batch:
                    break
                
                repos.extend(batch)
                page += 1
            
            return repos[:max_repos]
            
        except requests.RequestException as e:
            logger.error(f"Error fetching repositories: {str(e)}")
            return []
    
    @staticmethod
    def fetch_repository_languages(owner: str, repo: str) -> Dict[str, int]:
        """Fetch language breakdown for a specific repository"""
        try:
            url = f"{GitHubService.BASE_URL}/repos/{owner}/{repo}/languages"
            response = requests.get(url, timeout=GitHubService.TIMEOUT)
            
            if response.status_code == 200:
                return response.json()
            
            return {}
            
        except requests.RequestException as e:
            logger.error(f"Error fetching languages for {owner}/{repo}: {str(e)}")
            return {}
    
    @staticmethod
    def analyze_language_distribution(repositories: List[Dict]) -> Tuple[Dict[str, float], str, int]:
        """
        Analyze language distribution across all repositories
        Returns: (distribution_dict, primary_language, total_languages)
        """
        language_bytes = defaultdict(int)
        
        for repo in repositories:
            if repo.get('fork'):
                continue  # Skip forked repos for language analysis
            
            owner = repo['owner']['login']
            repo_name = repo['name']
            
            languages = GitHubService.fetch_repository_languages(owner, repo_name)
            
            for lang, bytes_count in languages.items():
                language_bytes[lang] += bytes_count
        
        # Calculate percentages
        total_bytes = sum(language_bytes.values())
        
        if total_bytes == 0:
            return {}, None, 0
        
        distribution = {
            lang: round((bytes_count / total_bytes) * 100, 2)
            for lang, bytes_count in language_bytes.items()
        }
        
        # Sort by percentage
        sorted_distribution = dict(sorted(distribution.items(), key=lambda x: x[1], reverse=True))
        
        # Primary language
        primary_language = list(sorted_distribution.keys())[0] if sorted_distribution else None
        
        return sorted_distribution, primary_language, len(sorted_distribution)
    
    @staticmethod
    def calculate_documentation_score(repositories: List[Dict]) -> float:
        """Calculate documentation quality score"""
        if not repositories:
            return 0.0
        
        total_repos = len(repositories)
        repos_with_readme = 0
        repos_with_description = 0
        repos_with_topics = 0
        
        for repo in repositories:
            # Check description
            if repo.get('description'):
                repos_with_description += 1
            
            # Check topics
            if repo.get('topics') and len(repo.get('topics', [])) > 0:
                repos_with_topics += 1
            
            # Note: We can't check README without additional API calls
            # We'll estimate based on description + topics
        
        # Score calculation
        description_score = (repos_with_description / total_repos) * 50
        topics_score = (repos_with_topics / total_repos) * 50
        
        return round(description_score + topics_score, 2)
    
    @staticmethod
    def analyze_contribution_patterns(repositories: List[Dict]) -> Dict:
        """Analyze contribution patterns from repository data"""
        if not repositories:
            return {
                "last_commit_date": None,
                "is_active": False,
                "account_age_days": 0
            }
        
        # Find most recent push
        recent_pushes = [
            datetime.strptime(repo['pushed_at'], "%Y-%m-%dT%H:%M:%SZ")
            for repo in repositories
            if repo.get('pushed_at')
        ]
        
        last_commit_date = max(recent_pushes) if recent_pushes else None
        
        # Check if active (committed in last 30 days)
        is_active = False
        if last_commit_date:
            days_since_last_commit = (datetime.utcnow() - last_commit_date).days
            is_active = days_since_last_commit <= 30
        
        # Account age (from first repo creation)
        created_dates = [
            datetime.strptime(repo['created_at'], "%Y-%m-%dT%H:%M:%SZ")
            for repo in repositories
            if repo.get('created_at')
        ]
        
        account_age_days = 0
        if created_dates:
            oldest_date = min(created_dates)
            account_age_days = (datetime.utcnow() - oldest_date).days
        
        return {
            "last_commit_date": last_commit_date,
            "is_active": is_active,
            "account_age_days": account_age_days
        }
    
    @staticmethod
    def get_top_repositories(repositories: List[Dict], limit: int = 5) -> List[Dict]:
        """Get top repositories by stars and activity"""
        # Filter out forks
        original_repos = [r for r in repositories if not r.get('fork', False)]
        
        # Sort by stars, then by recent activity
        sorted_repos = sorted(
            original_repos,
            key=lambda r: (r.get('stargazers_count', 0), r.get('updated_at', '')),
            reverse=True
        )
        
        top_repos = []
        for repo in sorted_repos[:limit]:
            top_repos.append({
                "name": repo['name'],
                "description": repo.get('description', ''),
                "language": repo.get('language', 'Unknown'),
                "stars": repo.get('stargazers_count', 0),
                "forks": repo.get('forks_count', 0),
                "url": repo['html_url'],
                "topics": repo.get('topics', []),
                "updated_at": repo.get('updated_at')
            })
        
        return top_repos
    
    @staticmethod
    def connect_and_analyze(db: Session, user_id: UUID, github_input: str) -> Dict:
        """
        Connect GitHub profile and perform comprehensive analysis
        """
        # Extract username
        username = GitHubService.extract_username(github_input)
        
        # Check if already connected
        existing = db.query(GitHubAnalysis).filter(
            GitHubAnalysis.user_id == user_id
        ).first()
        
        if existing:
            # Update existing
            analysis = existing
            analysis.sync_status = "syncing"
            analysis.github_username = username
        else:
            # Create new
            analysis = GitHubAnalysis(
                user_id=user_id,
                github_username=username,
                sync_status="syncing"
            )
            db.add(analysis)
        
        db.commit()
        
        try:
            # Fetch user profile
            profile = GitHubService.fetch_user_profile(username)
            
            if not profile:
                analysis.sync_status = "failed"
                analysis.sync_error = "GitHub profile not found or API rate limit exceeded"
                db.commit()
                return {
                    "success": False,
                    "error": "GitHub profile not found or API error"
                }
            
            # Fetch repositories
            repositories = GitHubService.fetch_user_repositories(username)
            
            # Analyze language distribution
            lang_dist, primary_lang, total_langs = GitHubService.analyze_language_distribution(repositories)
            
            # Calculate documentation score
            doc_score = GitHubService.calculate_documentation_score(repositories)
            
            # Analyze contribution patterns
            contrib_data = GitHubService.analyze_contribution_patterns(repositories)
            
            # Get top repositories
            top_repos = GitHubService.get_top_repositories(repositories)
            
            # Count repository types
            original_repos = sum(1 for r in repositories if not r.get('fork', False))
            forked_repos = sum(1 for r in repositories if r.get('fork', False))
            
            # Update analysis record
            analysis.github_id = profile.get('id')
            analysis.profile_url = profile.get('html_url')
            analysis.avatar_url = profile.get('avatar_url')
            
            analysis.public_repos = profile.get('public_repos', 0)
            analysis.total_stars = sum(r.get('stargazers_count', 0) for r in repositories)
            analysis.followers = profile.get('followers', 0)
            analysis.following = profile.get('following', 0)
            
            analysis.active_repos = len(repositories)
            analysis.original_repos = original_repos
            analysis.forked_repos = forked_repos
            
            analysis.language_distribution = lang_dist
            analysis.primary_language = primary_lang
            analysis.total_languages = total_langs
            
            analysis.documentation_score = doc_score
            analysis.repos_with_description = sum(1 for r in repositories if r.get('description'))
            analysis.repos_with_topics = sum(1 for r in repositories if r.get('topics'))
            
            analysis.last_commit_date = contrib_data['last_commit_date']
            analysis.is_active = contrib_data['is_active']
            analysis.account_age_days = contrib_data['account_age_days']
            
            analysis.top_repositories = top_repos
            
            analysis.sync_status = "success"
            analysis.sync_error = None
            analysis.last_synced_at = datetime.utcnow()
            
            db.commit()
            db.refresh(analysis)
            
            return {
                "success": True,
                "analysis": analysis
            }
            
        except Exception as e:
            logger.error(f"Error analyzing GitHub profile: {str(e)}")
            analysis.sync_status = "failed"
            analysis.sync_error = str(e)
            db.commit()
            
            return {
                "success": False,
                "error": f"Analysis failed: {str(e)}"
            }
    
    @staticmethod
    def get_analysis(db: Session, user_id: UUID) -> Optional[GitHubAnalysis]:
        """Get GitHub analysis for user"""
        return db.query(GitHubAnalysis).filter(
            GitHubAnalysis.user_id == user_id
        ).order_by(GitHubAnalysis.created_at.desc()).first()
    
    @staticmethod
    def disconnect_profile(db: Session, user_id: UUID) -> bool:
        """Disconnect GitHub profile"""
        analysis = GitHubService.get_analysis(db, user_id)
        
        if analysis:
            db.delete(analysis)
            db.commit()
            return True
        
        return False
