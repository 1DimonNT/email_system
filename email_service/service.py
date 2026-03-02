import copy
import logging
from datetime import datetime
from typing import List

from .models import Email, Status


class EmailService:
    """Сервис для отправки электронных писем."""

    def send_email(self, email: Email) -> List[Email]:
        """
        Имитирует отправку письма каждому получателю.
        Возвращает список новых писем (по одному на получателя).
        Исходное письмо не изменяется.
        """
        if not isinstance(email, Email):
            raise TypeError("email must be an instance of Email")

        sent_emails: List[Email] = []
        current_date = datetime.now()

        for recipient in email.recipients:
            # 1. Создаем глубокую копию для каждого получателя
            # Используем deepcopy, чтобы быть уверенными, что изменения в копии не затронут оригинал.
            # EmailAddress внутри тоже будут скопированы.
            email_copy = copy.deepcopy(email)
            # Заменяем общий список получателей на конкретного получателя
            email_copy.recipients = [recipient]

            # 2. Устанавливаем дату отправки
            email_copy.date = current_date

            # 3. Меняем статус на основе статуса *оригинального* письма
            # В ТЗ: "Статус меняется на SENT, если исходный статус был READY, иначе FAILED."
            # Важно: мы смотрим на статус email, который пришел в аргументе, а не на email_copy
            if email.status == Status.READY:
                email_copy.status = Status.SENT
            else:
                email_copy.status = Status.FAILED

            sent_emails.append(email_copy)

        return sent_emails


class LoggingEmailService(EmailService):
    """EmailService с логированием отправки в файл."""

    def __init__(self, log_file: str = "send.log"):
        self.log_file = log_file
        # Настраиваем логгер для этого класса
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)
        # Создаем обработчик файла, если его еще нет, чтобы избежать дублирования записей
        if not self.logger.handlers:
            handler = logging.FileHandler(log_file, encoding="utf-8")
            formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

    def send_email(self, email: Email) -> List[Email]:
        """
        Отправляет письмо и логирует результат.
        """
        # Вызываем родительский метод, чтобы получить список отправленных писем
        sent_emails = super().send_email(email)

        # Логируем информацию об отправке
        for sent_email in sent_emails:
            recipient = sent_email.recipients[0]  # В отправленном письме всегда один получатель
            log_message = (
                f"Email sent to {recipient}. "
                f"Subject: '{sent_email.subject}', "
                f"Status: {sent_email.status.value}"
            )
            self.logger.info(log_message)

        return sent_emails