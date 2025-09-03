from datetime import datetime
from app.db.database import SessionLocal
from app.services.ingestor import ingest_log_item
from app.services import etl as etl_service
from app.services.ai.model_registry import ensure_default_models
from app.services.ai.inference import recent_event_counts, simple_anomaly_scores, upsert_inferences


def main():
    db = SessionLocal()
    try:
        site = "Gunter"
        logs = [
            ("2023-01-16 08:30", "Parts Manufactured", "John Doe", "Micheal"),
            ("2023-01-16 08:45", "Scheduled Maintenance", "Ursula Turner", "Victor White"),
            ("2023-01-16 09:15", "Scheduled Maintenance", "Alice Smith", "David Johnson"),
            ("2023-01-16 09:30", "Unplanned Maintenance", "Walter Garcia", "Xena Johnson"),
            ("2023-01-16 10:00", "Unplanned Maintenance", "Bob Miller", "Eva Davis"),
            ("2023-01-16 10:15", "Parts Manufactured", "Yvonne Anderson", "Zack Davis"),
            ("2023-01-16 11:30", "Setup", "Catherine Wilson", "Frank Brown"),
            ("2023-01-16 11:45", "Cooldown", "Amy Smith", "Brian Taylor"),
            ("2023-01-16 13:00", "Cooldown", "George Taylor", "Helen Martinez"),
            ("2023-01-16 13:15", "Setup", "Carlos Brown", "Diana Harris"),
            ("2023-01-16 14:30", "Unplanned Maintenance", "Ivy White", "Jack Anderson"),
            ("2023-01-16 14:45", "Unplanned Maintenance", "Eva Turner", "Frank White"),
            ("2023-01-16 15:45", "Scheduled Maintenance", "Ken Clark", "Laura Garcia"),
            ("2023-01-16 16:00", "Parts Manufactured", "George Harris", "Holly Clark"),
            ("2023-01-16 16:30", "Parts Manufactured", "Mark Harris", "Nancy Lewis"),
            ("2023-01-16 17:15", "Unplanned Maintenance", "Olivia Martin", "Paul King"),
            ("2023-01-16 17:45", "Scheduled Maintenance", "Ivy Anderson", "Jack Turner"),
            ("2023-01-16 18:00", "Setup", "Quinn Young", "Ray Turner"),
            ("2023-01-16 18:30", "Cooldown", "Ken Garcia", "Laura White"),
            ("2023-01-16 19:15", "Unplanned Maintenance", "Mark Turner", "Nina Harris"),
            ("2023-01-16 19:30", "Cooldown", "Samantha Harris", "Tom Brown"),
        ]
        for ts, et, op, sv in logs:
            ingest_log_item(
                db=db,
                timestamp=datetime.fromisoformat(ts),
                event_type=et,
                operator=op,
                serviced_by=sv,
                machine_code="GEN-1",
                site_name=site,
            )
        db.commit()

        # Run ETL and AI
        run = etl_service.start_etl(db, job_name="seed_etl")
        meta1 = etl_service.etl_events_to_incidents(db)
        meta2 = etl_service.aggregate_production_metrics(db)
        etl_service.finish_etl(db, run, status="succeeded", meta={**meta1, **meta2})
        ensure_default_models()
        current = recent_event_counts(db)
        baseline = {"Unplanned Maintenance": 2.0, "Equipment Failure": 1.0, "Planned Maintenance": 3.0}
        scores = simple_anomaly_scores(current, baseline)
        upsert_inferences(db, scores)
        db.commit()
        print("Seeded logs, ETL, and AI inferences.")
    finally:
        db.close()


if __name__ == "__main__":
    main()

