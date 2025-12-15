from pydantic import BaseModel

class ConfigCreate(BaseModel):
    app_name: str
    environment: str
    key: str
    value: str

class ConfigResponse(BaseModel):
    key: str
    value: str

    class Config:
        from_attributes = True
