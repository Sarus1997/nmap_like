# nmap_like

เครื่องมือคล้าย Nmap แบบเรียบง่าย (Python) — สำรวจโฮสต์ `(ping)`, สแกนพอร์ตแบบ TCP connect `(sync & async)`, ดึงแบนเนอร์ `(HTTP & TLS)`, ตรวจสอบ `DNS`, และส่งผลเป็น `JSON`  
ออกแบบเพื่อการเรียนรู้และการทดสอบที่ได้รับอนุญาต **เท่านั้น** — ใช้งานกับโฮสต์/เครือข่ายที่คุณเป็นเจ้าของหรือมีสิทธิ์ชัดเจนเท่านั้น

---

## ฟีเจอร์ (Features)

- ค้นหาโฮสต์โดยใช้ `ping` (Ping-based host discovery)
- สแกนพอร์ตแบบ `TCP connect` (ไม่ใช้ raw sockets / ไม่มี SYN scan)
- สแกนพร้อมกันแบบอะซิงโครนัส `(async)` โดยกำหนดความพร้อมในการทำงานพร้อมกันได้
- ดึงแบนเนอร์สำหรับ `HTTP` และ `HTTPS` (รวม TLS handshake และการ parse ใบรับรองเมื่อเป็นไปได้)
- การแปลงชื่อเป็น `IP` (DNS A/AAAA) แบบ `sync` และ `async`
- รองรับ `IPv4` และ `IPv6`
- รายงานเป็น `JSON` พร้อม `timestamp`, `resolved IPs`, `peer IPs` และ `banners`
- แสดงผล `JSON` เป็นสีเขียว `(hacker style)` อัตโนมัติใน `CLI`
- โครงสร้างโค้ดแบบโมดูลาร์เพื่อให้ง่ายต่อการนำกลับไปใช้ต่อ

---

## โครงสร้างโปรเจกต์

```
nmap_like/
├─ .venv/
├─ cli.py
└─ nmap/
   ├─ __init__.py
   ├─ ping.py
   ├─ resolve.py
   ├─ banner.py
   ├─ scanner.py
   ├─ discover.py
   └─ report.py

```

---

## ความต้องการ (Requirements)

  - **Python 3.8+** (ทดสอบกับ 3.10, 3.11, 3.13)
  - โค้ดส่วนหลักใช้เพียงไลบรารีมาตรฐานของ Python — โดยพื้นฐาน **ไม่ต้องติดตั้งแพ็กเกจเพิ่ม**

  **ตัวเลือกเสริม (Optional)**:
  - `colorama` — ช่วยการใส่สีในเทอร์มินัลบน Windows ให้เสถียร (แนะนำ)
  
    ```powershell
    pip install colorama

    ```


---

## เริ่มต้นอย่างรวดเร็ว (Windows, PowerShell)

1. สร้างโฟลเดอร์โปรเจกต์และ virtual environment:
```powershell
mkdir C:\code\nmap_like
cd C:\code\nmap_like

# สร้าง venv โดยใช้ Python ที่อยู่ใน PATH
python -m venv .venv

# เปิดใช้งาน venv (PowerShell)
.\.venv\Scripts\Activate.ps1

# (ไม่มีแพ็กเกจจำเป็น) แต่ถ้าต้องการติดตั้ง requirements:
pip install -r requirements.txt
```

2. วางโฟลเดอร์ `nmap/` และไฟล์ `cli.py` ไว้ที่ root ของโปรเจกต์ (ใช้ไฟล์ที่จัดเตรียมให้)

3. (ถ้าต้องการ) ติดตั้งส่วนเสริม:
```powershell
(.venv) pip install colorama cryptography
```

4. ตัวอย่างการรัน:
```powershell
# สแกนแบบ sync ของ IP (ตัวอย่าง)
python cli.py 127.0.0.1 --ports 22,80,443 --banner

# resolve แบบ async + สแกนแบบ async (หลายโฮสต์)
python cli.py example.com,github.com --resolve-async --async --ports 80,443 --concurrency 100 --timeout 2.5 --banner

# สแกน IP แบบ IPv6 literal
python cli.py "2404:6800:4003:c06::65" --ports 80,443 --timeout 4.0 --banner
```

