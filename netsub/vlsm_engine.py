import ipaddress
import math
from models import AllocatedSubnet, SubnetRequest, VlsmReport
from validators import ValidationError, parse_base_network, validate_requests


def required_block_size(hosts: int) -> tuple[int, int]:
    """Devuelve (block_size, prefix_len) para dar cabida a `hosts` direcciones útiles."""
    # Se reservan dirección de red y broadcast (mínimo /30 -> 4 direcciones -> 2 hosts útiles)
    needed_total = max(4, hosts + 2)
    block_size = 1 << math.ceil(math.log2(needed_total))
    prefix_len = 32 - int(math.log2(block_size))
    if prefix_len < 0 or prefix_len > 32:
        raise ValidationError("Prefijo de subred fuera de rango.")
    return block_size, prefix_len


def has_overlap(net_a: str, net_b: str) -> bool:
    a = ipaddress.ip_network(net_a.strip(), strict=False)
    b = ipaddress.ip_network(net_b.strip(), strict=False)
    return a.overlaps(b)


class VlsmAllocator:
    """Calcula la asignación VLSM dentro de una red base IPv4."""

    def allocate(self, base_cidr: str, requests: list[SubnetRequest]) -> VlsmReport:
        base_net, is_exact = parse_base_network(base_cidr)
        valid_reqs = validate_requests(requests)

        warnings: list[str] = []
        if not is_exact:
            warnings.append(
                f"'{base_cidr.strip()}' no era dirección de red; normalizada a {base_net.with_prefixlen}."
            )

        prepared = []
        for req in valid_reqs:
            block_size, prefix_len = required_block_size(req.required_hosts)
            prepared.append((block_size, prefix_len, req))

        # Mayor bloque primero; desempate alfabético por nombre para determinismo
        prepared.sort(key=lambda item: (-item[0], item[2].name.lower()))

        cursor = int(base_net.network_address)
        base_broadcast = int(base_net.broadcast_address)
        allocated: list[AllocatedSubnet] = []

        for block_size, prefix_len, req in prepared:
            remainder = cursor % block_size
            if remainder != 0:
                cursor += block_size - remainder

            end_ip = cursor + block_size - 1
            if end_ip > base_broadcast:
                raise ValidationError(
                    f"Espacio insuficiente en {base_net.with_prefixlen} para '{req.name}' "
                    f"({req.required_hosts} hosts, /{prefix_len})."
                )

            subnet = ipaddress.IPv4Network((cursor, prefix_len), strict=True)
            usable_hosts_list = list(subnet.hosts())
            usable_count = len(usable_hosts_list)
            first_host = str(usable_hosts_list[0]) if usable_count > 0 else None
            last_host = str(usable_hosts_list[-1]) if usable_count > 0 else None
            wasted = max(0, usable_count - req.required_hosts)

            allocated.append(
                AllocatedSubnet(
                    name=req.name,
                    required_hosts=req.required_hosts,
                    network_cidr=subnet.with_prefixlen,
                    netmask=str(subnet.netmask),
                    first_host=first_host,
                    last_host=last_host,
                    broadcast=str(subnet.broadcast_address),
                    usable_hosts=usable_count,
                    wasted_ips=wasted,
                )
            )
            cursor = end_ip + 1

        return VlsmReport(
            base_network=base_net.with_prefixlen,
            total_addresses=base_net.num_addresses,
            allocated=allocated,
            warnings=warnings,
        )