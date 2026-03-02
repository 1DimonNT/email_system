"""Пакет для работы с email-сообщениями."""

# Используем относительные импорты
from .models import Email, EmailAddress, Status
from .service import EmailService, LoggingEmailService

__all__ = [
    "Email",
    "EmailAddress",
    "Status",
    "EmailService",
    "LoggingEmailService",
]