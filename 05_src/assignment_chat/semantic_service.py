"""
semantic_service.py

This module provides a simple service layer for returning semantically similiar quotes and returning semantic search
results in a human-friendly format. 

"""
from dataclasses import dataclass
from typing import List
import numpy as np
from openai import OpenAI
import os 

client = OpenAI(base_url='https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1', 
                api_key='any value',
                default_headers={"x-api-key": os.getenv('API_GATEWAY_KEY')})


#-----------
# Dataset --
#-----------

# Python list of quotes to semantically search over 
documents = [
    "Freedom consists not in doing what we like, but in having the right to do what we ought.",
    "Those who deny freedom to others deserve it not for themselves.",
    "Liberty, when it begins to take root, is a plant of rapid growth.",
    "Freedom lies in being bold.",
    "Is freedom anything else than the right to live as we wish?",
    "I am no bird and no net ensnares me: I am a free human being with an independent will.",
    "The secret to happiness is freedom... And the secret to freedom is courage.",
    "Freedom is the oxygen of the soul.",
    "Life without liberty is like a body without spirit."
]

#----------------------
# Embedding Function --
#----------------------

def get_embedding(text: str, model: str = "text-embedding-3-small") -> List[float]:
    """
    Converts text into an embedding vector using OpenAI.
    """
    text = text.replace("\n", " ")
    return client.embeddings.create(
        input = [text],
        model = model
    ).data[0].embedding


#-------------------------
# Build Embeddings Once --
#-------------------------

embeddings = [get_embedding(doc) for doc in documents]
embedding_array = np.array(embeddings)

# Normalize once so consine similarity works properly 
embedding_array = embedding_array / (np.linalg.norm(embedding_array, axis = 1, keepdims= True) +1e-12)


#--------------------
# Result Structure --
#--------------------

@dataclass
class SemanticHit:
    score: float
    text: str


#---------------------------
# Semantic Query Function --
#---------------------------

def semantic_query(
        user_query: str,
        top_k: int = 3,
        min_score: float = 0.35
) -> List[SemanticHit]:
    """
    Finds the most semantically similiar quotes using cosine similarity. 
    """

    # 1. Embeded user query
    query_embedding = np.array(get_embedding(user_query))

    # 2. Normalize query vector
    query_embedding = query_embedding / (np.linalg.norm(query_embedding) +1e-12)

    # 3. Compute cosine similarity
    scores = embedding_array @ query_embedding

    # 4. Sort highest to lowest
    sorted_indices = np.argsort(scores)[::-1]

    hits: List[SemanticHit] = []

    for idx in sorted_indices:
        score = float(scores[idx])

        if score < min_score:
            break

        hits.append(
            SemanticHit(score=score, text=documents[idx])
            )
        
        if len(hits) >= top_k:
            break

    return hits


#-------------------
# Format Response --
#-------------------

def format_hits(user_query: str, hits: List[SemanticHit]) -> str:
    if not hits:
        return (
            f"I searched the dataset but couldn't find a strong match for '{user_query}'. "
            "Try rephrasing the question"
        )
    
    response = [f"Here are the most relevant quotes related to '{user_query}':\n"]

    for i, hit in enumerate(hits, start = 1):
        response.append(
            f"{i}. (similarity {hit.score:.3f}) {hit.text}"
        )
    
    return "\n".join(response)