class EmailAddress:
    def __init__(self, address: str):
        self._address = self._normalize_address(address)
        if not self._check_correct_email(self._address):
            raise ValueError(f"Invalid email: {address}")

    def _normalize_address(self, address: str) -> str:
        return address.lower().strip()

    def _check_correct_email(self, address: str) -> bool:
        if not address or '@' not in address:
            return False
        local, domain = address.rsplit('@', 1)
        if not local or not domain:
            return False
        return any(domain.endswith(f".{tld}") for tld in ['com', 'ru', 'net'])

    @property
    def address(self) -> str:
        return self._address

    @property
    def masked(self) -> str:
        local, domain = self._address.split('@', 1)
        if len(local) < 2:
            masked_local = local[0] + "***" if local else "***"
        else:
            masked_local = local[:2] + "***"
        return f"{masked_local}@{domain}"