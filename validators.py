import ipaddress
from models import SubnetRequest


class ValidationError(ValueError):
    """Error controlado de validación de datos de entrada."""


def parse_base_network(cidr_text: str) -> tuple[ipaddress.IPv4Network, bool]:
    """Devuelve (red_normalizada, era_red_exacta)."""
    if not isinstance(cidr_text, str) or not cidr_text.strip():
        raise ValidationError("La red CIDR no puede estar vacía.")

    cleaned = cidr_text.strip()
    try:
        normalized = ipaddress.ip_network(cleaned, strict=False)
    except ValueError as exc:
        raise ValidationError(f"Dirección CIDR IPv4 no válida: '{cidr_text}'.") from exc

    if not isinstance(normalized, ipaddress.IPv4Network):
        raise ValidationError("Solo se admiten redes IPv4 en esta versión.")

    try:
        ipaddress.ip_network(cleaned, strict=True)
        exact = True
    except ValueError:
        exact = False

    return normalized, exact


def validate_host_count(hosts: object) -> int:
    if isinstance(hosts, bool) or not isinstance(hosts, int) or hosts < 1:
        raise ValidationError(
            f"El número de hosts debe ser un entero positivo (>= 1), recibido: {hosts!r}."
        )
    return hosts


def validate_requests(requests: list[SubnetRequest]) -> list[SubnetRequest]:
    if not requests:
        raise ValidationError("Debe indicarse al menos una subred solicitada.")

    cleaned_list: list[SubnetRequest] = []
    seen_names: set[str] = set()

    for req in requests:
        name = req.name.strip() if isinstance(req.name, str) else ""
        if not name:
            raise ValidationError("El nombre de la subred no puede estar vacío.")
        if name in seen_names:
            raise ValidationError(f"Nombre de subred duplicado: '{name}'.")
        seen_names.add(name)

        hosts = validate_host_count(req.required_hosts)
        cleaned_list.append(SubnetRequest(name=name, required_hosts=hosts))

    return cleaned_list