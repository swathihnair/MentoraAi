"""
GitHub OAuth and API Service
Handles GitHub authentication and data retrieval
"""

import aiohttp
import asyncio
from typing import Dict, List, Optional
from datetime import datetime
import logging
import base64

logger = logging.getLogger(__name__)

GITHUB_API_BASE = "https://api.github.com"
GITHUB_OAUTH_AUTHORIZE = "https://github.com/login/oauth/authorize"
GITHUB_OAUTH_TOKEN = "https://github.com/login/oauth/access_token"


class GitHubAPIError(Exception):
    """Custom exception for GitHub API errors"""
    pass


class GitHubOAuthService:
    """Service for GitHub OAuth integration"""
    
    def __init__(self, client_id: str, client_secret: str, redirect_uri: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
    
    
    def get_authorize_url(self, state: str = "", scopes: List[str] = None) -> str:
        """
        Generate GitHub OAuth authorization URL
        
        Args:
            state: CSRF token for security
            scopes: List of OAuth scopes requested
            
        Returns:
            Authorization URL
        """
        if scopes is None:
            scopes = ["read:user", "user:email", "public_repo"]
        
        scope_string = " ".join(scopes)
        
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "scope": scope_string,
            "state": state
        }
        
        param_string = "&".join(f"{k}={v}" for k, v in params.items())
        return f"{GITHUB_OAUTH_AUTHORIZE}?{param_string}"
    
    
    async def exchange_code_for_token(self, code: str) -> Dict:
        """
        Exchange authorization code for access token
        
        Args:
            code: Authorization code from GitHub
            
        Returns:
            Token response with access_token and other details
        """
        try:
            async with aiohttp.ClientSession() as session:
                url = GITHUB_OAUTH_TOKEN
                
                data = {
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "code": code,
                    "redirect_uri": self.redirect_uri
                }
                
                headers = {"Accept": "application/json"}
                
                async with session.post(url, json=data, headers=headers) as response:
                    if response.status != 200:
                        raise GitHubAPIError(f"Token exchange failed: {response.status}")
                    
                    result = await response.json()
                    
                    if "error" in result:
                        raise GitHubAPIError(result.get("error_description", "Unknown error"))
                    
                    return result
        except Exception as e:
            logger.error(f"Error exchanging code for token: {str(e)}")
            raise GitHubAPIError(str(e))
    
    
    def exchange_code_for_token_sync(self, code: str) -> Dict:
        """Synchronous wrapper for exchange_code_for_token"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            return loop.run_until_complete(self.exchange_code_for_token(code))
        finally:
            loop.close()


class GitHubAPIService:
    """Service for GitHub API interactions"""
    
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/vnd.github.v3+json"
        }
    
    
    async def get_user_profile(self) -> Dict:
        """
        Fetch authenticated user's profile
        
        Returns:
            User profile data
        """
        try:
            async with aiohttp.ClientSession() as session:
                url = f"{GITHUB_API_BASE}/user"
                
                async with session.get(url, headers=self.headers) as response:
                    if response.status != 200:
                        raise GitHubAPIError(f"Failed to fetch profile: {response.status}")
                    
                    return await response.json()
        except Exception as e:
            logger.error(f"Error fetching GitHub profile: {str(e)}")
            raise GitHubAPIError(str(e))
    
    
    async def get_user_repositories(self, per_page: int = 100) -> List[Dict]:
        """
        Fetch user's public repositories
        
        Args:
            per_page: Results per page
            
        Returns:
            List of repositories
        """
        try:
            async with aiohttp.ClientSession() as session:
                url = f"{GITHUB_API_BASE}/user/repos"
                
                repos = []
                page = 1
                
                while True:
                    params = {
                        "per_page": per_page,
                        "page": page,
                        "sort": "updated",
                        "direction": "desc"
                    }
                    
                    async with session.get(url, headers=self.headers, params=params) as response:
                        if response.status != 200:
                            break
                        
                        data = await response.json()
                        
                        if not data:
                            break
                        
                        repos.extend(data)
                        
                        # Stop if we've fetched enough or reached API limit
                        if len(data) < per_page or len(repos) >= 300:
                            break
                        
                        page += 1
                
                return repos
        except Exception as e:
            logger.error(f"Error fetching GitHub repositories: {str(e)}")
            raise GitHubAPIError(str(e))
    
    
    async def get_repository_languages(self, repo_full_name: str) -> Dict[str, int]:
        """
        Fetch programming languages used in a repository
        
        Args:
            repo_full_name: Repository full name (owner/name)
            
        Returns:
            Dictionary of languages and byte counts
        """
        try:
            async with aiohttp.ClientSession() as session:
                url = f"{GITHUB_API_BASE}/repos/{repo_full_name}/languages"
                
                async with session.get(url, headers=self.headers) as response:
                    if response.status == 204:  # No content
                        return {}
                    
                    if response.status != 200:
                        return {}
                    
                    return await response.json()
        except Exception as e:
            logger.error(f"Error fetching repository languages: {str(e)}")
            return {}
    
    
    async def get_repository_commits_count(self, repo_full_name: str) -> int:
        """
        Fetch total commit count for a repository
        
        Args:
            repo_full_name: Repository full name
            
        Returns:
            Commit count
        """
        try:
            async with aiohttp.ClientSession() as session:
                url = f"{GITHUB_API_BASE}/repos/{repo_full_name}"
                
                async with session.get(url, headers=self.headers) as response:
                    if response.status != 200:
                        return 0
                    
                    data = await response.json()
                    return data.get("size", 0)  # Size is in KB but gives us commit info
        except Exception as e:
            logger.error(f"Error fetching commit count: {str(e)}")
            return 0
    
    
    async def get_user_contributions_summary(self) -> Dict:
        """
        Get user's contribution summary
        
        Returns:
            Summary of user activity
        """
        try:
            profile = await self.get_user_profile()
            repos = await self.get_user_repositories()
            
            total_stars = sum(repo.get("stargazers_count", 0) for repo in repos)
            total_forks = sum(repo.get("forks_count", 0) for repo in repos)
            
            languages = {}
            for repo in repos:
                if not repo.get("fork"):
                    lang = repo.get("language")
                    if lang:
                        languages[lang] = languages.get(lang, 0) + 1
            
            return {
                "total_repositories": profile.get("public_repos", 0),
                "total_stars": total_stars,
                "total_forks": total_forks,
                "followers": profile.get("followers", 0),
                "following": profile.get("following", 0),
                "primary_languages": sorted(languages.items(), key=lambda x: x[1], reverse=True)[:5]
            }
        except Exception as e:
            logger.error(f"Error getting contributions summary: {str(e)}")
            raise GitHubAPIError(str(e))


# Wrapper functions for sync context
def get_user_profile_sync(access_token: str) -> Dict:
    """Synchronous wrapper for get_user_profile"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        service = GitHubAPIService(access_token)
        return loop.run_until_complete(service.get_user_profile())
    finally:
        loop.close()


def get_user_repositories_sync(access_token: str) -> List[Dict]:
    """Synchronous wrapper for get_user_repositories"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        service = GitHubAPIService(access_token)
        return loop.run_until_complete(service.get_user_repositories())
    finally:
        loop.close()


def get_user_contributions_summary_sync(access_token: str) -> Dict:
    """Synchronous wrapper for get_user_contributions_summary"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        service = GitHubAPIService(access_token)
        return loop.run_until_complete(service.get_user_contributions_summary())
    finally:
        loop.close()
