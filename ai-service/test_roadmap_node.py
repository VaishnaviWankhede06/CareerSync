from app.graphs.roadmap_graph import (
    retrieve_resources_node,
    RoadmapState
)


test_state: RoadmapState = {
    "skill": "Machine Learning",
    "current_level": "beginner",
    "goal": "Build real-world machine learning projects",
    "duration_weeks": 8,
    "hours_per_day": 2,
    "retrieved_resources": [],
    "generated_roadmap": {},
    "error": None
}


result = retrieve_resources_node(test_state)

print("\nRetrieved Resources:\n")

for resource in result["retrieved_resources"]:
    print("Title:", resource["title"])
    print("URL:", resource["url"])
    print("Similarity:", resource["similarity_score"])
    print("-" * 40)