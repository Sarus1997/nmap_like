from datetime import datetime
from typing import Dict, Any, List, Optional

def make_scan_report(target: str, scan_type: str, ports: Dict[int, Any], banners: Optional[Dict[int, str]] = None, resolved_ips: Optional[List[str]] = None) -> Dict[str, Any]:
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
            # รวมข้อมูลเพื่อนถ้ามี
            if "peer" in val and val["peer"]:
                item["peer"] = val["peer"]
        else:
            item = {"port": port, "status": val}

        if banners and port in banners and banners[port]:
            item["banner"] = banners[port]
        report["ports"].append(item)
    return report