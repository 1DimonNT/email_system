import copy
from datetime import datetime
from typing import List
from src.email import Email  # изменено
from src.status import Status  # изменено


class EmailService:
    def __init__(self, email: Email):
        self._original_email = email

    def add_send_date(self) -> str:
        return datetime.now().strftime("%Y-%m-%d")

    def send_email(self) -> List[Email]:
        sent_emails = []
        for recipient in self._original_email.recipients:
            new_email = copy.deepcopy(self._original_email)
            new_email.recipients = [recipient]
            new_email.date = self.add_send_date()
            new_email.status = Status.SENT if self._original_email.status == Status.READY else Status.FAILED
            sent_emails.append(new_email)
        return sent_emails


class LoggingEmailService(EmailService):
    def send_email(self) -> List[Email]:
        sent_emails = super().send_email()
        with open("send.log", "a", encoding="utf-8") as f:
            for email in sent_emails:
                f.write(f"{email.date} | {email.status} | {email.sender.address} -> {email.recipients[0].address}\n")
        return sent_emails