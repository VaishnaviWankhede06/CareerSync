from fastapi import APIRouter, HTTPException

from app.schemas.roadmap import RoadmapRequest
from app.graphs.roadmap_graph import build_roadmap_graph

router = APIRouter(
    prefix="/api/v1/roadmap",
    tags=["AI Learning Roadmap"]
)

roadmap_graph = build_roadmap_graph()


@router.post("/generate")
def generate_learning_roadmap(request: RoadmapRequest):

    initial_state = {
        "skill": request.skill,
        "current_level": request.current_level,
        "goal": request.goal,
        "duration_weeks": request.duration_weeks,
        "hours_per_day": request.hours_per_day,
        "retrieved_resources": [],
        "generated_roadmap": {},
        "error": None
    }

    try:
        result = roadmap_graph.invoke(initial_state)

        if result.get("error"):
            raise HTTPException(
                status_code=500,
                detail=result["error"]
            )

        return {
            "success": True,
            "roadmap": result["generated_roadmap"]
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Roadmap generation failed: {str(error)}"
        )