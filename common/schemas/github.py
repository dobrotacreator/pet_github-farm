import json

from pydantic import BaseModel


class GithubAccount(BaseModel):
    username: str
    email: str
    password: str
    cookies: list[dict] = []

    def save_to_json(self, file_path: str) -> None:
        with open(file_path, 'w') as f:
            f.write(json.dumps(self.cookies, indent=2))
