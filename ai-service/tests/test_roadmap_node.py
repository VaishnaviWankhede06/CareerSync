# from app.graphs.roadmap_graph import (
#     retrieve_resources_node,
#     RoadmapState
# )


# test_state: RoadmapState = {
#     "skill": "Machine Learning",
#     "current_level": "beginner",
#     "goal": "Build real-world machine learning projects",
#     "duration_weeks": 8,
#     "hours_per_day": 2,
#     "retrieved_resources": [],
#     "generated_roadmap": {},
#     "error": None
# }


# result = retrieve_resources_node(test_state)

# print("\nRetrieved Resources:\n")

# for resource in result["retrieved_resources"]:
#     print("Title:", resource["title"])
#     print("URL:", resource["url"])
#     print("Similarity:", resource["similarity_score"])
#     print("-" * 40)



from app.graphs.roadmap_graph import (
    retrieve_resources_node,
    RoadmapState
)


def test_retrieve_resources_node():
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

    # Check the returned result
    assert isinstance(result, dict)
    assert "retrieved_resources" in result
    assert isinstance(result["retrieved_resources"], list)
    assert result.get("error") is None

    # Validate resource structure when resources are found
    for resource in result["retrieved_resources"]:
        assert "title" in resource
        assert "url" in resource
        assert "similarity_score" in resource
