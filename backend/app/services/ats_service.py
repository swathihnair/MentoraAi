"""ATS Resume Analysis Service"""

import json
import logging
import re
from typing import Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime

from app.models.ats_analysis import ATSAnalysis, ATSSuggestion, CorrectedResume
from app.models.user import User

logger = logging.getLogger(__name__)


class ATSService:
    """Service for ATS resume analysis and improvement"""
    
    # Common ATS-friendly keywords by category
    ATS_KEYWORDS = {
        "technical_skills": [
            "Python", "Java", "JavaScript", "C++", "C#", "SQL", "React", "Angular",
            "Node.js", "Django", "Flask", "Spring", "AWS", "Azure", "GCP", "Docker",
            "Kubernetes", "Git", "Linux", "Windows", "REST API", "GraphQL", "MongoDB",
            "PostgreSQL", "MySQL", "Redis", "Machine Learning", "TensorFlow", "PyTorch",
            "Data Science", "Tableau", "Power BI", "Excel", "MATLAB", "R", "Scala",
            "Go", "Rust", "PHP", "Ruby", "Swift", "Kotlin"
        ],
        "soft_skills": [
            "Leadership", "Communication", "Team Collaboration", "Problem Solving",
            "Critical Thinking", "Project Management", "Agile", "Scrum", "Kanban",
            "Time Management", "Adaptability", "Creativity", "Analysis", "Research"
        ],
        "experience_keywords": [
            "Developed", "Implemented", "Designed", "Led", "Managed", "Collaborated",
            "Architected", "Optimized", "Improved", "Automated", "Deployed", "Maintained",
            "Analyzed", "Created", "Built", "Engineered", "Directed", "Supervised",
            "Coordinated", "Facilitated", "Executed", "Resolved", "Enhanced", "Scaled"
        ],
        "achievements": [
            "Increased", "Reduced", "Improved", "Achieved", "Exceeded", "Successfully",
            "Efficiency", "Performance", "Quality", "Reliability", "Scalability",
            "Security", "Availability", "Cost Savings", "Revenue", "Growth"
        ]
    }
    
    @staticmethod
    def extract_text_from_resume(resume_text: str) -> str:
        """
        Clean and extract text from resume
        
        Args:
            resume_text: Raw resume text from PDF/DOCX
            
        Returns:
            Cleaned resume text
        """
        try:
            # Remove extra whitespace
            text = " ".join(resume_text.split())
            # Remove special characters but keep structure
            text = re.sub(r'[^\w\s\-.,()@:#]', '', text)
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting resume text: {str(e)}")
            return resume_text
    
    @staticmethod
    def extract_job_description_data(job_description: str) -> Dict:
        """
        Extract structured data from job description
        
        Args:
            job_description: Raw job description text
            
        Returns:
            Dictionary with extracted data
        """
        try:
            jd_lower = job_description.lower()
            
            # Extract skills and keywords
            required_skills = []
            for skill_list in ATSService.ATS_KEYWORDS.values():
                for skill in skill_list:
                    if skill.lower() in jd_lower:
                        required_skills.append(skill)
            
            # Look for experience requirement
            years_match = re.search(r'(\d+)\+?\s+years?', jd_lower)
            years_required = f"{years_match.group(1)}+ years" if years_match else "Not specified"
            
            # Look for education requirements
            education_keywords = ["bachelor", "master", "phd", "degree", "diploma", "certification"]
            education_found = []
            for edu in education_keywords:
                if edu in jd_lower:
                    education_found.append(edu.title())
            
            # Extract key responsibilities
            responsibilities = []
            resp_patterns = [
                r'responsibilities?.*?(?:qualifications|requirements|$)',
                r'you will.*?(?:qualifications|requirements|$)',
                r'your role.*?(?:qualifications|requirements|$)'
            ]
            for pattern in resp_patterns:
                resp_text = re.search(pattern, jd_lower, re.DOTALL)
                if resp_text:
                    # Split by bullet points or numbers
                    items = re.split(r'[•\-\*\n]+', resp_text.group(0))
                    for item in items[:5]:  # First 5 items
                        item = item.strip()
                        if len(item) > 20:
                            responsibilities.append(item[:100])
                    break
            
            # Extract keywords (high-value words)
            keywords = required_skills.copy()
            keyword_patterns = [
                r'[Rr]equire[ds]?.*?(?:\.|,)',
                r'[Ee]xperience\s+with.*?(?:\.|,)'
            ]
            
            return {
                "required_skills": list(set(required_skills)),
                "years_required": years_required,
                "education_level": education_found if education_found else ["Not specified"],
                "key_responsibilities": responsibilities,
                "keywords": list(set(keywords))[:20]  # Top 20 unique keywords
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
        Calculate ATS compatibility scores
        
        Args:
            resume_text: Cleaned resume text
            job_description: Job description text
            jd_data: Extracted JD data
            
        Returns:
            Dictionary with all scores
        """
        try:
            resume_lower = resume_text.lower()
            jd_lower = job_description.lower()
            
            # 1. ATS Compatibility Score (keyword matching, formatting)
            keyword_matches = 0
            total_keywords = len(jd_data.get("keywords", []))
            
            for keyword in jd_data.get("keywords", []):
                if keyword.lower() in resume_lower:
                    keyword_matches += 1
            
            keyword_match_ratio = (keyword_matches / total_keywords * 100) if total_keywords > 0 else 0
            
            # Check for ATS-unfriendly formatting (rough heuristic)
            ats_format_score = 100
            if resume_text.count('\t') > 5:
                ats_format_score -= 10  # Too many tabs
            if resume_text.count('\n') < 5:
                ats_format_score -= 10  # Too compact
            if any(char in resume_text for char in ['©', '®', '™']):
                ats_format_score -= 5  # Special symbols
            
            ats_compatibility_score = (keyword_match_ratio + ats_format_score) / 2
            
            # 2. Job Match Score (how well does resume match JD)
            skills_found = 0
            total_skills = len(jd_data.get("required_skills", []))
            
            for skill in jd_data.get("required_skills", []):
                if skill.lower() in resume_lower:
                    skills_found += 1
            
            job_match_score = (skills_found / total_skills * 100) if total_skills > 0 else 0
            
            # 3. Technical Skills Match
            technical_keywords = ATSService.ATS_KEYWORDS.get("technical_skills", [])
            tech_matches = sum(1 for tech in technical_keywords if tech.lower() in resume_lower)
            tech_in_jd = sum(1 for tech in technical_keywords if tech.lower() in jd_lower)
            
            technical_skills_match = (tech_matches / max(tech_in_jd, 1) * 100) if tech_in_jd > 0 else 0
            technical_skills_match = min(technical_skills_match, 100)
            
            # 4. Experience Relevance (look for experience keywords and timeframes)
            exp_keywords = ATSService.ATS_KEYWORDS.get("experience_keywords", [])
            exp_matches = sum(1 for exp in exp_keywords if exp.lower() in resume_lower)
            exp_weight = min(exp_matches, 20)  # Cap at 20 matches
            
            experience_relevance = (exp_weight / 20 * 100)
            
            # 5. Education Relevance
            education_relevance = 70  # Default
            education_level = jd_data.get("education_level", ["Not specified"])[0].lower()
            
            if "master" in education_level and "master" in resume_lower:
                education_relevance = 100
            elif "bachelor" in education_level and ("bachelor" in resume_lower or "degree" in resume_lower):
                education_relevance = 90
            elif "phd" in education_level and "phd" in resume_lower:
                education_relevance = 100
            elif "diploma" in education_level and "diploma" in resume_lower:
                education_relevance = 80
            else:
                education_relevance = 50  # No match
            
            return {
                "ats_compatibility_score": min(ats_compatibility_score, 100),
                "job_match_score": min(job_match_score, 100),
                "technical_skills_match": technical_skills_match,
                "experience_relevance": experience_relevance,
                "education_relevance": education_relevance
            }
        except Exception as e:
            logger.error(f"Error calculating scores: {str(e)}")
            return {
                "ats_compatibility_score": 50,
                "job_match_score": 50,
                "technical_skills_match": 50,
                "experience_relevance": 50,
                "education_relevance": 50
            }
    
    @staticmethod
    def find_formatting_issues(resume_text: str) -> List[Dict]:
        """
        Identify formatting and readability issues
        
        Args:
            resume_text: Resume text
            
        Returns:
            List of formatting issues
        """
        issues = []
        
        # Check line length
        lines = resume_text.split('\n')
        long_lines = sum(1 for line in lines if len(line) > 100)
        if long_lines / len(lines) > 0.3:
            issues.append({
                "issue": "Long lines detected",
                "severity": "medium",
                "recommendation": "Keep lines under 100 characters for better readability"
            })
        
        # Check paragraph length
        paragraphs = resume_text.split('\n\n')
        long_paragraphs = sum(1 for p in paragraphs if len(p.split()) > 100)
        if long_paragraphs > 0:
            issues.append({
                "issue": "Long paragraphs",
                "severity": "medium",
                "recommendation": "Break long paragraphs into bullet points"
            })
        
        # Check for bullet points
        bullet_count = resume_text.count('•') + resume_text.count('-') + resume_text.count('*')
        if bullet_count < 5:
            issues.append({
                "issue": "Insufficient use of bullet points",
                "severity": "high",
                "recommendation": "Use bullet points for better readability and ATS parsing"
            })
        
        # Check for consistent formatting
        if resume_text.count('\t') > 0:
            issues.append({
                "issue": "Tabs detected",
                "severity": "high",
                "recommendation": "Use spaces instead of tabs for ATS compatibility"
            })
        
        # Check for metrics/numbers (achievements)
        metric_pattern = r'\d+%|\$\d+[KM]?|\d+x'
        metrics = re.findall(metric_pattern, resume_text)
        if len(metrics) < 3:
            issues.append({
                "issue": "Few quantifiable achievements",
                "severity": "medium",
                "recommendation": "Add metrics to your achievements (percentages, dollar amounts, multipliers)"
            })
        
        return issues
    
    @staticmethod
    async def generate_improvement_suggestions(
        resume_text: str,
        job_description: str,
        missing_keywords: List[str],
        missing_skills: List[str]
    ) -> List[Dict]:
        """
        Generate AI-powered improvement suggestions using Groq
        
        Args:
            resume_text: Original resume
            job_description: Target job description
            missing_keywords: Keywords not in resume
            missing_skills: Skills not in resume
            
        Returns:
            List of suggestions
        """
        try:
            # Import here to avoid module-level httpx import issues
            from app.services.groq_analysis_service import GroqAnalysisService
            
            # Prepare prompt for Groq
            prompt = f"""You are an expert resume coach and ATS specialist. 
            
Based on this resume and job description, generate specific, actionable improvement suggestions.

RESUME:
{resume_text[:2000]}

JOB DESCRIPTION:
{job_description[:2000]}

MISSING SKILLS: {', '.join(missing_skills[:10])}
MISSING KEYWORDS: {', '.join(missing_keywords[:10])}

For each of these categories, provide ONE specific suggestion (original text and improved version):
1. Professional Summary - make it targeted to the job
2. Technical Skills - integrate missing skills naturally
3. Experience - highlight relevant experience from resume using job keywords
4. Achievements - reframe achievements to match job requirements
5. Keywords - add missing keywords naturally throughout

IMPORTANT CONSTRAINTS:
- NEVER invent skills, jobs, or experience not in the original resume
- ONLY add keywords and reframe existing content
- Keep suggestions truthful and grounded in original resume
- Make suggestions specific and actionable

Provide response as JSON with this structure:
{{
  "suggestions": [
    {{
      "section": "professional_summary",
      "original": "...",
      "suggested": "...",
      "reasoning": "..."
    }}
  ]
}}

Respond ONLY with valid JSON."""
            
            response = await GroqAnalysisService._call_groq_api(prompt)
            suggestions_data = json.loads(response)
            
            suggestions = []
            for sugg in suggestions_data.get("suggestions", []):
                suggestions.append({
                    "section": sugg.get("section"),
                    "original_text": sugg.get("original"),
                    "suggested_text": sugg.get("suggested"),
                    "reasoning": sugg.get("reasoning"),
                    "priority": "high" if sugg.get("section") in ["professional_summary", "technical_skills"] else "medium"
                })
            
            return suggestions
        
        except Exception as e:
            logger.error(f"Error generating suggestions with Groq: {str(e)}")
            # Return fallback suggestions
            return ATSService._fallback_suggestions(missing_keywords, missing_skills)
    
    @staticmethod
    def _fallback_suggestions(missing_keywords: List[str], missing_skills: List[str]) -> List[Dict]:
        """Generate fallback suggestions when Groq is unavailable"""
        suggestions = []
        
        if missing_skills:
            suggestions.append({
                "section": "technical_skills",
                "original_text": "Review your technical skills section",
                "suggested_text": f"Add: {', '.join(missing_skills[:3])} based on job requirements",
                "reasoning": "These technical skills are explicitly mentioned in the job description",
                "priority": "high"
            })
        
        if missing_keywords:
            suggestions.append({
                "section": "keywords",
                "original_text": "Add relevant keywords throughout your resume",
                "suggested_text": f"Integrate: {', '.join(missing_keywords[:5])}",
                "reasoning": "These keywords appear frequently in the job description and should be incorporated naturally",
                "priority": "high"
            })
        
        return suggestions
    
    @staticmethod
    def save_analysis(
        db: Session,
        user_id: UUID,
        resume_path: str,
        job_description: str,
        target_role: Optional[str],
        scores: Dict,
        keyword_match: Dict,
        formatting_issues: List[Dict],
        analysis_data: Dict
    ) -> ATSAnalysis:
        """Save analysis to database"""
        try:
            analysis = ATSAnalysis(
                user_id=user_id,
                original_resume_path=resume_path,
                job_description=job_description,
                target_role=target_role,
                ats_compatibility_score=scores.get("ats_compatibility_score"),
                job_match_score=scores.get("job_match_score"),
                technical_skills_match=scores.get("technical_skills_match"),
                experience_relevance=scores.get("experience_relevance"),
                education_relevance=scores.get("education_relevance"),
                missing_keywords=keyword_match.get("missing_keywords", []),
                found_keywords=keyword_match.get("found_keywords", []),
                missing_skills=keyword_match.get("missing_skills", []),
                found_skills=keyword_match.get("found_skills", []),
                formatting_issues=formatting_issues,
                analysis_data=analysis_data
            )
            db.add(analysis)
            db.commit()
            db.refresh(analysis)
            return analysis
        except Exception as e:
            logger.error(f"Error saving analysis: {str(e)}")
            db.rollback()
            raise
    
    @staticmethod
    def save_suggestions(
        db: Session,
        analysis_id: UUID,
        suggestions: List[Dict]
    ) -> List[ATSSuggestion]:
        """Save suggestions to database"""
        try:
            saved_suggestions = []
            for sugg in suggestions:
                db_sugg = ATSSuggestion(
                    analysis_id=analysis_id,
                    section=sugg.get("section"),
                    original_text=sugg.get("original_text"),
                    suggested_text=sugg.get("suggested_text"),
                    reasoning=sugg.get("reasoning"),
                    priority=sugg.get("priority", "medium"),
                    is_accepted=False
                )
                db.add(db_sugg)
                saved_suggestions.append(db_sugg)
            
            db.commit()
            return saved_suggestions
        except Exception as e:
            logger.error(f"Error saving suggestions: {str(e)}")
            db.rollback()
            raise
    
    @staticmethod
    def get_analysis_history(db: Session, user_id: UUID) -> List[ATSAnalysis]:
        """Get user's previous analyses"""
        try:
            analyses = db.query(ATSAnalysis)\
                .filter(ATSAnalysis.user_id == user_id)\
                .order_by(ATSAnalysis.created_at.desc())\
                .limit(20)\
                .all()
            return analyses
        except Exception as e:
            logger.error(f"Error fetching analysis history: {str(e)}")
            return []
    
    @staticmethod
    def get_suggestions(db: Session, analysis_id: UUID) -> List[ATSSuggestion]:
        """Get suggestions for an analysis"""
        try:
            suggestions = db.query(ATSSuggestion)\
                .filter(ATSSuggestion.analysis_id == analysis_id)\
                .all()
            return suggestions
        except Exception as e:
            logger.error(f"Error fetching suggestions: {str(e)}")
            return []
    
    @staticmethod
    def update_suggestion_acceptance(db: Session, suggestion_id: UUID, is_accepted: bool) -> ATSSuggestion:
        """Update whether a suggestion was accepted"""
        try:
            suggestion = db.query(ATSSuggestion).filter(ATSSuggestion.id == suggestion_id).first()
            if suggestion:
                suggestion.is_accepted = is_accepted
                db.commit()
                db.refresh(suggestion)
            return suggestion
        except Exception as e:
            logger.error(f"Error updating suggestion: {str(e)}")
            db.rollback()
            raise
