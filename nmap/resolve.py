import socket
from typing import List, Dict
from urllib.parse import urlparse
import asyncio


def _extract_hostname(target: str) -> str:
    if "://" in target:
        try:
            parsed = urlparse(target)
            return parsed.hostname or target
        except Exception:
            return target
    return target


def resolve_host(hostname: str, family: int = socket.AF_UNSPEC) -> List[str]:
    """
    การบล็อคการแก้ไขชื่อโฮสต์ -> รายการ IP (A/AAAA)
    """
    out = []
    try:
        infos = socket.getaddrinfo(hostname, None, family, socket.SOCK_STREAM)
        for info in infos:
            addr = info[4][0]
            if addr not in out:
                out.append(addr)
    except Exception:
        pass
    return out


async def resolve_host_async(hostname: str, family: int = socket.AF_UNSPEC, loop: asyncio.AbstractEventLoop = None) -> List[str]:
    if loop is None:
        loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, resolve_host, hostname, family)


def resolve_hosts_sync(hosts: List[str]) -> Dict[str, List[str]]:
    out = {}
    for h in hosts:
        hn = _extract_hostname(h)
        out[h] = resolve_host(hn)
    return out


async def resolve_hosts_async(hosts: List[str], concurrency: int = 100) -> Dict[str, List[str]]:
    sem = asyncio.Semaphore(concurrency)
    results = {}

    async def _worker(h: str):
        async with sem:
            hn = _extract_hostname(h)
            ips = await resolve_host_async(hn)
            results[h] = ips

    tasks = [asyncio.create_task(_worker(h)) for h in hosts]
    await asyncio.gather(*tasks)
    return results
