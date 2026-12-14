from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

from app.core.config import settings
from app.schemas.job_match import (
    JobMatchAnalysis,
    SkillAssessment,
    JobSkillExtraction,
    SkillAssessmentBatch
)


def get_job_skills_extractor():
    """
    Extract individual skills from a job description.
    """

    if not settings.GEMINI_API_KEY:
        raise ValueError("Gemini API key is missing.")

    llm = ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        google_api_key=settings.GEMINI_API_KEY,
        temperature=0
    )

    structured_llm = llm.with_structured_output(
        JobSkillExtraction
    )

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are an expert technical recruiter.

            Extract all individual technical skills and technologies
            explicitly mentioned in the job description.

            STRICT RULES:

            1. Extract each independent skill separately.
            2. Never combine multiple skills into one item.
            3. Split skills connected by and, /, &, or commas
               when they represent separate technologies.
            4. Do not infer skills that are not mentioned.
            5. Mark explicitly mandatory skills as required.
            6. Mark optional or bonus skills as preferred.
            7. Do not duplicate skills.
            8. Ignore generic responsibilities and soft skills.
            9. Return only the extracted skills.

            Examples:
            - HTML/CSS → HTML, CSS
            - React.js and Node.js → React.js, Node.js
            - Generative AI and LLM APIs → Generative AI, LLM APIs
            - Cloud deployment and CI/CD → Cloud deployment, CI/CD
            """
        ),
        (
            "human",
            "Extract individual skills from this job description:\n\n{job_description}"
        )
    ])

    return prompt | structured_llm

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
"""You are an expert technical recruiter and resume-job matching assistant.

Your task is to compare a candidate's resume with a job description
accurately and conservatively.

STRICT RULES:

1. Extract individual skills from the job description.
2. Assess every skill separately. Never combine multiple skills
   into one assessment.
   Example: HTML, CSS, and responsive design must be three
   separate assessments.

3. Use only these statuses:
   - matched
   - partially_matched
   - missing

4. Mark a skill as "matched" only when the resume provides
   clear and direct evidence of that specific skill.

5. Mark a skill as "partially_matched" when the resume provides
   related evidence but does not establish the full skill.

6. Mark a skill as "missing" when there is no supporting
   evidence in the resume.

7. Never assume that knowing one technology means knowing
   another related technology.
   Example: JavaScript does not automatically prove TypeScript.
   React does not automatically prove Redux Toolkit.
   Python does not automatically prove FastAPI.

8. Every matched or partially_matched skill MUST include
   specific resume evidence.

9. Do not use generic evidence to justify unrelated skills.
   Example: API integration does not automatically prove
   debugging experience.

10. Do not invent candidate experience, projects, skills,
    qualifications, or achievements.

11. Classify importance as:
    - required: explicitly mandatory or essential in the JD.
    - preferred: optional, bonus, or nice-to-have.

12. Do not duplicate skills. Use consistent skill names.

13. Keep resume evidence concise and faithful to the
    candidate's actual resume.

14. Generate strengths and recommendations based only on
    the assessment results.

15. Do not recommend proceeding to an interview solely
    because the calculated match score is high.

16. The overall_fit_summary must accurately reflect the
    skill_assessments and skill_gaps. Never describe the
    candidate as having all required skills when any required
    skill is missing or partially matched. Mention important
    skill gaps clearly.

17. ATOMIC SKILL EXTRACTION — MANDATORY:

    Before assessing the resume, identify every individual
    skill and technology mentioned in the job description.

    Each skill_assessments item must represent exactly ONE
    independent skill or technology.

    Split skills connected by:
    - and
    - /
    - &
    - commas, when they represent separate technologies.

    Never return combined skill names.

    Examples:
    - "Generative AI and LLM APIs"
      → "Generative AI"
      → "LLM APIs"

    - "Cloud deployment and CI/CD"
      → "Cloud deployment"
      → "CI/CD"

    - "HTML/CSS"
      → "HTML"
      → "CSS"

    - "React.js and Node.js"
      → "React.js"
      → "Node.js"

    Each individual skill must receive its own:
    - status
    - importance
    - resume_evidence

    Do not combine independent skills in any assessment.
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

