#!/usr/bin/env python3
"""Демонстрация работы системы отправки email."""

from email_service import Email, EmailAddress, EmailService, LoggingEmailService, Status


def main() -> None:
    """Основная функция для демонстрации."""
    print("=" * 50)
    print("Демонстрация работы Email Service")
    print("=" * 50)

    # 1. Создаем адреса
    print("\n1. Создание адресов:")
    sender = EmailAddress("  USER@EXAMPLE.COM  ")
    recipient1 = EmailAddress("john.doe@gmail.com")
    recipient2 = EmailAddress("jane.smith@yandex.ru")
    print(f"   Отправитель (оригинал): {sender!r}")
    print(f"   Отправитель (нормализ.): {sender}")
    print(f"   Отправитель (маскирован): {sender.masked}")
    print(f"   Получатель 1: {recipient1}")
    print(f"   Получатель 2: {recipient2}")

    # 2. Попытка создать невалидный адрес
    print("\n2. Попытка создать невалидный адрес:")
    try:
        bad_address = EmailAddress("invalid-address")
    except ValueError as e:
        print(f"   Ошибка: {e}")

    # 3. Создаем письмо (в статусе DRAFT)
    print("\n3. Создание письма (черновик):")
    original_email = Email(
        subject="  Важное собрание  ",
        body="   Напоминаем, что завтра в 10:00 состоится важное собрание. Явка обязательна.   ",
        sender=sender,
        recipients=[recipient1, recipient2],
    )
    print(f"   Письмо до подготовки: {original_email!r}")
    print(f"   Статус: {original_email.status}")

    # 4. Подготавливаем письмо
    print("\n4. Подготовка письма:")
    original_email.prepare()
    print(f"   Письмо после подготовки: {original_email!r}")
    print(f"   Статус: {original_email.status}")
    print(f"   Короткое тело: '{original_email.short_body}'")

    # 5. Отправляем через обычный сервис
    print("\n5. Отправка через EmailService:")
    service = EmailService()
    sent_emails = service.send_email(original_email)

    print(f"   Было отправлено писем: {len(sent_emails)}")
    for i, sent in enumerate(sent_emails, 1):
        print(f"   Письмо {i}: {sent!r}, дата: {sent.date}")

    # 6. Проверяем, что исходное письмо не изменилось
    print("\n6. Проверка неизменности оригинала:")
    print(f"   Оригинал: {original_email!r}, статус: {original_email.status}")
    print(f"   Дата оригинала: {original_email.date}")

    # 7. Отправка письма в невалидном статусе (например, не готово)
    print("\n7. Отправка письма со статусом DRAFT (должно стать FAILED):")
    draft_email = Email(
        subject="Черновик",
        body="",
        sender=sender,
        recipients=recipient1,
    )
    draft_email.prepare()  # Станет INVALID, т.к. тело пустое
    print(f"   Письмо до отправки: {draft_email!r}")
    failed_emails = service.send_email(draft_email)
    for failed in failed_emails:
        print(f"   Результат отправки: {failed!r}")

    # 8. Отправка через логирующий сервис
    print("\n8. Отправка через LoggingEmailService (лог в файл send.log):")
    logging_service = LoggingEmailService()
    # Создадим новое валидное письмо для отправки
    new_email = Email(
        subject="Тест логирования",
        body="Это сообщение будет записано в лог.",
        sender=sender,
        recipients=recipient1,
    )
    new_email.prepare()
    logging_service.send_email(new_email)
    print("   Проверьте файл send.log в корне проекта.")


if __name__ == "__main__":
    main()