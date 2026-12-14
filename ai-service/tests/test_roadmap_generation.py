# from app.graphs.roadmap_graph import (
#     retrieve_resources_node,
#     generate_roadmap_node
# )


# state = {
#     "skill": "Machine Learning",
#     "current_level": "beginner",
#     "goal": "Learn machine learning and build real-world projects",
#     "duration_weeks": 8,
#     "hours_per_day": 2,
#     "retrieved_resources": [],
#     "generated_roadmap": {},
#     "error": None
# }


# # Step 1: Retrieve resources
# retrieval_result = retrieve_resources_node(state)
# state.update(retrieval_result)

# # Step 2: Generate roadmap
# generation_result = generate_roadmap_node(state)
# state.update(generation_result)


# if state["error"]:
#     print("Error:", state["error"])
# else:
#     roadmap = state["generated_roadmap"]

#     print("\nPERSONALIZED LEARNING ROADMAP\n")
#     print("Skill:", roadmap["skill"])
#     print("Duration:", roadmap["total_weeks"], "weeks")

#     for week in roadmap["roadmap"]:
#         print(f"\nWeek {week['week']}: {week['title']}")

#         print("Topics:")
#         for topic in week["topics"]:
#             print("-", topic)

#         print("Practical Tasks:")
#         for task in week["practical_tasks"]:
#             print("-", task)

#         print("Project:", week["project"])

#     print("\nFinal Project:", roadmap["final_project"])

#     print("\nRecommended Resources:")
#     for resource in roadmap["recommended_resources"]:
#         print("-", resource)




from unittest.mock import patch
from unittest.mock import MagicMock

from app.graphs.roadmap_graph import (
    retrieve_resources_node,
    generate_roadmap_node
)


def get_initial_state():
    return {
        "skill": "Machine Learning",
        "current_level": "beginner",
        "goal": "Learn machine learning and build real-world projects",
        "duration_weeks": 8,
        "hours_per_day": 2,
        "retrieved_resources": [],
        "generated_roadmap": {},
        "error": None
    }


def test_retrieve_resources_node():
    state = get_initial_state()

    result = retrieve_resources_node(state)

    assert isinstance(result, dict)
    assert "retrieved_resources" in result
    assert result.get("error") is None




def test_generate_roadmap_node():
    state = get_initial_state()

    state["retrieved_resources"] = [
        {
            "title": "Python for Beginners",
            "url": "https://example.com/python",
            "skill": "Python",
            "level": "beginner"
        }
    ]

    mock_roadmap = {
        "skill": "Machine Learning",
        "current_level": "beginner",
        "goal": state["goal"],
        "total_weeks": 8,
        "roadmap": [
            {
                "week": week,
                "title": f"Week {week}",
                "topics": ["Python basics"],
                "practical_tasks": ["Complete a coding exercise"],
                "project": "Small Python project"
            }
            for week in range(1, 9)
        ],
        "final_project": "Machine Learning project",
        "recommended_resources": []
    }

    mock_result = MagicMock()
    mock_result.model_dump.return_value = mock_roadmap

    mock_chain = MagicMock()
    mock_chain.invoke.return_value = mock_result

    mock_llm = MagicMock()
    mock_structured_llm = MagicMock()

    mock_llm.with_structured_output.return_value = mock_structured_llm

    mock_prompt = MagicMock()
    mock_prompt.__or__.return_value = mock_chain

    with patch(
        "app.graphs.roadmap_graph.settings.GEMINI_API_KEY",
        "test-api-key"
    ), patch(
        "app.graphs.roadmap_graph.ChatGoogleGenerativeAI",
        return_value=mock_llm
    ), patch(
        "app.graphs.roadmap_graph.ChatPromptTemplate.from_messages",
        return_value=mock_prompt
    ):

        result = generate_roadmap_node(state)

    assert result["error"] is None
    assert result["generated_roadmap"] == mock_roadmap
    assert len(result["generated_roadmap"]["roadmap"]) == 8

    mock_chain.invoke.assert_called_once()
    mock_llm.with_structured_output.assert_called_once()
