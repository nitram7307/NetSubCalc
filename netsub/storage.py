import csv
import json
from pathlib import Path
from models import AllocatedSubnet, SubnetRequest, VlsmReport
from validators import ValidationError


def load_requests_json(file_path: str | Path) -> tuple[str | None, list[SubnetRequest]]:
    path = Path(file_path)
    if not path.is_file():
        raise ValidationError(f"No se ha encontrado el fichero: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValidationError(f"Error al leer el fichero JSON '{path}': {exc}") from exc

    if not isinstance(data, dict) or "subnets" not in data:
        raise ValidationError("El JSON debe ser un objeto con la clave 'subnets'.")

    base_network = data.get("base_network")
    raw_subnets = data["subnets"]
    if not isinstance(raw_subnets, list):
        raise ValidationError("'subnets' debe ser una lista.")

    requests: list[SubnetRequest] = []
    for item in raw_subnets:
        if not isinstance(item, dict) or "name" not in item or "hosts" not in item:
            raise ValidationError("Cada elemento de 'subnets' requiere 'name' y 'hosts'.")
        requests.append(SubnetRequest(name=str(item["name"]), required_hosts=item["hosts"]))

    return base_network, requests


def save_report_json(report: VlsmReport, file_path: str | Path) -> None:
    path = Path(file_path)
    payload = {
        "base_network": report.base_network,
        "total_addresses": report.total_addresses,
        "warnings": report.warnings,
        "subnets": [
            {
                "name": s.name,
                "required_hosts": s.required_hosts,
                "network_cidr": s.network_cidr,
                "netmask": s.netmask,
                "first_host": s.first_host,
                "last_host": s.last_host,
                "broadcast": s.broadcast,
                "usable_hosts": s.usable_hosts,
                "wasted_ips": s.wasted_ips,
            }
            for s in report.allocated
        ],
    }
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    except OSError as exc:
        raise ValidationError(f"No se pudo guardar el JSON '{path}': {exc}") from exc


def save_report_csv(report: VlsmReport, file_path: str | Path) -> None:
    path = Path(file_path)
    fieldnames = [
        "name",
        "required_hosts",
        "network_cidr",
        "netmask",
        "first_host",
        "last_host",
        "broadcast",
        "usable_hosts",
        "wasted_ips",
    ]
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for s in report.allocated:
                writer.writerow(
                    {
                        "name": s.name,
                        "required_hosts": s.required_hosts,
                        "network_cidr": s.network_cidr,
                        "netmask": s.netmask,
                        "first_host": s.first_host or "",
                        "last_host": s.last_host or "",
                        "broadcast": s.broadcast,
                        "usable_hosts": s.usable_hosts,
                        "wasted_ips": s.wasted_ips,
                    }
                )
    except OSError as exc:
        raise ValidationError(f"No se pudo guardar el CSV '{path}': {exc}") from exc