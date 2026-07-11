from pydantic import BaseModel


class HCPRead(BaseModel):
    id: int
    name: str
    specialty: str
    institution: str
    territory: str
    segment: str

    model_config = {"from_attributes": True}
