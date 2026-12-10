from app.services.roadmap_retrieval_service import (
    index_learning_resources,
    retrieve_learning_resources
)


# Step 1: Store resources
count = index_learning_resources()

print(f"\nSuccessfully indexed {count} learning resources.")


# Step 2: Search resources
query = "I am a beginner and want to learn Python for machine learning"

results = retrieve_learning_resources(query, limit=5)

print("\nRetrieved Learning Resources:\n")

for resource in results:
    print("Title:", resource["title"])
    print("Skill:", resource["skill"])
    print("Level:", resource["level"])
    print("URL:", resource["url"])
    print("Similarity:", resource["similarity_score"])
    print("-" * 50)