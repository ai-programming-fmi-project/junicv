from datetime import datetime

from app.contracts.base import Contract
from app.contracts.form import Form


class Profile(Contract):
    id: int
    github_login: str
    cv_file_name: str | None
    cv_page_count: int | None
    cv_uploaded_at: datetime | None
    form: Form
    changed_at: datetime
