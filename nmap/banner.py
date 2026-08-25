import socket
import ssl
from typing import Optional, Dict, Any

# ลองนำเข้าการเข้ารหัสเพื่อการแยกวิเคราะห์ใบรับรองที่ดีขึ้น แต่เป็นทางเลือก
try:
    from cryptography import x509 # type: ignore
    from cryptography.hazmat.backends import default_backend # type: ignore
    _HAS_CRYPTO = True
except Exception:
    _HAS_CRYPTO = False


def _recv_all(sock: socket.socket, bufsize: int = 4096, timeout: float = 2.0) -> bytes:
    """
    อ่านข้อมูลจาก socket หนึ่งครั้ง (สูงสุด bufsize ไบต์) แบบมี timeout
    เพื่อป้องกันการค้างของโปรแกรมหากปลายทางไม่ตอบสนอง
    """
    try:
        sock.settimeout(timeout)
        return sock.recv(bufsize)
    except Exception:
        return b""


def _parse_cert_der(der_bytes: bytes) -> Dict[str, Any]:
    """
    หากมีไลบรารี cryptography ให้แยกไบต์ DER ไปยังพจนานุกรมของฟิลด์ที่มีประโยชน์
    มิฉะนั้น ให้ส่งคืนข้อมูลขั้นต่ำ (สตริง PEM)
    """
    out: Dict[str, Any] = {}
    if not der_bytes:
        return out
    if _HAS_CRYPTO:
        try:
            cert = x509.load_der_x509_certificate(der_bytes, default_backend())
            try:
                out["subject"] = cert.subject.rfc4514_string()
            except Exception:
                pass
            try:
                out["issuer"] = cert.issuer.rfc4514_string()
            except Exception:
                pass
            try:
                out["not_before"] = cert.not_valid_before.isoformat()
                out["not_after"] = cert.not_valid_after.isoformat()
            except Exception:
                pass
            try:
                ext = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName)
                out["san"] = ext.value.get_values_for_type(x509.DNSName)
            except Exception:
                pass
        except Exception:
            pass
    else:
        try:
            pem = ssl.DER_cert_to_PEM_cert(der_bytes)
            out["pem"] = pem
        except Exception:
            pass
    return out


def banner_grab(host: str, port: int, timeout: float = 2.0) -> str:
    """
      ลองอ่านแบนเนอร์:
      - สำหรับพอร์ต TLS ทั่วไป (443, 8443) ให้ดำเนินการ TLS handshake, ดึงใบรับรอง, ตรวจสอบ HTTP ผ่าน TLS
      - สำหรับพอร์ตอื่นๆ ให้ลองส่งคำขอ HEAD แบบง่ายสำหรับบริการที่คล้ายกับ HTTP
      ส่งคืนสตริง (สรุปใบรับรอง + ส่วนหัว HTTP) หรือสตริงว่าง
    """
    tls_ports = {443, 8443}
    http_probe = b"HEAD / HTTP/1.0\r\nHost: %b\r\n\r\n"

    try:
        if port in tls_ports:
            raw = socket.create_connection((host, port), timeout=timeout)
            try:
                context = ssl.create_default_context()
                # ไม่ตรวจสอบใบรับรอง เพื่อให้ยังคว้าข้อมูลใบรับรองได้แม้ไม่น่าเชื่อถือ
                context.check_hostname = False
                context.verify_mode = ssl.CERT_NONE
                ssock = context.wrap_socket(raw, server_hostname=host)
                cert_info = {}
                try:
                    der = ssock.getpeercert(binary_form=True)
                    cert_info = _parse_cert_der(der)
                except Exception:
                    cert_info = {}

                # ลองใช้ HTTP probe ผ่าน TLS
                try:
                    probe = http_probe % host.encode()
                    ssock.sendall(probe)
                except Exception:
                    pass
                data = _recv_all(ssock, bufsize=4096, timeout=timeout)
                try:
                    ssock.close()
                except Exception:
                    pass

                parts = []
                if cert_info:
                    parts.append("CERT: " + str(cert_info))
                if data:
                    try:
                        parts.append(data.decode(errors="ignore"))
                    except Exception:
                        pass
                return "\n".join(parts).strip()
            except Exception:
                try:
                    raw.close()
                except Exception:
                    pass
                return ""
        else:
            s = socket.create_connection((host, port), timeout=timeout)
            try:
                s.settimeout(timeout)
                try:
                    s.sendall(http_probe % host.encode())
                except Exception:
                    pass
                data = _recv_all(s, bufsize=4096, timeout=timeout)
                try:
                    s.close()
                except Exception:
                    pass
                if data:
                    return data.decode(errors="ignore").strip()
                return ""
            except Exception:
                try:
                    s.close()
                except Exception:
                    pass
                return ""
    except Exception:
        return ""
