import logging
from app.core.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="app.tasks.enrichment_tasks.enrich_new_threats", bind=True)
def enrich_new_threats(self):
    """Process all threats without enrichment records."""
    logger.info("🧠 Starting enrichment pipeline for new threats...")
    # TODO: Implement enrichment pipeline (Sprint 2, Issue #18)
    logger.info("✅ Enrichment complete (placeholder)")
    return {"status": "placeholder", "enriched": 0}


@celery_app.task(name="app.tasks.enrichment_tasks.re_enrich_threat", bind=True)
def re_enrich_threat(self, threat_id: str):
    """Re-run enrichment for a specific threat."""
    logger.info(f"🧠 Re-enriching threat {threat_id}...")
    # TODO: Implement (Sprint 2, Issue #18)
    logger.info(f"✅ Re-enrichment complete for {threat_id} (placeholder)")
    return {"threat_id": threat_id, "status": "placeholder"}