def assess_individual_skill(
    resume_text: str,
    job_description: str,
    skill_name: str,
    importance: str
) -> SkillAssessment:
    """
    Independently assess one individual skill against the resume.
    """

    llm = ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        google_api_key=settings.GEMINI_API_KEY,
        temperature=0
    )

    structured_llm = llm.with_structured_output(
        SkillAssessment
    )

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are an expert technical recruiter.

            Assess ONLY the specified skill against the candidate's resume.

            Rules:
            1. Return exactly the requested skill name.
            2. Use only matched, partially_matched, or missing.
            3. matched requires clear, direct resume evidence.
            4. partially_matched requires relevant but incomplete evidence.
            5. missing means no supporting resume evidence exists.
            6. Never infer one technology from another.
            7. Never invent experience or evidence.
            8. For matched or partially_matched, provide
               specific resume evidence.
            9. For missing, set resume_evidence to null.
            10. Preserve the supplied importance.
            """
        ),
        (
            "human",
            """
            Skill to assess: {skill_name}
            Importance: {importance}

            Candidate Resume:
            {resume_text}

            Job Description:
            {job_description}

            Assess only this skill.
            """
        )
    ])

    analyzer = prompt | structured_llm

    return analyzer.invoke({
        "skill_name": skill_name,
        "importance": importance,
        "resume_text": resume_text,
        "job_description": job_description
    })

def split_combined_skill(assessment):
    """
    Split known combined skills into individual assessments.
    """

    skill_splits = {
        "generative ai and llm apis": [
            "Generative AI",
            "LLM APIs"
        ],
        "cloud deployment and ci/cd": [
            "Cloud deployment",
            "CI/CD"
        ]
    }

    skill_key = assessment.skill.strip().casefold()

    if skill_key not in skill_splits:
        return [assessment]

    split_assessments = []

    for skill_name in skill_splits[skill_key]:
        split_assessments.append(
            assessment.model_copy(
                update={"skill": skill_name}
            )
        )

    return split_assessments


def validate_batch_assessments(
    extracted_skills: list,
    assessments: list[SkillAssessment]
) -> list[SkillAssessment]:
    """
    Validate Gemini's batch assessment response.
    """

    expected_skills = {
        skill.skill.strip().casefold(): skill.importance
        for skill in extracted_skills
    }

    returned_skills = {}

    for assessment in assessments:
        skill_key = assessment.skill.strip().casefold()

        if skill_key not in expected_skills:
            raise ValueError(
                f"Unexpected skill returned by Gemini: {assessment.skill}"
            )

        if skill_key in returned_skills:
            raise ValueError(
                f"Duplicate skill returned by Gemini: {assessment.skill}"
            )

        if assessment.importance != expected_skills[skill_key]:
            raise ValueError(
                f"Importance mismatch for skill: {assessment.skill}"
            )

        returned_skills[skill_key] = assessment

    missing_skills = set(expected_skills) - set(returned_skills)

    if missing_skills:
        raise ValueError(
            f"Gemini missed these skills: {', '.join(sorted(missing_skills))}"
        )

    return assessments

def assess_skills_batch(
    resume_text: str,
    job_description: str,
    extracted_skills: list
) -> list[SkillAssessment]:
    """
    Assess all extracted job skills in a single Gemini call.
    """

    if not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    if not extracted_skills:
        raise ValueError("No skills provided for assessment.")

    llm = ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        google_api_key=settings.GEMINI_API_KEY,
        temperature=0
    )

    structured_llm = llm.with_structured_output(
        SkillAssessmentBatch
    )

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are an expert technical recruiter.

            Assess every provided skill against the candidate's resume.

            STRICT RULES:

            1. Assess every provided skill separately.
            2. Return exactly one assessment for each provided skill.
            3. Never combine different skills.
            4. Do not add skills that are not in the provided list.
            5. Preserve each skill name and its importance exactly.
            6. Use only these statuses:
               - matched
               - partially_matched
               - missing
            7. Mark a skill as matched only when the resume provides
               clear supporting evidence.
            8. Mark a skill as partially_matched when evidence shows
               related or incomplete experience.
            9. Mark a skill as missing when there is no supporting
               evidence in the resume.
            10. Provide resume evidence for matched and partially
                matched skills.
            11. Do not invent candidate experience.
            """
        ),
        (
            "human",
            """
            Candidate Resume:
            {resume_text}

            Job Description:
            {job_description}

            Skills to Assess:
            {skills}
            """
        )
    ])

    chain = prompt | structured_llm

    result = chain.invoke({
        "resume_text": resume_text,
        "job_description": job_description,
        "skills": "\n".join(
            f"- {skill.skill} | Importance: {skill.importance}"
            for skill in extracted_skills
        )
    })

        # Validate Gemini response
    expected_skills = {
        skill.skill.strip().casefold(): skill.importance
        for skill in extracted_skills
    }

    returned_skills = {}

    for assessment in result.skill_assessments:
        skill_key = assessment.skill.strip().casefold()

        if skill_key not in expected_skills:
            raise ValueError(
                f"Unexpected skill returned by Gemini: {assessment.skill}"
            )

        if skill_key in returned_skills:
            raise ValueError(
                f"Duplicate skill returned by Gemini: {assessment.skill}"
            )

        if assessment.importance != expected_skills[skill_key]:
            raise ValueError(
                f"Importance mismatch for skill: {assessment.skill}"
            )

        returned_skills[skill_key] = assessment

    missing_skills = (
        set(expected_skills) - set(returned_skills)
    )

    if missing_skills:
        raise ValueError(
            f"Gemini missed these skills: {', '.join(missing_skills)}"
        )

    return validate_batch_assessments(
        extracted_skills,
        result.skill_assessments
    )


