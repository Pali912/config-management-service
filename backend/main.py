from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

import models
import schemas
from database import SessionLocal, engine
from config_logic import get_latest_version

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Configuration Management Service")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/configs")
def create_config(
    config: schemas.ConfigCreate,
    db: Session = Depends(get_db)
):
    latest_version = get_latest_version(
        db, config.app_name, config.environment
    )
    new_version = latest_version + 1

    new_config = models.Config(
        app_name=config.app_name,
        environment=config.environment,
        version=new_version,
        key=config.key,
        value=config.value
    )

    db.add(new_config)
    db.commit()

    return {
        "message": "Configuration added",
        "version": new_version
    }

@app.get("/configs/{app_name}/{environment}")
def fetch_config(
    app_name: str,
    environment: str,
    db: Session = Depends(get_db)
):
    latest_version = get_latest_version(db, app_name, environment)

    configs = (
        db.query(models.Config)
        .filter(
            models.Config.app_name == app_name,
            models.Config.environment == environment,
            models.Config.version == latest_version
        )
        .all()
    )

    return {
        "app": app_name,
        "environment": environment,
        "version": latest_version,
        "configs": {c.key: c.value for c in configs}
    }
@app.get("/configs/{app_name}/{environment}/history")
def config_history(
    app_name: str,
    environment: str,
    db: Session = Depends(get_db)
):
    configs = (
        db.query(models.Config)
        .filter(
            models.Config.app_name == app_name,
            models.Config.environment == environment
        )
        .order_by(models.Config.version.desc())
        .all()
    )

    history = {}
    for c in configs:
        history.setdefault(c.version, {})
        history[c.version][c.key] = c.value

    return {
        "app": app_name,
        "environment": environment,
        "history": history
    }
@app.post("/configs/{app_name}/{environment}/rollback/{version}")
def rollback_config(
    app_name: str,
    environment: str,
    version: int,
    db: Session = Depends(get_db)
):
    latest_version = get_latest_version(db, app_name, environment)

    if version >= latest_version:
        return {"error": "Invalid rollback version"}

    old_configs = (
        db.query(models.Config)
        .filter(
            models.Config.app_name == app_name,
            models.Config.environment == environment,
            models.Config.version == version
        )
        .all()
    )

    new_version = latest_version + 1

    for c in old_configs:
        db.add(
            models.Config(
                app_name=app_name,
                environment=environment,
                version=new_version,
                key=c.key,
                value=c.value
            )
        )

    db.commit()

    return {
        "message": "Rollback successful",
        "rolled_back_to": version,
        "new_version": new_version
    }
{
  "app_name": "payment-service",
  "environment": "prod",
  "key": "timeout",
  "value": "45"
}
