from dataclasses import dataclass
from typing import Union, List, Optional
from src.status import Status
from src.email_address import EmailAddress
from src.utils import clean_text


@dataclass
class Email:
    subject: str
    body: str
    sender: EmailAddress
    recipients: Union[EmailAddress, List[EmailAddress]]
    date: Optional[str] = None
    short_body: Optional[str] = None
    status: Status = Status.DRAFT

    def __post_init__(self):
        if isinstance(self.recipients, EmailAddress):
            self.recipients = [self.recipients]

    def get_recipients_str(self) -> str:
        return ', '.join(r.masked for r in self.recipients)

    def clean_data(self) -> "Email":
        self.subject = clean_text(self.subject)
        self.body = clean_text(self.body)
        return self

    def add_short_body(self, n: int = 10) -> "Email":
        if self.body:
            self.short_body = self.body[:n] + ('...' if len(self.body) > n else '')
        return self

    def is_valid_fields(self) -> bool:
        return bool(self.subject and self.body and self.sender and self.recipients)

    def prepare(self) -> "Email":
        self.clean_data()
        self.add_short_body()
        self.status = Status.READY if self.is_valid_fields() else Status.INVALID
        return self

    def __str__(self) -> str:
        recipients_str = self.get_recipients_str()
        body_display = self.short_body if self.short_body else self.body
        date_str = self.date or "не отправлено"
        return (f"Status: {self.status}\n"
                f"Кому: {recipients_str}\n"
                f"От: {self.sender.masked}\n"
                f"Тема: {self.subject}, дата {date_str}\n"
                f"{body_display}")