from __future__ import annotations

import enum
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Union, List


class Status(enum.StrEnum):
    """Статус письма."""
    DRAFT = "draft"
    READY = "ready"
    SENT = "sent"
    FAILED = "failed"
    INVALID = "invalid"


class EmailAddress:
    """Инкапсулирует email-адрес с валидацией и маскированием."""

    def __init__(self, address: str):
        self._original_address = address
        self._normalized_address = self._normalize(address)
        self._validate(self._normalized_address)

    @staticmethod
    def _normalize(address: str) -> str:
        """Нормализация: нижний регистр и обрезка пробелов."""
        return address.lower().strip()

    @staticmethod
    def _validate(address: str) -> None:
        """Валидация: должен содержать @ и заканчиваться на .com/.ru/.net."""
        if not address:
            raise ValueError("Email address cannot be empty.")
        if "@" not in address:
            raise ValueError(f"Email address '{address}' must contain '@'.")
        # Проверяем окончание домена
        valid_domains = (".com", ".ru", ".net")
        if not address.endswith(valid_domains):
            raise ValueError(
                f"Email address '{address}' must end with one of {valid_domains}."
            )
        # Простая проверка на наличие точки после @
        local_part, domain = address.rsplit("@", 1)
        if "." not in domain:
            raise ValueError(f"Domain part of email '{address}' must contain a dot.")

    @property
    def masked(self) -> str:
        """
        Маскированный вывод: первые_2_символа + "***@" + домен.
        Например: jo***@example.com
        """
        local_part, domain = self._normalized_address.split("@", 1)
        if len(local_part) <= 2:
            # Если локальная часть очень короткая, показываем её всю? Или звездочки? Выбрал звездочки.
            masked_local = local_part[0] + "***" if local_part else "***"
        else:
            masked_local = local_part[:2] + "***"
        return f"{masked_local}@{domain}"

    def __repr__(self) -> str:
        """Представление адреса для разработчика."""
        return f'EmailAddress("{self._original_address}")'

    def __str__(self) -> str:
        """Строковое представление (нормализованный адрес)."""
        return self._normalized_address


@dataclass
class Email:
    """Модель письма."""
    subject: str
    body: str
    sender: EmailAddress
    recipients: Union[str, EmailAddress, List[Union[str, EmailAddress]]]
    date: datetime | None = None
    short_body: str | None = None
    status: Status = Status.DRAFT

    def __post_init__(self) -> None:
        """Пост-инициализация: гарантируем, что recipients - это список EmailAddress."""
        if not isinstance(self.recipients, list):
            self.recipients = [self.recipients]

        # Преобразуем все элементы списка в EmailAddress, если они строки
        normalized_recipients = []
        for r in self.recipients:
            if isinstance(r, str):
                normalized_recipients.append(EmailAddress(r))
            elif isinstance(r, EmailAddress):
                normalized_recipients.append(r)
            else:
                raise TypeError(f"Invalid recipient type: {type(r)}. Must be str or EmailAddress.")
        self.recipients = normalized_recipients

        # Убедимся, что отправитель - EmailAddress
        if isinstance(self.sender, str):
            self.sender = EmailAddress(self.sender)

    def _add_short_body(self) -> None:
        """Формирует сокращённую версию тела (первые 50 символов)."""
        if self.body and len(self.body) > 50:
            self.short_body = self.body[:50] + "..."
        else:
            self.short_body = self.body

    def prepare(self) -> None:
        """
        Подготавливает письмо к отправке:
        - Очищает тему и тело от лишних пробелов.
        - Проверяет валидность (наличие всех полей).
        - Устанавливает статус READY или INVALID.
        - Добавляет короткое тело.
        """
        # Очистка
        self.subject = self.subject.strip() if self.subject else ""
        self.body = self.body.strip() if self.body else ""

        # Валидность полей
        if (
            self.subject
            and self.body
            and self.sender
            and self.recipients
            and all(self.recipients)  # Проверяем, что все получатели не None (EmailAddress всегда валиден после создания)
        ):
            self.status = Status.READY
        else:
            self.status = Status.INVALID

        # Добавление короткого тела
        self._add_short_body()

    def __repr__(self) -> str:
        """Представление письма с маскированными адресами."""
        recipients_str = ", ".join([r.masked for r in self.recipients])
        return (
            f"Email(subject='{self.subject}', "
            f"sender={self.sender.masked}, "
            f"recipients=[{recipients_str}], "
            f"status={self.status.value})"
        )