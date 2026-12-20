"""
Enhanced ATS Resume Analysis Service
Provides accurate text extraction, keyword matching, and scoring
"""

import json
import logging
import re
from typing import Dict, List, Optional, Set, Tuple
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime

from app.models.ats_analysis import ATSAnalysis, ATSSuggestion, CorrectedResume
from app.models.user import User

logger = logging.getLogger(__name__)


class ATSServiceV2:
    """Enhanced ATS analysis service with accurate matching and scoring"""
    
    # Keyword variants and synonyms
    KEYWORD_VARIANTS = {
        'javascript': ['js', 'javascript', 'jsx', 'ts', 'typescript'],
        'python': ['py', 'python', 'python3'],
        'react': ['reactjs', 'react.js', 'react'],
        'kubernetes': ['k8s', 'kubernetes'],
        'machine learning': ['ml', 'machine learning', 'deep learning'],
        'artificial intelligence': ['ai', 'artificial intelligence', 'genai'],
        'aws': ['amazon web services', 'aws', 'amazon'],
        'c++': ['cpp', 'c++'],
        'c#': ['csharp', 'c#', 'dotnet'],
        'node.js': ['nodejs', 'node.js', 'node'],
        'sql': ['sql', 'database', 'mysql', 'postgresql', 'sqlite'],
        'git': ['git', 'github', 'gitlab', 'version control'],
        'rest api': ['rest', 'rest api', 'restful', 'api'],
        'docker': ['docker', 'containerization', 'container'],
        'html': ['html', 'html5', 'markup'],
        'css': ['css', 'css3', 'styling'],
        'fastapi': ['fastapi', 'fast api'],
        'django': ['django', 'django framework'],
        'flask': ['flask', 'flask framework'],
    }
    
    # Action verbs indicating experience
    ACTION_VERBS = [
        "developed", "implemented", "designed", "led", "managed",
        "architected", "optimized", "improved", "automated",
        "deployed", "maintained", "analyzed", "created", "built",
        "engineered", "directed", "supervised", "coordinated",
        "facilitated", "executed", "resolved", "enhanced", "scaled",
        "refactored", "integrated", "troubleshot", "debugged",
        "architected", "mentored", "trained", "conducted"
    ]
    
    # Education keywords
    EDUCATION_KEYWORDS = [
        "bachelor", "master", "phd", "degree", "diploma",
        "certification", "certified", "bootcamp", "training",
        "aws certified", "certified", "computer science",
        "engineering", "information technology"
    ]
    
    @staticmethod
    def keyword_exists_in_text(keyword: str, text: str) -> bool:
        """
        Check if keyword exists in text with word boundary matching
        
        Args:
            keyword: Keyword to search for
            text: Text to search in
            
        Returns:
            True if keyword found with proper boundaries
        """
        try:
            # Escape special regex characters
            escaped_keyword = re.escape(keyword.strip())
            
            # Create pattern with word boundaries
            # \b doesn't work with special chars, so we use word-like patterns
            pattern = r'(?:^|\W)' + escaped_keyword + r'(?:\W|$)'
            
            # Search case-insensitive
            return bool(re.search(pattern, text, re.IGNORECASE))
        except:
            return False
    
    @staticmethod
    def find_matching_keywords(text: str, keywords: List[str]) -> Tuple[List[str], Dict]:
        """
        Find keywords in text with intelligent matching
        
        Strategies:
        1. Word boundary matching (exact words)
        2. Variant and abbreviation matching
        3. Partial matches for compound keywords
        
        Args:
            text: Text to search in
            keywords: List of keywords to find
            
        Returns:
            Tuple of (found_keywords, evidence_dict)
        """
        found = []
        evidence = {}
        text_lower = text.lower()
        
        for keyword in keywords:
            keyword_lower = keyword.lower()
            
            # Strategy 1: Word boundary match
            if ATSServiceV2.keyword_exists_in_text(keyword, text):
                found.append(keyword)
                # Find where it appears
                pattern = r'(?:^|\W)' + re.escape(keyword.strip()) + r'(?:\W|$)'
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    start = max(0, match.start() - 50)
                    end = min(len(text), match.end() + 50)
                    evidence[keyword] = text[start:end].strip()
                continue
            
            # Strategy 2: Check common variants
            variants = ATSServiceV2.KEYWORD_VARIANTS.get(keyword_lower, [keyword_lower])
            variant_found = None
            for variant in variants:
                if ATSServiceV2.keyword_exists_in_text(variant, text):
                    variant_found = variant
                    break
            
            if variant_found:
                found.append(keyword)
                pattern = r'(?:^|\W)' + re.escape(variant_found.strip()) + r'(?:\W|$)'
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    start = max(0, match.start() - 50)
                    end = min(len(text), match.end() + 50)
                    evidence[keyword] = f"{text[start:end].strip()} [Found as: {variant_found}]"
                continue
            
            # Strategy 3: Check for parts of compound keywords
            # E.g., "Machine Learning" if both "Machine" and "Learning" found
            parts = keyword.split()
            if len(parts) > 1 and all(
                ATSServiceV2.keyword_exists_in_text(part, text) for part in parts
            ):
                found.append(keyword)
                evidence[keyword] = f"Found as separate terms: {', '.join(parts)}"
                continue
        
        return found, evidence
    
    @staticmethod
    def extract_job_description_data(job_description: str) -> Dict:
        """
        Extract structured data from job description dynamically
        
        Args:
            job_description: Raw job description text
            
        Returns:
            Dictionary with extracted data
        """
        try:
            jd_lower = job_description.lower()
            
            # 1. Extract skills using keyword matching against common tech keywords
            # This is better than hardcoded lists
            tech_keywords = [
                "python", "java", "javascript", "c++", "c#", "ruby", "php", "go",
                "rust", "kotlin", "swift", "scala", "r", "matlab", "sql",
                "react", "angular", "vue", "svelte", "nextjs", "gatsby",
                "node", "express", "django", "flask", "fastapi", "spring",
                "aws", "azure", "gcp", "docker", "kubernetes", "terraform",
                "git", "github", "gitlab", "bitbucket", "rest api", "graphql",
                "mongodb", "postgresql", "mysql", "redis", "elasticsearch",
                "machine learning", "deep learning", "nlp", "computer vision",
                "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy"
            ]
            
            required_skills = []
            for skill in tech_keywords:
                # Check for the skill in the description
                if re.search(r'\b' + re.escape(skill) + r'\b', jd_lower):
                    required_skills.append(skill.title())
            
            # 2. Look for experience requirement
            years_match = re.search(r'(\d+)\+?\s+years?(?:\s+of)?(?:\s+experience)?', jd_lower)
            if years_match:
                years_required = f"{years_match.group(1)}+ years"
            else:
                years_required = "Not specified"
            
            # 3. Look for education requirements
            education_found = []
            for edu in ATSServiceV2.EDUCATION_KEYWORDS:
                if re.search(r'\b' + re.escape(edu) + r'\b', jd_lower):
                    education_found.append(edu.title())
            
            # 4. Extract key responsibilities (look for bullet points)
            responsibilities = []
            # Split by common bullet patterns
            items = re.split(r'[•\-\*]\s+|\n\s*\d+\.\s+', job_description)
            for item in items:
                item = item.strip()
                # Keep items that look like responsibilities (20-150 chars)
                if 20 < len(item) < 150 and not any(x in item.lower() for x in ['email', 'apply', 'submit']):
                    responsibilities.append(item)
            
            # 5. Extract all technical keywords for comprehensive matching
            keywords = list(set(required_skills))  # Unique skills
            
            return {
                "required_skills": required_skills,
                "years_required": years_required,
                "education_level": education_found if education_found else ["Not specified"],
                "key_responsibilities": responsibilities[:5],  # Top 5
                "keywords": keywords[:20]  # Top 20
            }
        except Exception as e:
            logger.error(f"Error extracting JD data: {str(e)}")
            return {
                "required_skills": [],
                "years_required": "Not specified",
                "education_level": ["Not specified"],
                "key_responsibilities": [],
                "keywords": []
            }
    
    @staticmethod
    def calculate_ats_scores(
        resume_text: str,
        job_description: str,
        jd_data: Dict
    ) -> Dict[str, float]:
        """
        Calculate accurate ATS scores based on actual resume content
        
        Args:
            resume_text: Extracted resume text (NOT filename)
            job_description: Job description text
            jd_data: Extracted JD data
            
        Returns:
            Dictionary with scores (0-100 range)
        """
        try:
            resume_lower = resume_text.lower()
            
            # 1. TECHNICAL SKILLS MATCH
            required_skills = jd_data.get("required_skills", [])
            if not required_skills:
                technical_skills_match = 50.0  # Default if no skills extracted
            else:
                found_skills, _ = ATSServiceV2.find_matching_keywords(resume_text, required_skills)
                skill_match_ratio = len(found_skills) / len(required_skills)
                # Score: 0% found = 0, 100% found = 100
                technical_skills_match = skill_match_ratio * 100
            
            # 2. EXPERIENCE RELEVANCE
            # Look for action verbs indicating work experience
            exp_found = 0
            for verb in ATSServiceV2.ACTION_VERBS:
                if re.search(r'\b' + re.escape(verb) + r'\b', resume_lower):
                    exp_found += 1
            
            # Normalize: 0 verbs = 0%, 10+ verbs = 100%
            experience_relevance = min((exp_found / 10 * 100), 100)
            
            # 3. EDUCATION RELEVANCE
            education_found = sum(
                1 for edu in ATSServiceV2.EDUCATION_KEYWORDS
                if re.search(r'\b' + re.escape(edu) + r'\b', resume_lower)
            )
            # 0 items = 0%, 3+ items = 100%
            education_relevance = min((education_found / 3 * 100), 100)
            
            # 4. JOB MATCH SCORE
            # Compare keywords in resume vs job description
            jd_keywords = jd_data.get("keywords", [])
            if jd_keywords:
                matched_keywords, _ = ATSServiceV2.find_matching_keywords(resume_text, jd_keywords)
                keyword_match_ratio = len(matched_keywords) / len(jd_keywords)
            else:
                keyword_match_ratio = 0.5
            
            # Job match combines: keyword matching (60%), skills (30%), experience (10%)
            job_match_score = (
                keyword_match_ratio * 60 +
                (technical_skills_match / 100) * 30 +
                (experience_relevance / 100) * 10
            )
            job_match_score = min(job_match_score, 100)
            
            # 5. ATS COMPATIBILITY SCORE
            # Based on format and keyword density
            ats_format_score = ATSServiceV2._calculate_ats_format_score(resume_text)
            ats_compatibility_score = (keyword_match_ratio * 60) + (ats_format_score * 40)
            ats_compatibility_score = min(ats_compatibility_score, 100)
            
            return {
                "ats_compatibility_score": round(ats_compatibility_score, 2),
                "job_match_score": round(job_match_score, 2),
                "technical_skills_match": round(technical_skills_match, 2),
                "experience_relevance": round(experience_relevance, 2),
                "education_relevance": round(education_relevance, 2)
            }
            
        except Exception as e:
            logger.error(f"Error calculating scores: {str(e)}")
            # Return neutral scores if calculation fails
            return {
                "ats_compatibility_score": 50.0,
                "job_match_score": 50.0,
                "technical_skills_match": 50.0,
                "experience_relevance": 50.0,
                "education_relevance": 50.0
            }
    
    @staticmethod
    def _calculate_ats_format_score(resume_text: str) -> float:
        """
        Calculate ATS format compatibility score
        
        Checks for ATS-friendly formatting
        """
        score = 100.0
        
        # Deductions for problematic patterns
        
        # Check for content volume
        word_count = len(resume_text.split())
        if word_count < 100:
            score -= 20  # Too short
        elif word_count > 2000:
            score -= 10  # Too long
        
        # Check for structure
        lines = resume_text.split('\n')
        non_empty_lines = [l for l in lines if l.strip()]
        if len(non_empty_lines) < 10:
            score -= 15  # Insufficient structure
        
        # Check for special characters (might indicate formatting issues)
        special_char_ratio = sum(1 for c in resume_text if c in '█▓▒░✓★☆♦♣♠') / len(resume_text)
        if special_char_ratio > 0.01:
            score -= 10  # Too many special characters
        
        return max(score, 20.0)  # Minimum 20% if everything is bad
    
    @staticmethod
    def find_formatting_issues(resume_text: str) -> List[Dict]:
        """
        Find formatting issues that might affect ATS parsing
        
        Args:
            resume_text: Resume text
            
        Returns:
            List of formatting issues
        """
        issues = []
        
        # Check for bullet points
        if '•' not in resume_text and '-' not in resume_text:
            issues.append({
                "issue": "No bullet points detected",
                "severity": "low",
                "recommendation": "Consider adding bullet points for better structure"
            })
        
        # Check for consistent formatting
        lines = resume_text.split('\n')
        non_empty = [l for l in lines if l.strip()]
        
        if len(non_empty) < 10:
            issues.append({
                "issue": "Resume appears very short",
                "severity": "high",
                "recommendation": "Add more details about your experience and skills"
            })
        
        # Check for dates
        if not re.search(r'\d{4}', resume_text):
            issues.append({
                "issue": "No dates found (years)",
                "severity": "medium",
                "recommendation": "Include dates for employment and education"
            })
        
        return issues
    
    @staticmethod
    def extract_text_from_file(file_path: str) -> str:
        """Extract text from resume file"""
        from app.services.text_extraction_service import TextExtractionService
        return TextExtractionService.extract_text(file_path)
