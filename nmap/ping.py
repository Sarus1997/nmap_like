import subprocess
import sys


def ping_host(host: str, count: int = 1, timeout_sec: int = 1) -> bool:
    """
      ping โฮสต์โดยใช้คำสั่ง ping ของระบบ (ข้ามแพลตฟอร์ม)
      คืนค่า True ถ้าโฮสต์ตอบกลับ
    """
    if sys.platform.startswith("win"):
        cmd = ["ping", "-n", str(count), "-w", str(timeout_sec * 1000), host]
    else:
        cmd = ["ping", "-c", str(count), "-W", str(timeout_sec), host]
    try:
        res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return res.returncode == 0
    except Exception:
        return False
