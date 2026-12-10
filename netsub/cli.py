import argparse
from netsub.models import SubnetRequest, VlsmReport
from storage import load_requests_json, save_report_csv, save_report_json
from netsub.validators import ValidationError
from netsub.vlsm_engine import VlsmAllocator


def parse_inline_subnets(raw_spec: str) -> list[SubnetRequest]:
    """Convierte cadenas como 'Aulas:100,Admin:50,WAN:2' en peticiones de subred."""
    if not raw_spec.strip():
        raise ValidationError("La lista de subredes está vacía.")

    requests: list[SubnetRequest] = []
    for chunk in raw_spec.split(","):
        part = chunk.strip()
        if ":" not in part:
            raise ValidationError(f"Formato inválido en '{part}'. Usa 'Nombre:Hosts'.")
        name, hosts_str = part.split(":", 1)
        try:
            hosts_val = int(hosts_str.strip())
        except ValueError as exc:
            raise ValidationError(f"El número de hosts en '{part}' tiene que ser un entero.") from exc
        requests.append(SubnetRequest(name=name.strip(), required_hosts=hosts_val))
    return requests


def format_report(report: VlsmReport) -> str:
    lines = [
        f"Red base: {report.base_network} ({report.total_addresses} direcciones)",
    ]
    for warn in report.warnings:
        lines.append(f"[AVISO] {warn}")

    lines.append("-" * 92)
    lines.append(
        f"{'Subred':<14} | {'Req':>4} | {'Útiles':>6} | {'Bloque':<18} | "
        f"{'Rango útil':<27} | {'Broadcast':<15}"
    )
    lines.append("-" * 92)

    for s in report.allocated:
        rango = f"{s.first_host} - {s.last_host}" if s.first_host and s.last_host else "N/A"
        lines.append(
            f"{s.name:<14} | {s.required_hosts:>4} | {s.usable_hosts:>6} | "
            f"{s.network_cidr:<18} | {rango:<27} | {s.broadcast:<15}"
        )
    lines.append("-" * 92)
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="netsub",
        description="Calculadora y analizador VLSM para subredes IPv4.",
    )
    parser.add_argument("--base", help="Red base IPv4 en formato CIDR (ej. 192.168.10.0/24)")
    parser.add_argument("--subnets", help="Subredes como 'Nombre:Hosts,...' (ej. 'Aulas:100,LAN:50')")
    parser.add_argument("--input-json", help="Fichero JSON con 'base_network' y 'subnets'")
    parser.add_argument("--out-json", help="Ruta para exportar el informe en JSON")
    parser.add_argument("--out-csv", help="Ruta para exportar el informe en CSV")
    return parser


def run_cli(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        base_cidr = args.base
        requests: list[SubnetRequest] = []

        if args.input_json:
            file_base, file_reqs = load_requests_json(args.input_json)
            base_cidr = base_cidr or file_base
            requests.extend(file_reqs)

        if args.subnets:
            requests.extend(parse_inline_subnets(args.subnets))

        if not base_cidr:
            base_cidr = input("Red base CIDR (ej. 192.168.10.0/24): ").strip()

        if not requests:
            raw = input("Subredes (ej. Aulas:100,LAN:50,WAN:2): ").strip()
            requests = parse_inline_subnets(raw)

        allocator = VlsmAllocator()
        report = allocator.allocate(base_cidr, requests)
        print(format_report(report))

        if args.out_json:
            save_report_json(report, args.out_json)
            print(f"Informe guardado en JSON: {args.out_json}")

        if args.out_csv:
            save_report_csv(report, args.out_csv)
            print(f"Informe guardado en CSV: {args.out_csv}")

        return 0

    except ValidationError as exc:
        print(f"Error de validación: {exc}")
        return 1