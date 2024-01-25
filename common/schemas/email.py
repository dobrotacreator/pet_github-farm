from pydantic import BaseModel


class EmailAccount(BaseModel):
    address: str
    password: str
