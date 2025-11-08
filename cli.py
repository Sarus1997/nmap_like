import argparse
import json
import asyncio

from nmap.resolve import resolve_hosts_sync, resolve_hosts_async
from nmap.scanner import tcp_connect_scan, async_tcp_scan, tcp_connect_scan_detailed, async_tcp_scan_detailed
from nmap.banner import banner_grab
from nmap.report import make_scan_report

# Try to import colorama for robust Windows coloring; fall back to raw ANSI if not present
try:
    from colorama import init as _colorama_init, Fore, Style
    _colorama_init(autoreset=True)
    _HAS_COLORAMA = True
except Exception:
    _HAS_COLORAMA = False

# ANSI green / reset fallback
_GREEN = "\x1b[32m"
_RESET = "\x1b[0m"

def parse_ports(pstr: str):
    out = set()
    for part in pstr.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-")
            out.update(range(int(a), int(b)+1))
        else:
            if part:
                out.add(int(part))
    return sorted(out)

def main():
    parser = argparse.ArgumentParser(description="Simple Nmap-like scanner (modular). Use only on targets you are authorized to test.")
    parser.add_argument("target", help="Target host, IP, URL (or comma-separated list)")
    parser.add_argument("--ports", help="Ports (e.g. 22,80,443 or 1-1024)", default="22,80,443")
    parser.add_argument("--async", dest="use_async", action="store_true", help="Use async concurrent scan")
    parser.add_argument("--timeout", type=float, default=1.0, help="Socket timeout seconds")
    parser.add_argument("--banner", action="store_true", help="Attempt banner grabbing for open ports")
    parser.add_argument("--resolve", action="store_true", help="Resolve target hostname(s) to IPs before scanning (sync)")
    parser.add_argument("--resolve-async", action="store_true", help="Resolve target hostname(s) to IPs using async concurrency")
    parser.add_argument("--concurrency", type=int, default=200, help="Concurrency for async scans / resolves")
    args = parser.parse_args()

    targets = [t.strip() for t in args.target.split(",")]
    ports = parse_ports(args.ports)

    final_reports = []
    for t in targets:
        print(f"[+] Processing {t} ...")
        resolved = None
        if args.resolve or args.resolve_async:
            if args.resolve_async:
                try:
                    loop = asyncio.get_event_loop()
                except RuntimeError:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                resolved_map = loop.run_until_complete(resolve_hosts_async([t], concurrency=args.concurrency))
                resolved = resolved_map.get(t, [])
            else:
                resolved_map = resolve_hosts_sync([t])
                resolved = resolved_map.get(t, [])

            if resolved:
                print(f"    Resolved {t} -> {resolved}")
            else:
                print(f"    Could not resolve {t}")

        scan_target = t
        if resolved:
            scan_target = resolved[0]

        if args.use_async:
            try:
                loop = asyncio.get_event_loop()
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
            ports_res = loop.run_until_complete(async_tcp_scan_detailed(scan_target, ports, timeout=args.timeout, concurrency=args.concurrency))
        else:
            ports_res = tcp_connect_scan_detailed(scan_target, ports, timeout=args.timeout)

        banners = {}
        if args.banner:
            for p, info in list(ports_res.items()):
                st = info["status"] if isinstance(info, dict) else info
                if st == "open":
                    banners[p] = banner_grab(scan_target, p, timeout=2.0)

        report = make_scan_report(t, "async_tcp" if args.use_async else "tcp_connect", ports_res, banners, resolved_ips=resolved)
        final_reports.append(report)

        out = json.dumps(report, indent=2)
        # Always print green: prefer colorama when available
        if _HAS_COLORAMA:
            print(Fore.GREEN + out + Style.RESET_ALL)
        else:
            print(_GREEN + out + _RESET)

    # Optionally save to file:
    # with open("scan_results.json", "w") as f:
    #     json.dump(final_reports, f, indent=2)

if __name__ == "__main__":
    main()