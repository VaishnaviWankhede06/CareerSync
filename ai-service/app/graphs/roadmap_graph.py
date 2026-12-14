from typing import TypedDict

from app.schemas.roadmap import RoadmapRequest
from app.services.roadmap_retrieval_service import (
    retrieve_learning_resources
)
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
import time
from langchain_google_genai.chat_models import GoogleAPIError
from app.core.config import settings
from app.schemas.roadmap import PersonalizedRoadmap
from langgraph.graph import StateGraph, START, END
from app.data.learning_resources import LEARNING_RESOURCES

class RoadmapState(TypedDict):
    # User input
    skill: str
    current_level: str
    goal: str
    duration_weeks: int
    hours_per_day: float

    # Retrieved RAG resources
    retrieved_resources: list[dict]

    # Generated roadmap
    generated_roadmap: dict

    # Workflow error handling
    error: str | None





def retrieve_resources_node(state: RoadmapState):
    query = (
        f"Learn {state['skill']} "
        f"at {state['current_level']} level. "
        f"Goal: {state['goal']}"
    )

    resources = retrieve_learning_resources(
        query=query,
        limit=len(LEARNING_RESOURCES)
    )

    requested_skill = state["skill"].strip().casefold()

    def resource_priority(resource):
        resource_skill = resource.get("skill", "").casefold()

        prerequisites = [
            skill.casefold()
            for skill in resource.get("prerequisite_for", [])
        ]

        if resource_skill == requested_skill:
            priority = 0
        elif requested_skill in prerequisites:
            priority = 1
        else:
            priority = 2

        similarity = resource.get("similarity_score", 0)

        return (priority, -similarity)

    resources.sort(key=resource_priority)

    return {
        "retrieved_resources": resources[:5],
        "error": None
    }


def generate_roadmap_node(state: RoadmapState) -> dict:
    """
    Generate a personalized learning roadmap
    using Gemini and retrieved RAG resources.
    """

    if not settings.GEMINI_API_KEY:
        return {"error": "Gemini API key is missing."}

    llm = ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        google_api_key=settings.GEMINI_API_KEY,
        temperature=0.3
    )

    structured_llm = llm.with_structured_output(
        PersonalizedRoadmap
    )

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are an expert technical learning mentor.

            Create a practical and personalized learning roadmap.

            Rules:
            1. Respect the user's current knowledge level.
            2. Follow the user's learning goal.
            3. Divide the roadmap into the exact number of weeks requested.
            4. Consider the available daily study hours.
            5. Include concepts, practical tasks and projects.
            6. Start with fundamentals when the user is a beginner.
            7. Make the roadmap progressively more advanced.
            8. Use the supplied learning resources as references.
            9. Never invent resource URLs.
            10. Do not claim that a resource covers a topic
                unless its supplied description supports it.
            11. Include a meaningful final project.
            12. Prioritize resources directly related to the requested skill.
            13. Include prerequisite resources only when they are useful
                for the user's current level.
            14. Include only resources supplied in the retrieved context.
            15. Preserve the exact title and URL from each supplied resource.
            16. Do not invent, modify or generate resource URLs.
            """
        ),
        (
            "human",
            """
            Create a personalized learning roadmap.

            Skill: {skill}
            Current level: {current_level}
            Goal: {goal}
            Duration: {duration_weeks} weeks
            Study hours per day: {hours_per_day}

            Retrieved learning resources:
            {resources}
            """
        )
    ])

    chain = prompt | structured_llm
    result = None

    for attempt in range(3):
        try:
            result = chain.invoke({
                "skill": state["skill"],
                "current_level": state["current_level"],
                "goal": state["goal"],
                "duration_weeks": state["duration_weeks"],
                "hours_per_day": state["hours_per_day"],
                "resources": state["retrieved_resources"]
            })
            break

        except GoogleAPIError as error:
            error_message = str(error)

            if "503" not in error_message and "UNAVAILABLE" not in error_message:
                raise

            if attempt == 2:
                return {
                    "generated_roadmap": {},
                    "error": "Gemini is temporarily unavailable. Please try again later."
                }

            time.sleep(2 ** (attempt + 1))

    return {
        "generated_roadmap": result.model_dump(),
        "error": None
    }

from app.schemas.roadmap import PersonalizedRoadmap


# def validate_roadmap_node(state: RoadmapState) -> dict:
#     """
#     Validate the generated roadmap before returning it.
#     """

#     try:
#         roadmap = PersonalizedRoadmap.model_validate(
#             state["generated_roadmap"]
#         )

#         # Ensure the requested duration is respected.
#         if len(roadmap.roadmap) != state["duration_weeks"]:
#             raise ValueError(
#                 "Generated roadmap does not match requested duration."
#             )

#         # Ensure every week has a valid sequential number.
#         expected_weeks = list(
#             range(1, state["duration_weeks"] + 1)
#         )

#         actual_weeks = [
#             week.week for week in roadmap.roadmap
#         ]

#         if actual_weeks != expected_weeks:
#             raise ValueError(
#                 "Roadmap week numbers must be sequential."
#             )

#         # Ensure the requested skill is preserved.
#         if roadmap.skill.strip().lower() != state["skill"].strip().lower():
#             raise ValueError(
#                 "Generated roadmap skill does not match requested skill."
#             )

#         return {
#             "generated_roadmap": roadmap.model_dump(),
#             "error": None
#         }

#     except Exception as error:
#         return {
#             "error": f"Roadmap validation failed: {str(error)}"
#         }



def validate_roadmap_node(state: RoadmapState) -> dict:
    """
    Validate the generated roadmap before returning it.
    """

    # Stop validation if an earlier node failed.
    if state.get("error"):
        return {
            "generated_roadmap": {},
            "error": state["error"]
        }

    try:
        roadmap = PersonalizedRoadmap.model_validate(
            state["generated_roadmap"]
        )

        if len(roadmap.roadmap) != state["duration_weeks"]:
            raise ValueError(
                "Generated roadmap does not match requested duration."
            )

        expected_weeks = list(
            range(1, state["duration_weeks"] + 1)
        )

        actual_weeks = [
            week.week for week in roadmap.roadmap
        ]

        if actual_weeks != expected_weeks:
            raise ValueError(
                "Roadmap week numbers must be sequential."
            )

        if roadmap.skill.strip().lower() != state["skill"].strip().lower():
            raise ValueError(
                "Generated roadmap skill does not match requested skill."
            )

        return {
            "generated_roadmap": roadmap.model_dump(),
            "error": None
        }

    except Exception as error:
        return {
            "error": f"Roadmap validation failed: {str(error)}"
        }


def build_roadmap_graph():
    """
    Build and compile the personalized roadmap workflow.
    """

    workflow = StateGraph(RoadmapState)

    # Register workflow nodes
    workflow.add_node(
        "retrieve_resources",
        retrieve_resources_node
    )

    workflow.add_node(
        "generate_roadmap",
        generate_roadmap_node
    )

    workflow.add_node(
        "validate_roadmap",
        validate_roadmap_node
    )

    # Define workflow sequence
    workflow.add_edge(START, "retrieve_resources")

    workflow.add_edge(
        "retrieve_resources",
        "generate_roadmap"
    )

    workflow.add_edge(
        "generate_roadmap",
        "validate_roadmap"
    )

    workflow.add_edge("validate_roadmap", END)

    # Compile graph
    return workflow.compile()