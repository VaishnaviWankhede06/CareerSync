# from app.graphs.roadmap_graph import build_roadmap_graph


# # Build compiled LangGraph workflow
# roadmap_graph = build_roadmap_graph()


# # User input
# initial_state = {
#     "skill": "Machine Learning",
#     "current_level": "beginner",
#     "goal": "Learn machine learning and build real-world projects",
#     "duration_weeks": 8,
#     "hours_per_day": 2,
#     "retrieved_resources": [],
#     "generated_roadmap": {},
#     "error": None
# }


# # Execute complete workflow
# result = roadmap_graph.invoke(initial_state)


# # Display result
# if result.get("error"):
#     print("\nWorkflow Error:", result["error"])

# else:
#     roadmap = result["generated_roadmap"]

#     print("\n========== PERSONALIZED LEARNING ROADMAP ==========")

#     print("Skill:", roadmap["skill"])
#     print("Level:", roadmap["current_level"])
#     print("Duration:", roadmap["total_weeks"], "weeks")
#     print("Goal:", roadmap["goal"])

#     for week in roadmap["roadmap"]:
#         print(f"\nWeek {week['week']}: {week['title']}")

#         print("\nTopics:")
#         for topic in week["topics"]:
#             print("-", topic)

#         print("\nPractical Tasks:")
#         for task in week["practical_tasks"]:
#             print("-", task)

#         print("\nProject:", week["project"])

#     print("\nFinal Project:")
#     print(roadmap["final_project"])

#     print("\nRecommended Resources:")
#     for resource in roadmap["recommended_resources"]:
#         print("-", resource["title"])
#         print("  URL:", resource["url"])

#     print("\n========== WORKFLOW COMPLETED ==========")



from app.graphs.roadmap_graph import build_roadmap_graph


def test_roadmap_graph_compilation():
    roadmap_graph = build_roadmap_graph()

    assert roadmap_graph is not None

    graph_structure = roadmap_graph.get_graph()
    node_names = set(graph_structure.nodes.keys())

    assert "retrieve_resources" in node_names
    assert "generate_roadmap" in node_names
    assert "validate_roadmap" in node_names
