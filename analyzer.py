import io
import re
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

TECH_SKILLS = [
    "python", "java", "c++", "javascript", "typescript", "html", "css", "react",
    "node.js", "express", "fastapi", "flask", "django", "spring boot", "jdbc",
    "rest api", "graphql", "sql", "mysql", "postgresql", "sqlite", "mongodb",
    "pandas", "numpy", "scikit-learn", "machine learning", "data analysis",
    "data visualization", "statistics", "power bi", "tableau", "excel",
    "git", "github", "docker", "aws", "linux", "oop", "dsa",
    "dbms", "computer networks", "unit testing", "pytest", "ci/cd", "problem solving"
]

SYNONYMS = {
    "js": {"javascript"},
    "ml": {"machine learning"},
    "rest apis": {"rest api"},
    "restful": {"rest api"},
    "restful web services": {"rest api"},
    "data structures": {"dsa"},
    "object-oriented programming": {"oop"},
}


def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    return "\n".join(page.extract_text() or "" for page in reader.pages).strip()


def extract_skills(text: str) -> set:
    clean_text = text.lower()
    found = set()
    for skill in TECH_SKILLS:
        if re.search(r"(?<!\w)" + re.escape(skill) + r"(?!\w)", clean_text):
            found.add(skill)
    for term, mapped in SYNONYMS.items():
        if re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", clean_text):
            found.update(mapped)
    return found


def calculate_ats_score(resume_text: str, jd_text: str, role: str = "") -> dict:
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(jd_text)

    matched = sorted(resume_skills & jd_skills)
    missing = sorted(jd_skills - resume_skills)

    skill_score = (len(matched) / len(jd_skills) * 100) if jd_skills else 50.0

    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0] * 100

    # Weighted formula: 70% required skill match + 30% overall keyword context similarity
    final_score = round((0.7 * skill_score) + (0.3 * similarity), 1)

    if final_score >= 75:
        verdict = "Strong Match"
    elif final_score >= 50:
        verdict = "Moderate Match"
    else:
        verdict = "Needs Improvement"

    # Explainability & actionable recommendations
    explanation = (
        f"Calculated as 70% Skill Match ({round(skill_score, 1)}%: {len(matched)}/{len(jd_skills)} required skills found) "
        f"+ 30% TF-IDF Context Similarity ({round(similarity, 1)}%)."
    )
    if missing:
        recommendation = f"Add projects, coursework, or bullet points demonstrating: {', '.join(missing)}."
    else:
        recommendation = "All target skills are present! Mirror exact action verbs from the JD to boost text similarity."

    return {
        "ats_score": final_score,
        "verdict": verdict,
        "skill_match_pct": round(skill_score, 1),
        "text_similarity_pct": round(similarity, 1),
        "resume_skills": sorted(resume_skills),
        "matched_skills": matched,
        "missing_skills": missing,
        "explanation": explanation,
        "recommendation": recommendation,
    }