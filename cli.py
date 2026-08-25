import argparse
import csv
import ipaddress
import json
import sys
import asyncio

from nmap.resolve import resolve_hosts_sync, resolve_hosts_async
from nmap.scanner import tcp_connect_scan, async_tcp_scan, tcp_connect_scan_detailed, async_tcp_scan_detailed
from nmap.banner import banner_grab
from nmap.report import make_scan_report, reports_to_html
from nmap.discover import discover_hosts_ping, expand_cidr
from nmap.geoip import locate_target

# ไลบรารี Colorama เพื่อการพิมพ์สีในคอนโซล (ถ้ามี)
try:
    from colorama import init as _colorama_init, Fore, Style  # type: ignore
    _colorama_init(autoreset=True)
    _HAS_COLORAMA = True
except Exception:
    _HAS_COLORAMA = False

# ANSI สีเขียว / รีเซ็ตแบบย้อนกลับ
_GREEN = "\x1b[32m"
_RESET = "\x1b[0m"


def parse_ports(pstr: str):
    """
    แปลงสตริงพอร์ต เช่น "22,80,443" หรือ "1-1024" เป็น sorted list[int]
    ตรวจสอบช่วงพอร์ตให้อยู่ใน 1-65535
    """
    out = set()
    for part in pstr.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            a, b = int(a), int(b)
            if a > b:
                a, b = b, a
            out.update(range(a, b + 1))
        else:
            out.add(int(part))

    invalid = [p for p in out if p < 1 or p > 65535]
    if invalid:
        raise argparse.ArgumentTypeError(f"Port(s) out of range (1-65535): {invalid}")

    return sorted(out)


def get_or_create_loop():
    try:
        return asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        return loop


def print_colored(text: str):
    if _HAS_COLORAMA:
        print(Fore.GREEN + text + Style.RESET_ALL)
    else:
        print(_GREEN + text + _RESET)


def cmd_discover(args):
    """
    ค้นหาอุปกรณ์ที่ออนไลน์ในเครือข่ายของตัวเอง (ping sweep บน CIDR ที่ระบุ)
    เช่น: python cli.py discover 192.168.1.0/24
    """
    try:
        hosts = expand_cidr(args.cidr)
    except ValueError as e:
        print(f"[!] Invalid network: {e}")
        sys.exit(1)

    print(f"[+] Sweeping {len(hosts)} addresses in {args.cidr} (workers={args.workers}) ...")
    live = discover_hosts_ping(hosts, workers=args.workers)
    live_sorted = sorted(live, key=lambda ip: ipaddress.ip_address(ip))

    print(f"[+] {len(live_sorted)} host(s) responded:")
    for h in live_sorted:
        print(f"    {h}")

    if args.output:
        with open(args.output, "w", newline="") as f:
            if args.output.endswith(".csv"):
                writer = csv.writer(f)
                writer.writerow(["ip"])
                for h in live_sorted:
                    writer.writerow([h])
            else:
                json.dump({"network": args.cidr, "live_hosts": live_sorted}, f, indent=2)
        print(f"[+] Saved discovery results to {args.output}")


def cmd_locate(args):
    """
    ตรวจสอบตำแหน่งที่ตั้ง (ประเทศ/เมือง/ISP) ของโดเมนหรือ IP
    เช่น: python cli.py locate example.com
    """
    result = locate_target(args.target, timeout=args.timeout)
    print(json.dumps(result, indent=2, ensure_ascii=False))

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"[+] Saved location info to {args.output}")


