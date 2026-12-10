# netsub/models.py
from dataclasses import dataclass, field


@dataclass
class SubnetRequest:
    name: str
    required_hosts: int


@dataclass
class AllocatedSubnet:
    name: str
    required_hosts: int
    network_cidr: str
    netmask: str
    first_host: str | None
    last_host: str | None
    broadcast: str
    usable_hosts: int
    wasted_ips: int


@dataclass
class VlsmReport:
    base_network: str
    total_addresses: int
    allocated: list[AllocatedSubnet] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)