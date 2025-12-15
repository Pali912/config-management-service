from sqlalchemy.orm import Session
import models

def get_latest_version(db: Session, app_name: str, environment: str) -> int:
    result = (
        db.query(models.Config.version)
        .filter(
            models.Config.app_name == app_name,
            models.Config.environment == environment
        )
        .order_by(models.Config.version.desc())
        .first()
    )

    return result[0] if result else 0