def cmd_scan(args):
    targets = [t.strip() for t in args.target.split(",") if t.strip()]
    if not targets:
        print("[!] No valid targets provided.")
        sys.exit(1)

    try:
        ports = parse_ports(args.ports)
    except (ValueError, argparse.ArgumentTypeError) as e:
        print(f"[!] Invalid --ports value: {e}")
        sys.exit(1)

    if not ports:
        print("[!] No ports parsed from --ports.")
        sys.exit(1)

    final_reports = []
    loop = get_or_create_loop()

    for t in targets:
        print(f"[+] Processing {t} ...")
        resolved = None
        if args.resolve or args.resolve_async:
            if args.resolve_async:
                resolved_map = loop.run_until_complete(resolve_hosts_async([t], concurrency=args.concurrency))
                resolved = resolved_map.get(t, [])
            else:
                resolved_map = resolve_hosts_sync([t])
                resolved = resolved_map.get(t, [])

            if resolved:
                print(f"    Resolved {t} -> {resolved}")
            else:
                print(f"    Could not resolve {t}")

        scan_target = resolved[0] if resolved else t

        # รันการสแกนพอร์ตแบบ Concurrency เสมอเพื่อความเร็ว
        ports_res = loop.run_until_complete(
            async_tcp_scan_detailed(scan_target, ports, timeout=args.timeout, concurrency=args.concurrency)
        )

        banners = {}
        if args.banner:
            # หาพอร์ตที่สถานะ open
            open_ports = [
                p for p, info in ports_res.items()
                if (info["status"] if isinstance(info, dict) else info) == "open"
            ]

            # ดึง Banner แบบ Asynchronous พร้อมกัน
            async def grab_all_banners():
                async def _grab(p):
                    res = await loop.run_in_executor(None, banner_grab, scan_target, p, 2.0)
                    return p, res

                tasks = [_grab(p) for p in open_ports]
                results = await asyncio.gather(*tasks)
                return dict(results)

            if open_ports:
                banners = loop.run_until_complete(grab_all_banners())

        report = make_scan_report(
            t,
            "async_tcp" if args.use_async else "tcp_connect",
            ports_res,
            banners,
            resolved_ips=resolved,
        )
        final_reports.append(report)

        out = json.dumps(report, indent=2)
        print_colored(out)

    # บันทึกผลลัพธ์ลงไฟล์ (ถ้าระบุ --output)
    if args.output:
        if args.output.endswith(".csv"):
            with open(args.output, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["target", "scan_type", "timestamp", "port", "status", "peer", "banner"])
                for rep in final_reports:
                    for item in rep["ports"]:
                        writer.writerow([
                            rep["target"],
                            rep["scan_type"],
                            rep["timestamp"],
                            item["port"],
                            item["status"],
                            item.get("peer", ""),
                            item.get("banner", "").replace("\n", " ") if item.get("banner") else "",
                        ])
        elif args.output.endswith(".html"):
            with open(args.output, "w") as f:
                f.write(reports_to_html(final_reports))
        else:
            with open(args.output, "w") as f:
                json.dump(final_reports, f, indent=2)
        print(f"[+] Saved scan results to {args.output}")


def build_parser():
    parser = argparse.ArgumentParser(
        description="Simple Nmap-like scanner (modular). Use only on targets you are authorized to test."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    scan_p = sub.add_parser("scan", help="Scan one or more targets for open TCP ports")
    scan_p.add_argument("target", help="Target host, IP, URL (or comma-separated list)")
    scan_p.add_argument("--ports", help="Ports (e.g. 22,80,443 or 1-1024)", default="22,80,443")
    scan_p.add_argument("--async", dest="use_async", action="store_true", help="Use async concurrent scan")
    scan_p.add_argument("--timeout", type=float, default=1.0, help="Socket timeout seconds")
    scan_p.add_argument("--banner", action="store_true", help="Attempt banner grabbing for open ports")
    scan_p.add_argument("--resolve", action="store_true", help="Resolve target hostname(s) to IPs before scanning (sync)")
    scan_p.add_argument("--resolve-async", action="store_true", help="Resolve target hostname(s) to IPs using async concurrency")
    scan_p.add_argument("--concurrency", type=int, default=200, help="Concurrency for async scans / resolves")
    scan_p.add_argument("--output", "-o", help="Save results to file (.json, .csv, or .html)")
    scan_p.set_defaults(func=cmd_scan)

    disc_p = sub.add_parser("discover", help="Find live hosts on your own LAN via ping sweep")
    disc_p.add_argument("cidr", help="Network in CIDR form, e.g. 192.168.1.0/24")
    disc_p.add_argument("--workers", type=int, default=100, help="Number of concurrent ping workers")
    disc_p.add_argument("--output", "-o", help="Save results to file (.json or .csv)")
    disc_p.set_defaults(func=cmd_discover)

    loc_p = sub.add_parser("locate", help="Look up geolocation (country/city/ISP) of a domain or IP")
    loc_p.add_argument("target", help="Domain, URL, or IP address to locate")
    loc_p.add_argument("--timeout", type=float, default=5.0, help="HTTP request timeout seconds")
    loc_p.add_argument("--output", "-o", help="Save result to a JSON file")
    loc_p.set_defaults(func=cmd_locate)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()