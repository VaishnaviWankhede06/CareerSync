# from app.services.roadmap_retrieval_service import (
#     index_learning_resources,
#     retrieve_learning_resources
# )


# # Step 1: Store resources
# count = index_learning_resources()

# print(f"\nSuccessfully indexed {count} learning resources.")


# # Step 2: Search resources
# query = "I am a beginner and want to learn Python for machine learning"

# results = retrieve_learning_resources(query, limit=5)

# print("\nRetrieved Learning Resources:\n")

# for resource in results:
#     print("Title:", resource["title"])
#     print("Skill:", resource["skill"])
#     print("Level:", resource["level"])
#     print("URL:", resource["url"])
#     print("Similarity:", resource["similarity_score"])
#     print("-" * 50)


# from app.services.roadmap_retrieval_service import (
#     retrieve_learning_resources
# )


# def test_retrieve_learning_resources():
#     query = "I am a beginner and want to learn Python for machine learning"

#     results = retrieve_learning_resources(query, limit=5)

#     # Check the returned result
#     assert isinstance(results, list)
#     assert len(results) <= 5
#     assert len(results) > 0

#     # Validate resource structure when results are found
#     for resource in results:
#         assert "title" in resource
#         assert "skill" in resource
#         assert "level" in resource
#         assert "url" in resource
#         assert "similarity_score" in resource




import pytest

from app.services.roadmap_retrieval_service import (
    retrieve_learning_resources
)


@pytest.mark.parametrize(
    "query",
    [
        "I want to learn Python for machine learning",
        "I want to build AI applications using vector databases",
        "I want to learn backend API development",
    ]
)
def test_retrieve_learning_resources(query):

    results = retrieve_learning_resources(query, limit=5)

    assert isinstance(results, list)
    assert len(results) > 0
    assert len(results) <= 5

    for resource in results:
        assert "title" in resource
        assert "skill" in resource
        assert "level" in resource
        assert "url" in resource
        assert "similarity_score" in resource

        assert isinstance(resource["similarity_score"], float)