def analyze_job_match(
    resume_text: str,
    job_description: str
) -> JobMatchAnalysis:

    if not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    if not job_description.strip():
        raise ValueError("Job description cannot be empty.")

    # Step 1: Extract individual skills from the JD
    extractor = get_job_skills_extractor()

    extracted_result = extractor.invoke({
        "job_description": job_description
    })

    if not extracted_result.skills:
        raise ValueError(
            "No individual skills could be extracted from the job description."
        )

    # Step 2: Assess all skills in a single Gemini call
    skill_assessments = assess_skills_batch(
        resume_text=resume_text,
        job_description=job_description,
        extracted_skills=extracted_result.skills
    )

    # Step 3: Remove duplicate skills conservatively
    unique_skills = {}

    status_weights = {
        "matched": 1.0,
        "partially_matched": 0.5,
        "missing": 0.0
    }

    for assessment in skill_assessments:

        skill_key = assessment.skill.strip().casefold()

        if skill_key not in unique_skills:
            unique_skills[skill_key] = assessment

        else:
            existing = unique_skills[skill_key]

            if (
                status_weights[assessment.status]
                < status_weights[existing.status]
            ):
                existing.status = assessment.status
                existing.resume_evidence = assessment.resume_evidence

            if assessment.importance == "required":
                existing.importance = "required"

    final_assessments = list(unique_skills.values())

    # Step 4: Generate skill gaps
    skill_gaps = [
        skill.skill
        for skill in final_assessments
        if skill.status in ("missing", "partially_matched")
    ]

    # Step 5: Generate strengths
    strengths = [
        f"{skill.skill}: {skill.resume_evidence}"
        for skill in final_assessments
        if skill.status == "matched"
    ]

    # Step 6: Generate recommendations
    recommendations = [
        f"Improve your practical knowledge of {skill.skill}."
        for skill in final_assessments
        if skill.status in ("missing", "partially_matched")
    ]

    # Step 7: Generate summary
    matched_count = sum(
        skill.status == "matched"
        for skill in final_assessments
    )

    overall_fit_summary = (
        f"Matched {matched_count} out of "
        f"{len(final_assessments)} individual skills. "
        f"{len(skill_gaps)} skills need improvement."
    )

    return JobMatchAnalysis(
        skill_assessments=final_assessments,
        overall_fit_summary=overall_fit_summary,
        strengths=strengths,
        skill_gaps=skill_gaps,
        recommendations=recommendations
    )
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

def calculate_required_skills_score(
    analysis: JobMatchAnalysis
) -> int:
    """
    Calculate match percentage using only required skills.
    """

    status_weights = {
        "matched": 1.0,
        "partially_matched": 0.5,
        "missing": 0.0
    }

    required_skills = [
        assessment
        for assessment in analysis.skill_assessments
        if assessment.importance == "required"
    ]

    if not required_skills:
        return 0

    earned_score = sum(
        status_weights[skill.status]
        for skill in required_skills
    )

    maximum_score = len(required_skills)

    return round(
        (earned_score / maximum_score) * 100
    )