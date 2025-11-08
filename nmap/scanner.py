import socket
import asyncio
from typing import List, Dict, Tuple, Optional

# ---------- blocking helpers ----------
def _scan_port_blocking(host: str, port: int, timeout: float = 1.0) -> Tuple[int, str, Optional[str]]:
    """
    Blocking scan helper that supports both IPv4 and IPv6 by iterating addresses
    returned from getaddrinfo().

    Returns (port, status, peer_ip_or_None)
    status in: "open", "closed", "filtered", "error"
    """
    try:
        try:
            addrinfos = socket.getaddrinfo(host, port, 0, socket.SOCK_STREAM)
        except Exception:
            return port, "error", None

        if not addrinfos:
            return port, "error", None

        saw_closed = False
        saw_filtered = False

        for family, socktype, proto, canonname, sockaddr in addrinfos:
            s = None
            try:
                s = socket.socket(family, socktype, proto)
                s.settimeout(timeout)
                res = s.connect_ex(sockaddr)
                if res == 0:
                    try:
                        peer = s.getpeername()[0]
                    except Exception:
                        peer = None
                    try:
                        s.close()
                    except Exception:
                        pass
                    return port, "open", peer
                else:
                    saw_closed = True
                    try:
                        s.close()
                    except Exception:
                        pass
                    continue
            except socket.timeout:
                saw_filtered = True
                if s:
                    try:
                        s.close()
                    except Exception:
                        pass
                continue
            except Exception:
                if s:
                    try:
                        s.close()
                    except Exception:
                        pass
                continue

        if saw_filtered:
            return port, "filtered", None
        if saw_closed:
            return port, "closed", None
        return port, "error", None

    except Exception:
        return port, "error", None


def tcp_connect_scan(host: str, ports: List[int], timeout: float = 1.0) -> Dict[int, str]:
    """
    Simple blocking connect scan: returns map port->status (string).
    """
    results: Dict[int, str] = {}
    for port in ports:
        _, status, _ = _scan_port_blocking(host, port, timeout)
        results[port] = status
    return results


def tcp_connect_scan_detailed(host: str, ports: List[int], timeout: float = 1.0) -> Dict[int, Dict]:
    """
    Detailed blocking scan: returns map port->{"status":..., "peer": ip or None}
    """
    results: Dict[int, Dict] = {}
    for port in ports:
        _, status, peer = _scan_port_blocking(host, port, timeout)
        results[port] = {"status": status, "peer": peer}
    return results


# ---------- async scanner ----------
async def _scan_port_worker(host: str, port: int, timeout: float, sem: asyncio.Semaphore) -> Tuple[int, Dict]:
    """
    Async wrapper that runs blocking _scan_port_blocking in executor.
    Returns (port, {"status":..., "peer":...})
    """
    async with sem:
        loop = asyncio.get_event_loop()
        port_num, status, peer = await loop.run_in_executor(None, _scan_port_blocking, host, port, timeout)
        return port_num, {"status": status, "peer": peer}


async def async_tcp_scan(host: str, ports: List[int], timeout: float = 1.0, concurrency: int = 200) -> Dict[int, str]:
    """
    Async scan but returns map port->status (string) to match simpler API.
    """
    sem = asyncio.Semaphore(concurrency)
    tasks = [asyncio.create_task(_scan_port_worker(host, p, timeout, sem)) for p in ports]
    results: Dict[int, str] = {}
    for coro in asyncio.as_completed(tasks):
        port, info = await coro
        results[port] = info["status"]
    return results


async def async_tcp_scan_detailed(host: str, ports: List[int], timeout: float = 1.0, concurrency: int = 200) -> Dict[int, Dict]:
    """
    Async scan detailed: returns map port->{"status":..., "peer":...}
    """
    sem = asyncio.Semaphore(concurrency)
    tasks = [asyncio.create_task(_scan_port_worker(host, p, timeout, sem)) for p in ports]
    results: Dict[int, Dict] = {}
    for coro in asyncio.as_completed(tasks):
        port, info = await coro
        results[port] = info
    return results