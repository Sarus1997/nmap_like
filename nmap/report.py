from datetime import datetime
from html import escape
from typing import Dict, Any, List, Optional


def make_scan_report(
    target: str,
    scan_type: str,
    ports: Dict[int, Any],
    banners: Optional[Dict[int, str]] = None,
    resolved_ips: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
      สร้างรายงานแบบ JSON-serializable
      พอร์ตสามารถเป็นดังนี้:
      - Dict[int, str] -> การแมปพอร์ตแบบง่าย -> สถานะ
      - Dict[int, Dict] -> การแมปพอร์ตแบบละเอียด -> {"status":..., ...}
    """
    report = {
        "target": target,
        "scan_type": scan_type,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "ports": [],
    }
    if resolved_ips is not None:
        report["resolved_ips"] = resolved_ips

    for port in sorted(ports.keys()):
        val = ports[port]
        if isinstance(val, dict):
            item = {"port": port, "status": val.get("status", "unknown")}
            if "peer" in val and val["peer"]:
                item["peer"] = val["peer"]
        else:
            item = {"port": port, "status": val}

        if banners and port in banners and banners[port]:
            item["banner"] = banners[port]
        report["ports"].append(item)
    return report


_STATUS_COLORS = {
    "open": "#1a7f37",
    "closed": "#a3a3a3",
    "filtered": "#b45309",
    "error": "#b91c1c",
}


def reports_to_html(reports: List[Dict[str, Any]]) -> str:
    """
    แปลงลิสต์ของรายงานการสแกน (จาก make_scan_report) เป็นหน้า HTML สรุปผลอ่านง่าย
    """
    rows_html = []
    for rep in reports:
        target = escape(str(rep.get("target", "")))
        scan_type = escape(str(rep.get("scan_type", "")))
        timestamp = escape(str(rep.get("timestamp", "")))
        resolved = ", ".join(rep.get("resolved_ips") or []) or "-"

        port_rows = []
        for item in rep.get("ports", []):
            status = item.get("status", "unknown")
            color = _STATUS_COLORS.get(status, "#374151")
            banner = escape(item.get("banner", "") or "").replace("\n", "<br/>")
            peer = escape(item.get("peer", "") or "-")
            port_rows.append(
                f"<tr>"
                f"<td>{item.get('port')}</td>"
                f"<td style='color:{color};font-weight:600'>{escape(status)}</td>"
                f"<td>{peer}</td>"
                f"<td style='font-family:monospace;font-size:12px'>{banner}</td>"
                f"</tr>"
            )

        rows_html.append(
            f"""
            <section class="target-block">
              <h2>{target}</h2>
              <p><strong>Scan type:</strong> {scan_type} &nbsp;|&nbsp;
                 <strong>Time:</strong> {timestamp} &nbsp;|&nbsp;
                 <strong>Resolved IPs:</strong> {escape(resolved)}</p>
              <table>
                <thead>
                  <tr><th>Port</th><th>Status</th><th>Peer</th><th>Banner</th></tr>
                </thead>
                <tbody>
                  {''.join(port_rows) if port_rows else '<tr><td colspan="4">No ports scanned</td></tr>'}
                </tbody>
              </table>
            </section>
            """
        )

    generated = datetime.utcnow().isoformat() + "Z"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Scan Report</title>
<style>
  body {{ font-family: -apple-system, Segoe UI, Roboto, sans-serif; margin: 2rem; color: #111827; background: #f9fafb; }}
  h1 {{ margin-bottom: 0.2rem; }}
  .meta {{ color: #6b7280; margin-bottom: 1.5rem; }}
  .target-block {{ background: #fff; border: 1px solid #e5e7eb; border-radius: 8px; padding: 1rem 1.25rem; margin-bottom: 1.25rem; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 0.5rem; }}
  th, td {{ text-align: left; padding: 6px 10px; border-bottom: 1px solid #f0f0f0; font-size: 14px; }}
  th {{ background: #f3f4f6; }}
</style>
</head>
<body>
  <h1>Network Scan Report</h1>
  <p class="meta">Generated: {generated}</p>
  {''.join(rows_html)}
</body>
</html>
"""
