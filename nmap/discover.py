from typing import List
import concurrent.futures
from .ping import ping_host

def discover_hosts_ping(network_hosts: List[str], workers: int = 100) -> List[str]:
    """
    Discover live hosts by pinging a list of addresses (sync, multi-thread).
    Returns list of hosts that replied.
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