from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

from app.core.config import settings
from app.schemas.job_match import JobMatchAnalysis


def get_job_match_analyzer():

    if not settings.GEMINI_API_KEY:
        raise ValueError("Gemini API key is missing.")

    llm = ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        google_api_key=settings.GEMINI_API_KEY,
        temperature=0
    )

    structured_llm = llm.with_structured_output(
        JobMatchAnalysis
    )

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are an expert technical recruiter and job
            description matching assistant.

            Compare the candidate's resume with the job description.

            Rules:
            1. Identify the technical skills explicitly required
               or preferred in the job description.
            2. Assess each identified skill against the resume.
            3. Use only these statuses:
               - matched
               - partially_matched
               - missing
            4. matched means clear evidence of the skill in the resume.
            5. partially_matched means related knowledge or experience
               exists, but complete evidence is unavailable.
            6. missing means no supporting evidence exists in the resume.
            7. Never assume the candidate knows a skill.
            8. Include short resume evidence where available.
            9. Keep skill names distinct and avoid duplicates.
            10. Provide practical recommendations for closing skill gaps.
            11. Do not invent experience or qualifications.
            12. Classify each skill's importance:
                - required: explicitly mandatory or essential for the role.
                - preferred: listed as nice-to-have, bonus, or optional.
            13. If importance is unclear, classify the skill as required
                only when the job description clearly presents it as
                a core requirement. Otherwise classify it as preferred.
            14. Do not classify the same skill more than once.
            """
        ),
        (
            "human",
            """
            Candidate Resume:

            {resume_text}

            Job Description:

            {job_description}

            Analyze the candidate's suitability for this job.
            """
        )
    ])

    return prompt | structured_llm


def analyze_job_match(
    resume_text: str,
    job_description: str
) -> JobMatchAnalysis:

    if not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    if not job_description.strip():
        raise ValueError("Job description cannot be empty.")

    analyzer = get_job_match_analyzer()

    result = analyzer.invoke({
        "resume_text": resume_text,
        "job_description": job_description
    })

    # Step 1: Remove duplicate skills
    unique_skills = {}

    status_weights = {
        "matched": 1.0,
        "partially_matched": 0.5,
        "missing": 0.0
    }

    for assessment in result.skill_assessments:

        skill_key = assessment.skill.strip().casefold()

        if not skill_key:
            continue

        if skill_key not in unique_skills:
            unique_skills[skill_key] = assessment

        else:
            existing = unique_skills[skill_key]

            # Keep the more conservative status
            if (
                status_weights[assessment.status]
                < status_weights[existing.status]
            ):
                existing.status = assessment.status

            # Required takes priority over preferred
            if assessment.importance == "required":
                existing.importance = "required"

    # Step 2: Update unique skill assessments
    result.skill_assessments = list(unique_skills.values())

    # Step 3: Generate skill gaps from assessments
    result.skill_gaps = [
        assessment.skill
        for assessment in result.skill_assessments
        if assessment.status in [
            "missing",
            "partially_matched"
        ]
    ]

    return result

def calculate_job_match_score(
    analysis: JobMatchAnalysis
) -> int:

    status_weights = {
        "matched": 1.0,
        "partially_matched": 0.5,
        "missing": 0.0
    }

    importance_weights = {
        "required": 2.0,
        "preferred": 1.0
    }

    # Remove duplicate skills without inflating the score
    unique_skills = {}

    for assessment in analysis.skill_assessments:

        skill_key = assessment.skill.strip().casefold()

        if not skill_key:
            continue

        if skill_key not in unique_skills:
            unique_skills[skill_key] = assessment
        else:
            existing = unique_skills[skill_key]

            # Use the more conservative assessment if duplicated
            if (
                status_weights[assessment.status]
                < status_weights[existing.status]
            ):
                existing.status = assessment.status

            # Required importance takes priority
            if assessment.importance == "required":
                existing.importance = "required"

    if not unique_skills:
        return 0

    earned_score = 0.0
    maximum_score = 0.0

    for assessment in unique_skills.values():

        importance = importance_weights[assessment.importance]
        status = status_weights[assessment.status]

        earned_score += importance * status
        maximum_score += importance

    return round((earned_score / maximum_score) * 100)