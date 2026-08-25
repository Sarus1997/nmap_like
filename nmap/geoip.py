"""
geoip.py — ตรวจสอบตำแหน่งที่ตั้งของ IP/โดเมน (ไม่เกี่ยวข้องกับการสอดส่องผู้ใช้งาน)

ใช้บริการ IP geolocation สาธารณะ (ip-api.com) เพื่อดูว่าเซิร์ฟเวอร์ปลายทาง
ของโดเมน/เว็บไซต์ตั้งอยู่ประเทศ/เมืองใด รวมถึงข้อมูล ISP/องค์กรที่เป็นเจ้าของ IP
"""
import json
import urllib.request
import urllib.error
from typing import Any, Dict

from .resolve import resolve_host, _extract_hostname

_GEOIP_URL = "http://ip-api.com/json/{ip}?fields=status,message,country,countryCode,regionName,city,zip,lat,lon,isp,org,as,query"


def locate_ip(ip: str, timeout: float = 5.0) -> Dict[str, Any]:
    """
    ดึงข้อมูล geolocation ของ IP เดี่ยวๆ จาก ip-api.com
    คืนค่า dict เช่น {"country":..., "city":..., "isp":..., "lat":..., "lon":..., ...}
    """
    url = _GEOIP_URL.format(ip=ip)
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        return {"query": ip, "status": "error", "message": str(e)}

    if data.get("status") != "success":
        return {"query": ip, "status": "fail", "message": data.get("message", "unknown error")}

    return data


def locate_target(target: str, timeout: float = 5.0) -> Dict[str, Any]:
    """
    รับ host/URL/IP ใดก็ได้ -> resolve เป็น IP (ถ้าจำเป็น) -> geolocate
    คืนค่า dict ที่มี target เดิม, ip ที่ resolve ได้, และผลลัพธ์ geolocation
    """
    hostname = _extract_hostname(target)
    ips = resolve_host(hostname)

    if not ips:
        # อาจเป็น IP อยู่แล้ว ลอง geolocate ตรงๆ
        result = locate_ip(hostname, timeout=timeout)
        return {"target": target, "resolved_ip": hostname, "geo": result}

    ip = ips[0]
    result = locate_ip(ip, timeout=timeout)
    return {"target": target, "resolved_ip": ip, "all_ips": ips, "geo": result}
