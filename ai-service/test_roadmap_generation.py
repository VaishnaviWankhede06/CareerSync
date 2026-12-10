from app.graphs.roadmap_graph import (
    retrieve_resources_node,
    generate_roadmap_node
)


state = {
    "skill": "Machine Learning",
    "current_level": "beginner",
    "goal": "Learn machine learning and build real-world projects",
    "duration_weeks": 8,
    "hours_per_day": 2,
    "retrieved_resources": [],
    "generated_roadmap": {},
    "error": None
}


# Step 1: Retrieve resources
retrieval_result = retrieve_resources_node(state)
state.update(retrieval_result)

# Step 2: Generate roadmap
generation_result = generate_roadmap_node(state)
state.update(generation_result)


if state["error"]:
    print("Error:", state["error"])
else:
    roadmap = state["generated_roadmap"]

    print("\nPERSONALIZED LEARNING ROADMAP\n")
    print("Skill:", roadmap["skill"])
    print("Duration:", roadmap["total_weeks"], "weeks")

    for week in roadmap["roadmap"]:
        print(f"\nWeek {week['week']}: {week['title']}")

        print("Topics:")
        for topic in week["topics"]:
            print("-", topic)

        print("Practical Tasks:")
        for task in week["practical_tasks"]:
            print("-", task)

        print("Project:", week["project"])

    print("\nFinal Project:", roadmap["final_project"])

    print("\nRecommended Resources:")
    for resource in roadmap["recommended_resources"]:
        print("-", resource)