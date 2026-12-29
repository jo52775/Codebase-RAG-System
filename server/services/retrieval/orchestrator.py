from loguru import logger
from sqlalchemy import select
from sqlalchemy.orm import Session
from services.retrieval.query_transformer import user_query_to_tsquery, embed_user_query
from services.retrieval.searcher import lexical_similarity_search, semantic_similarity_search
from services.retrieval.candidate_selector import kneedle_algorithm, return_unique_candidates, rerank_candidates, reciprocal_rank_fusion
from services.embedding_model import Embedding_Model
from sentence_transformers import CrossEncoder
from uuid import UUID

def retrieval_orchestrator(user_query_text: str, repo_id: UUID, db: Session, reranker_model: CrossEncoder | None):
    try:
        lexical_candidates = []
        semantic_candidates = []

        # TEXT (LEXICAL) SIMILARITY SEARCH
        tsquery = user_query_to_tsquery(user_query_text)
        lexeme_breakdown = f"{db.scalar(select(tsquery))}"
        lexical_candidates = lexical_similarity_search(tsquery, repo_id, db)

        # VECTOR (SEMANTIC) SIMILARITY SEARCH
        e = Embedding_Model()
        embedder = e.initialize_embedding_model()
        embedded_query = embed_user_query(user_query_text, embedder)
        semantic_candidates = semantic_similarity_search(embedded_query, repo_id, db)

        # APPLY KNEEDLE ALGORITHM
        new_lexical_candidates = kneedle_algorithm(lexical_candidates)
        new_semantic_candidates = kneedle_algorithm(semantic_candidates)

        # RE-RANKING CANDIDATES USING LOCAL CROSS-ENCODER
        if(reranker_model is None):
            # In the case that the reranker model is unavailable, use reciprocal rank fusion
            logger.info('Using reciprocal rank fusion for final candidate ranking')
            final_ranked_candidates = reciprocal_rank_fusion(new_lexical_candidates, new_semantic_candidates)
            return {"candidates": final_ranked_candidates, "lexemes": lexeme_breakdown, "vector": embedded_query, "reranked": False}
        else:
            unique_candidates = return_unique_candidates(new_lexical_candidates + new_semantic_candidates)
            final_ranked_candidates = rerank_candidates(user_query_text, unique_candidates, reranker_model)
            return {"candidates": final_ranked_candidates, "lexemes": lexeme_breakdown, "vector": embedded_query, "reranked": True}

    except Exception as e:
        logger.error(f"RAG process failed at retrieval step: ", e)
        raise e


    
