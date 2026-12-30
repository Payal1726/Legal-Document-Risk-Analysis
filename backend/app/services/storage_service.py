import logging
from typing import List, Optional, Dict
from datetime import datetime
from app.database import get_database
from app.models.document import DocumentMetadata
from app.models.analysis import AnalysisResult

logger = logging.getLogger("legal_risk.storage")

# In-memory fallback caches if MongoDB is temporarily unavailable
_memory_documents: Dict[str, dict] = {}
_memory_analyses: Dict[str, dict] = {}

class StorageService:
    @classmethod
    async def save_document(cls, doc: DocumentMetadata) -> str:
        db = get_database()
        doc_dict = doc.model_dump()
        doc_dict["_id"] = doc.id
        
        if db is not None:
            try:
                await db["documents"].update_one(
                    {"_id": doc.id},
                    {"$set": doc_dict},
                    upsert=True
                )
                logger.info(f"Saved document {doc.id} to MongoDB.")
                return doc.id
            except Exception as e:
                logger.warning(f"Error saving document to MongoDB: {e}. Storing in memory fallback.")
        
        _memory_documents[doc.id] = doc_dict
        return doc.id

    @classmethod
    async def get_document(cls, doc_id: str) -> Optional[dict]:
        db = get_database()
        if db is not None:
            try:
                doc = await db["documents"].find_one({"_id": doc_id})
                if doc:
                    doc.pop("_id", None)
                    return doc
            except Exception as e:
                logger.warning(f"Error reading document from MongoDB: {e}.")
        return _memory_documents.get(doc_id)

    @classmethod
    async def save_analysis(cls, analysis: AnalysisResult) -> str:
        db = get_database()
        analysis_dict = analysis.model_dump()
        analysis_dict["_id"] = analysis.id
        
        # Serialize datetime
        analysis_dict["analyzed_at"] = analysis.analyzed_at.isoformat()

        if db is not None:
            try:
                await db["analyses"].update_one(
                    {"_id": analysis.id},
                    {"$set": analysis_dict},
                    upsert=True
                )
                logger.info(f"Saved analysis {analysis.id} to MongoDB.")
                return analysis.id
            except Exception as e:
                logger.warning(f"Error saving analysis to MongoDB: {e}. Storing in memory fallback.")
                
        _memory_analyses[analysis.id] = analysis_dict
        return analysis.id

    @classmethod
    async def get_analysis(cls, analysis_id: str) -> Optional[dict]:
        db = get_database()
        if db is not None:
            try:
                res = await db["analyses"].find_one({"_id": analysis_id})
                if res:
                    res.pop("_id", None)
                    if isinstance(res.get("analyzed_at"), str):
                        res["analyzed_at"] = datetime.fromisoformat(res["analyzed_at"])
                    return res
            except Exception as e:
                logger.warning(f"Error reading analysis from MongoDB: {e}.")
                
        cached = _memory_analyses.get(analysis_id)
        if cached:
            cached_copy = dict(cached)
            if isinstance(cached_copy.get("analyzed_at"), str):
                cached_copy["analyzed_at"] = datetime.fromisoformat(cached_copy["analyzed_at"])
            return cached_copy
        return None

    @classmethod
    async def get_history(cls, limit: int = 20) -> List[dict]:
        """Returns recent analyzed documents summary."""
        db = get_database()
        history = []
        if db is not None:
            try:
                cursor = db["analyses"].find(
                    {},
                    {
                        "_id": 0,
                        "id": 1,
                        "document_id": 1,
                        "filename": 1,
                        "source": 1,
                        "file_type": 1,
                        "extraction_method": 1,
                        "analyzed_at": 1,
                        "overall_risk_level": 1,
                        "overall_risk_score": 1,
                        "trust_score": 1,
                        "no_risk_count": 1,
                        "low_risk_count": 1,
                        "medium_risk_count": 1,
                        "high_risk_count": 1,
                        "red_flag_count": 1,
                        "green_flag_count": 1,
                        "total_clauses": 1
                    }
                ).sort("analyzed_at", -1).limit(limit)
                
                async for item in cursor:
                    history.append(item)
                return history
            except Exception as e:
                logger.warning(f"Error fetching history from MongoDB: {e}.")

        # Fallback to in-memory items
        for item in sorted(_memory_analyses.values(), key=lambda x: str(x.get("analyzed_at", "")), reverse=True)[:limit]:
            history.append({
                "id": item.get("id"),
                "document_id": item.get("document_id"),
                "filename": item.get("filename"),
                "source": item.get("source"),
                "file_type": item.get("file_type"),
                "extraction_method": item.get("extraction_method"),
                "analyzed_at": item.get("analyzed_at"),
                "overall_risk_level": item.get("overall_risk_level"),
                "overall_risk_score": item.get("overall_risk_score"),
                "trust_score": item.get("trust_score", 0.0),
                "no_risk_count": item.get("no_risk_count", 0),
                "low_risk_count": item.get("low_risk_count", 0),
                "medium_risk_count": item.get("medium_risk_count", 0),
                "high_risk_count": item.get("high_risk_count", 0),
                "red_flag_count": item.get("red_flag_count", 0),
                "green_flag_count": item.get("green_flag_count", 0),
                "total_clauses": item.get("total_clauses")
            })
        return history

