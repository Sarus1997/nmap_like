<div align="center">

# 🛰️ nmap_like

**เครื่องมือคล้าย Nmap แบบเรียบง่าย เขียนด้วย Python ล้วน**

สำรวจโฮสต์ • สแกนพอร์ต • ดึงแบนเนอร์ • ตรวจ DNS • ระบุตำแหน่ง IP • ส่งออกรายงาน

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](#-license)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-informational)]()
[![Purpose](https://img.shields.io/badge/Purpose-Education%20%26%20Authorized%20Testing-critical)]()

</div>

> [!IMPORTANT]
> ออกแบบมาเพื่อ **การเรียนรู้และการทดสอบที่ได้รับอนุญาตเท่านั้น** ใช้งานกับโฮสต์/เครือข่ายที่คุณเป็นเจ้าของหรือมีสิทธิ์ชัดเจนเท่านั้น อ่านหัวข้อ [ข้อควรระวังด้านกฎหมาย & ความปลอดภัย](#️-ข้อควรระวังด้านกฎหมาย--ความปลอดภัย) ก่อนใช้งาน

---

## 📑 สารบัญ

- [ฟีเจอร์](#-ฟีเจอร์-features)
- [โครงสร้างโปรเจกต์](#-โครงสร้างโปรเจกต์)
- [ความต้องการ](#-ความต้องการ-requirements)
- [เริ่มต้นอย่างรวดเร็ว](#-เริ่มต้นอย่างรวดเร็ว-windows-powershell)
- [คำสั่งที่มี](#-คำสั่งที่มี-subcommands)
- [ตัวอย่างผลลัพธ์ (JSON)](#-output-json-fields)
- [ปัญหาที่อาจเจอ & วิธีแก้](#-ปัญหาที่อาจเจอ--วิธีแก้)
- [ข้อควรระวังด้านกฎหมาย & ความปลอดภัย](#️-ข้อควรระวังด้านกฎหมาย--ความปลอดภัย)
- [ขยายโปรเจกต์](#-ขยายโปรเจกต์-extending-the-project)
- [License](#-license)

---

## ✨ ฟีเจอร์ (Features)

| คำสั่ง | คำอธิบาย |
| --- | --- |
| 🔎 `scan` | สแกนพอร์ตแบบ TCP connect (sync หรือ async) พร้อม banner grabbing และ DNS resolve |
| 📡 `discover` | ค้นหาอุปกรณ์ที่ออนไลน์ในเครือข่ายของคุณเองด้วย ping sweep บน CIDR (เช่น `192.168.1.0/24`) |
| 🌍 `locate` | ตรวจสอบตำแหน่งที่ตั้ง (ประเทศ/เมือง/ISP) ของโดเมนหรือ IP ผ่าน IP geolocation API สาธารณะ |

**ความสามารถอื่น ๆ:**

- 🏷️ ดึงแบนเนอร์สำหรับ HTTP และ HTTPS (รวม TLS handshake และ parse ใบรับรองเมื่อเป็นไปได้)
- 🔤 แปลงชื่อเป็น IP (DNS A/AAAA) แบบ sync และ async
- 🌐 รองรับทั้ง IPv4 และ IPv6
- 🕒 รายงานพร้อม timestamp, resolved IPs, peer IPs และ banners
- 💾 บันทึกผลลัพธ์เป็นไฟล์ `JSON`, `CSV`, หรือ `HTML` (ผ่าน `--output` / `-o`)
- 🟢 แสดงผล JSON เป็นสีเขียวสไตล์ hacker อัตโนมัติใน CLI
- 🧩 โครงสร้างโค้ดแบบโมดูลาร์ ง่ายต่อการนำกลับไปใช้ต่อ

> [!NOTE]
> เครื่องมือนี้ **ไม่มี** และ **จะไม่มี** ฟีเจอร์ตรวจดูว่าอุปกรณ์อื่นในเครือข่ายเข้าเว็บไซต์อะไร (traffic/DNS monitoring ของบุคคลอื่น) เพราะเป็นการสอดส่องกิจกรรมส่วนตัวของผู้อื่นโดยไม่ได้รับความยินยอม หากต้องการดูแลบุตรหลานหรือควบคุมการใช้งานเน็ตในบ้าน ให้ใช้ฟีเจอร์ **Parental Control** ของเราเตอร์แทน

---

## 🗂 โครงสร้างโปรเจกต์

```text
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
   ├─ geoip.py
   └─ report.py
```

---

## ⚙️ ความต้องการ (Requirements)

- **Python 3.8+** (ทดสอบกับ 3.10, 3.11, 3.13)
- โค้ดส่วนหลักใช้เพียงไลบรารีมาตรฐานของ Python — โดยพื้นฐาน **ไม่ต้องติดตั้งแพ็กเกจเพิ่ม**
- ฟีเจอร์ `locate` ต้องเชื่อมต่ออินเทอร์เน็ตออกไปยัง `ip-api.com` (ใช้ `urllib` มาตรฐาน ไม่ต้องติดตั้งแพ็กเกจเพิ่ม)

**ตัวเลือกเสริม (Optional):**

| แพ็กเกจ | ประโยชน์ |
| --- | --- |
| `colorama` | ช่วยการใส่สีในเทอร์มินัลบน Windows ให้เสถียร (แนะนำ) |
| `cryptography` | แปลงข้อมูลใบรับรอง TLS ที่ดึงมาได้ให้เป็นฟิลด์ที่อ่านง่ายขึ้น (`subject`, `issuer`, `san`, ...) |

```powershell
pip install colorama cryptography
```

---

## 🚀 เริ่มต้นอย่างรวดเร็ว (Windows, PowerShell)

### 1. สร้างโฟลเดอร์โปรเจกต์และ virtual environment

```powershell
mkdir C:\code\nmap_like
cd C:\code\nmap_like

# สร้าง venv โดยใช้ Python ที่อยู่ใน PATH
python -m venv .venv

# เปิดใช้งาน venv (PowerShell)
.\.venv\Scripts\Activate.ps1

# ติดตั้งไลบรารีเสริม (ไม่บังคับ แต่แนะนำ)
pip install colorama cryptography
```

### 2. วางไฟล์โปรเจกต์

วางโฟลเดอร์ `nmap/` และไฟล์ `cli.py` ไว้ที่ root ของโปรเจกต์

### 3. ลองรันคำสั่งตัวอย่าง

```powershell
# สแกนพอร์ตของ localhost แบบ sync
python cli.py scan 127.0.0.1 --ports 22,80,443 --banner

# resolve แบบ async + สแกนแบบ async (หลายโฮสต์)
python cli.py scan example.com,github.com --resolve-async --async --ports 80,443 --concurrency 100 --timeout 2.5 --banner

# สแกน IP แบบ IPv6 literal
python cli.py scan "2404:6800:4003:c06::65" --ports 80,443 --timeout 4.0 --banner

# ค้นหาอุปกรณ์ที่ออนไลน์ในเครือข่ายบ้าน (ping sweep)
python cli.py discover 192.168.1.0/24

# ตรวจสอบตำแหน่งที่ตั้งของโดเมน/IP
python cli.py locate example.com
```

> CLI จะแสดงผลเป็น JSON สีเขียวในเทอร์มินัล โดยมี `resolved_ips` (ถ้าใช้ `--resolve` หรือ `--resolve-async`), `peer` ของการเชื่อมต่อ, และ `banner` สำหรับพอร์ตที่เปิด (รวม HTTP headers และข้อมูลใบรับรอง TLS เมื่อเป็นไปได้)
>
> ใช้ `--output` แล้วให้ระบุชื่อไฟล์ต่อท้าย เช่น `-o report.json` หรือ `-o result.html`

---

## 🧭 คำสั่งที่มี (Subcommands)

### `scan` — สแกนพอร์ต TCP

```powershell
python cli.py scan <target[,target2,...]> [options]
```

| Option | คำอธิบาย |
| --- | --- |
| `--ports` | รายการพอร์ต เช่น `22,80,443` หรือช่วง `1-1024` (ค่าเริ่มต้น: `22,80,443`) |
| `--async` | ใช้การสแกนแบบ concurrent (async) |
| `--timeout` | timeout ของ socket เป็นวินาที (ค่าเริ่มต้น: `1.0`) |
| `--banner` | พยายามดึง banner จากพอร์ตที่เปิด |
| `--resolve` | resolve hostname เป็น IP ก่อนสแกนแบบ sync |
| `--resolve-async` | resolve hostname เป็น IP ก่อนสแกนแบบ async |
| `--concurrency` | จำนวน concurrent tasks สำหรับ async scan/resolve (ค่าเริ่มต้น: `200`) |
| `--output`, `-o` | บันทึกผลลัพธ์ลงไฟล์ `.json`, `.csv`, หรือ `.html` |

### `discover` — ค้นหาอุปกรณ์ในเครือข่ายของตัวเอง

```powershell
python cli.py discover <CIDR> [options]
```

| Option | คำอธิบาย |
| --- | --- |
| `--workers` | จำนวน ping worker พร้อมกัน (ค่าเริ่มต้น: `100`) |
| `--output`, `-o` | บันทึกผลลัพธ์ลงไฟล์ `.json` หรือ `.csv` |

```powershell
python cli.py discover 192.168.1.0/24 --workers 50 -o devices.json
```

### `locate` — ตรวจสอบตำแหน่งที่ตั้งของ IP/โดเมน

```powershell
python cli.py locate <target> [options]
```

| Option | คำอธิบาย |
| --- | --- |
| `--timeout` | timeout ของ HTTP request เป็นวินาที (ค่าเริ่มต้น: `5.0`) |
| `--output`, `-o` | บันทึกผลลัพธ์ลงไฟล์ `.json` ต้องระบุชื่อไฟล์ต่อท้าย เช่น `-o result.json` |

```powershell
python cli.py locate example.com
python cli.py locate 8.8.8.8 -o result.json
```

> [!TIP]
> หากต้องการเช็ค IP สาธารณะของเครื่องตัวเองก่อน (ไม่ใช่ IP วง LAN จาก `ipconfig`) ให้เปิดเว็บ เช่น `ifconfig.me` หรือ `whatismyip.com` แล้วนำ IP ที่ได้มาใช้กับคำสั่ง `locate`

### 🧪 ตัวอย่างการใช้งานเพิ่มเติม

<details>
<summary><b>สแกน localhost ทุกพอร์ตในช่วง 1-1024</b></summary>

```powershell
python cli.py scan 127.0.0.1 --ports 1-1024 --timeout 2.0 --concurrency 100 --banner
```

</details>

<details>
<summary><b>Resolve และสแกนโฮสต์</b></summary>

```powershell
python cli.py scan example.com --resolve --ports 80,443 --banner --timeout 3.0
```

</details>

<details>
<summary><b>สแกนหลาย IP พร้อมกัน</b></summary>

```powershell
python cli.py scan 142.250.4.102,142.250.4.101 --ports 80,443 --timeout 3.0 --concurrency 50 --banner
```

</details>

<details>
<summary><b>ส่งออกผลสแกนเป็น HTML report</b></summary>

```powershell
python cli.py scan example.com --ports 80,443 --banner -o report.html
```

</details>

---

## 📤 Output (JSON fields)

**ตัวอย่างผลลัพธ์จากคำสั่ง `scan`:**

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

> หากติดตั้ง `cryptography` ข้อมูลใบรับรอง TLS ใน `banner` จะถูกพยายามแปลงเป็นฟิลด์โครงสร้าง เช่น `subject`, `issuer`, `san`, `not_before`, `not_after` เมื่อเป็นไปได้

**ตัวอย่างผลลัพธ์จากคำสั่ง `locate`:**

```json
{
  "target": "example.com",
  "resolved_ip": "93.184.215.14",
  "all_ips": ["93.184.215.14"],
  "geo": {
    "status": "success",
    "country": "United States",
    "countryCode": "US",
    "regionName": "...",
    "city": "...",
    "isp": "...",
    "org": "...",
    "lat": 0.0,
    "lon": 0.0
  }
}
```

---

## 🛠 ปัญหาที่อาจเจอ & วิธีแก้

| ปัญหา | วิธีแก้ |
| --- | --- |
| PowerShell ขึ้น error เรื่อง ExecutionPolicy เมื่อ activate venv | ใช้ `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process -Force` ชั่วคราว |
| script ติด firewall หรือ timeout บน Windows | เพิ่ม `--timeout` (เช่น `--timeout 3.0`) และลด `--concurrency` (เช่น `50` หรือ `20`) |
| DNS ไม่ resolve | ลอง `nslookup example.com` หรือ `ping example.com` จาก PowerShell เพื่อเช็ค |
| `locate ... -o` ขึ้น `error: argument --output/-o: expected one argument` | ลืมใส่ชื่อไฟล์ต่อท้าย `-o` ต้องเป็น `-o result.json` ไม่ใช่ `-o` เฉย ๆ |
| ผลลัพธ์จาก `locate` ขึ้นประเทศ/เมืองผิดจากที่คุณอยู่จริง | ดูสาเหตุที่พบบ่อยด้านล่าง |

**สาเหตุที่พบบ่อยของผลลัพธ์ `locate` ที่คลาดเคลื่อน:**

1. 🔒 เครื่องต่อ VPN/Proxy อยู่ ทำให้ IP ที่มองเห็นจากอินเทอร์เน็ตเป็น IP ของ VPN server
2. 🏠 IP ที่ใช้ query มาจาก `ipconfig` (IP วง LAN ภายใน) ไม่ใช่ public IP จริง ให้เช็คจาก `ifconfig.me` ก่อน
3. 🗺️ ฐานข้อมูล geolocation ผูก IP block กับที่อยู่ที่ ISP จดทะเบียนไว้ ซึ่งอาจไม่ใช่ตำแหน่งผู้ใช้ปลายทางจริง โดยเฉพาะ ISP ใหญ่

### หยุด/ออกจาก venv

```powershell
deactivate
```

---

## ⚠️ ข้อควรระวังด้านกฎหมาย & ความปลอดภัย

> [!CAUTION]
> **ห้าม** สแกนระบบหรือเครือข่ายที่คุณไม่ได้เป็นเจ้าของหรือไม่ได้รับอนุญาตอย่างชัดเจน การสแกนอาจ:
>
> - ฝ่าฝืนนโยบายการให้บริการ
> - ทำให้ ISP ของคุณได้รับรายงานการละเมิด
> - กระตุ้นระบบตรวจจับการบุกรุก (IDS)
> - หรือละเมิดกฎหมายในบางเขตอำนาจศาล

ใช้โปรเจกต์นี้ **เฉพาะ** เพื่อ:

- 🎓 การเรียนรู้
- 🧪 ทดสอบในแลปภายใน
- 🏢 การค้นหาในเครือข่ายภายในองค์กรของคุณ
- ✅ งานทดสอบความปลอดภัยที่ได้รับอนุญาตเท่านั้น

โปรเจกต์นี้ **ไม่รองรับและจะไม่เพิ่ม** ฟีเจอร์สำหรับตรวจสอบ/บันทึกกิจกรรมการท่องเว็บของอุปกรณ์อื่นในเครือข่าย (เช่น DNS query logging หรือ traffic interception ของอุปกรณ์บุคคลอื่น) เนื่องจากเป็นการละเมิดความเป็นส่วนตัวของผู้ใช้อุปกรณ์นั้น แม้จะอยู่ในเครือข่ายบ้านเดียวกันก็ตาม

---

## 🧩 ขยายโปรเจกต์ (Extending the project)

แนวทางพัฒนาเพิ่มเติม:

- 🐢 เพิ่มออปชัน `--delay` / `--max-rate` เพื่อควบคุมอัตราการสแกน
- 🌍 เพิ่ม helper สำหรับ deploy ระยะไกล (ssh / scp) เพื่อรันสแกนจากภูมิภาคอื่น (เมื่อได้รับอนุญาต)
- 🔗 ผนวก Shodan/Censys API แทนการสแกนแบบรุก เพื่อลดความเสี่ยงทางกฎหมาย
- 📜 แยกฟิลด์ `cert` ใน JSON schema ให้ละเอียดขึ้น
- 🖥️ ติดตั้งเว็บ UI แบบง่าย ๆ สำหรับดูผลสแกนและ geolocation

---

## 📄 License

โปรเจกต์นี้ใช้งานภายใต้ **MIT License** — ดูไฟล์ [`LICENSE`](./LICENSE) สำหรับรายละเอียด

<div align="center">

Made with 🐍 for learning & authorized security testing

</div>