CLI จะแสดงผลเป็น JSON (สีเขียว) โดยมี `resolved_ips` (หากใช้ `--resolve`), `peer IP` ของการเชื่อมต่อ และ `banner` สำหรับพอร์ตที่เปิด (รวม HTTP headers และข้อมูลใบรับรอง TLS เมื่อเป็นไปได้)

## ปัญหาที่อาจเจอ & วิธีแก้
- PowerShell ขึ้นข้อความเกี่ยวกับ ExecutionPolicy เมื่อ activate — เราใช้ Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process Force ชั่วคราว (คุณทำแล้ว)
- ถ้า script ติด firewall หรือ timeout บน Windows: เพิ่ม --timeout (เช่น --timeout 3.0) และลด --concurrency (เช่น 50 หรือ 20)
- ถ้า DNS ไม่ resolve ลอง ping ชื่อโดเมนจาก PowerShell เพื่อเช็ค:

```powershell
    nslookup example.com
    ping example.com
```

## หยุด/ออกจาก venv

```powershell
deactivate
```

---

## ตัวอย่างการใช้งาน

### สแกน localhost
```powershell
python cli.py 127.0.0.1 --ports 1-1024 --timeout 2.0 --concurrency 100 --banner
```

### Resolve and scan host
```powershell
python cli.py example.com --resolve --ports 80,443 --banner --timeout 3.0
```

### Scan multiple IPs
```powershell
python cli.py 142.250.4.102,142.250.4.101 --ports 80,443 --timeout 3.0 --concurrency 50 --banner
```

---

## Output (JSON fields)

A typical report entry:
```json
{
  "target": "example.com",
  "scan_type": "tcp_connect",
  "timestamp": "2025-11-08T08:11:41.731786Z",
  "resolved_ips": ["93.184.216.34"],
  "ports": [
    {
      "port": 80,
      "status": "open",
      "peer": "93.184.216.34",
      "banner": "HTTP/1.0 200 OK\r\n..."
    },
    {
      "port": 443,
      "status": "open",
      "peer": "93.184.216.34",
      "banner": "CERT: {...}\nHTTP/1.0 301 Moved Permanently\r\n..."
    }
  ]
}
```

หากติดตั้ง `cryptography` ข้อมูลใบรับรอง TLS ใน `banner` จะถูกพยายามแปลงเป็นฟิลด์โครงสร้าง เช่น `subject`, `issuer`, `san`, `not_before`, not_after เมื่อเป็นไปได้

---

## ข้อควรระวังด้านกฎหมาย & ความปลอดภัย (READ THIS)

** ห้าม ** สแกนระบบหรือเครือข่ายที่คุณไม่ได้เป็นเจ้าของหรือไม่ได้รับอนุญาตอย่างชัดเจน การสแกนอาจ:

- ฝ่าฝืนนโยบายการให้บริการ,
- ทำให้ ISP ของคุณได้รับรายงานการละเมิด,
- กระตุ้นระบบตรวจจับการบุกรุก (IDS),
- หรือละเมิดกฎหมายในบางเขตอำนาจศาล
ใช้โปรเจกต์นี้ เฉพาะ เพื่อการเรียนรู้, ทดสอบในแลปภายใน, การค้นหาในเครือข่ายภายในองค์กร, หรืองานทดสอบความปลอดภัยที่ได้รับอนุญาตเท่านั้น

---

## ขยายโปรเจกต์ (Extending the project)

แนวทางพัฒนาเพิ่มเติม:

- เพิ่มออปชัน `--delay` / `--max-rate` เพื่อควบคุมอัตราการสแกน
- เพิ่ม helper สำหรับ deploy ระยะไกล (ssh / scp) เพื่อรันสแกนจากภูมิภาคอื่น (เมื่อได้รับอนุญาต)
- ผนวก Shodan/Censys API แทนการสแกนแบบรุก เพื่อลดความเสี่ยงทางกฎหมาย
- เพิ่มการส่งออกเป็น CSV, ปรับ JSON schema ให้ละเอียดขึ้น (แยกฟิลด์ `cert`), หรือติดตั้งเว็บ UI แบบง่าย ๆ

---

## License

โปรเจกต์นี้ใช้งานภายใต้ MIT License — ดูไฟล์ `LICENSE` สำหรับรายละเอียด

