from memory.embeddings import get_embedding_model
import numpy as np
import logging
from graph.state import State

logger = logging.getLogger(__name__)

def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def deduplicate_scenarios(state: State) -> State:
    """
    Agent node to remove overlapping or redundant scenarios based on semantic similarity.
    """
    logger.info("Executing Deduplication Agent")

    scenarios = state.get("generated_scenarios", [])
    if not scenarios:
        return {"deduplicated_scenarios": []}

    embedding_model = get_embedding_model()

    # Extract text to embed (title + expected results is usually good enough)
    texts_to_embed = [f"{s['title']} {s['expected_results']}" for s in scenarios]

    try:
        embeddings = embedding_model.embed_documents(texts_to_embed)

        deduped = []
        threshold = 0.90 # high similarity threshold

        for i, current_scenario in enumerate(scenarios):
            is_duplicate = False
            current_emb = embeddings[i]

            # Compare with already accepted scenarios
            for accepted_scenario in deduped:
                # Find the index of the accepted scenario to get its embedding
                accepted_idx = scenarios.index(accepted_scenario)
                accepted_emb = embeddings[accepted_idx]

                sim = cosine_similarity(current_emb, accepted_emb)
                if sim > threshold:
                    logger.info(f"Duplicate found: '{current_scenario['title']}' is too similar to '{accepted_scenario['title']}' (Sim: {sim:.2f})")
                    is_duplicate = True
                    break

            if not is_duplicate:
                deduped.append(current_scenario)

        logger.info(f"Deduplication complete. Reduced from {len(scenarios)} to {len(deduped)} scenarios.")
        return {"deduplicated_scenarios": deduped}

    except Exception as e:
        logger.error(f"Error in deduplication: {str(e)}")
        # Fallback to original list if error
        return {"deduplicated_scenarios": scenarios}