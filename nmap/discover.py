import ipaddress
from typing import List
import concurrent.futures
from .ping import ping_host


def expand_cidr(cidr: str) -> List[str]:
    """
    แปลง CIDR (เช่น "192.168.1.0/24") เป็นรายการ IP ทั้งหมดที่ใช้งานได้ (host addresses)
    ใช้สำหรับสแกนเครือข่ายของตัวเองเท่านั้น
    """
    net = ipaddress.ip_network(cidr, strict=False)
    return [str(ip) for ip in net.hosts()]


def discover_hosts_ping(network_hosts: List[str], workers: int = 100) -> List[str]:
    """
    ค้นหาโฮสต์สดโดยการปิงรายการที่อยู่ (ซิงค์, มัลติเธรด)
    แสดงรายการโฮสต์ที่ตอบกลับ
    """
    live = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        futures = {ex.submit(ping_host, h): h for h in network_hosts}
        for fut in concurrent.futures.as_completed(futures):
            h = futures[fut]
            try:
                if fut.result():
                    live.append(h)
            except Exception:
                pass
    return live
