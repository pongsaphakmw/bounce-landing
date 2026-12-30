"""Fill the throwaway vault through the app's own MCP write tools. All data is fictional."""
import json
import sys
import time

from mcp import Mcp

port, token_file, out = sys.argv[1], sys.argv[2], sys.argv[3]
m = Mcp(port, token_file)

tools = m.rpc("tools/list", {})
json.dump(tools, open(f"{out}/mcp-tools_list.json", "w"), ensure_ascii=False, indent=2)
print("tools:", [t["name"] for t in tools["result"]["tools"]])

# Link targets are created before the notes that point at them, so no blank stubs appear.
NOTES = [
    ("โครงสร้างโค้ดร้าน", """โค้ดร้านแบ่งเป็นสามส่วน เปิดหาจากตรงนี้ก่อน

## โฟลเดอร์หลัก
- `src/cart` ตะกร้า ส่วนลด และคูปอง
- `src/checkout` ที่อยู่ ค่าส่ง และการจ่ายเงิน
- `src/catalog` หน้าสินค้าและ stock

## ข้อควรรู้
เก็บราคาเป็นสตางค์ (integer) ทุกจุด ห้ามใช้ float"""),
    ("วิธีรันชุดทดสอบ", """รันให้ผ่านทุกครั้งก่อนส่งงาน

## คำสั่งที่ใช้บ่อย
1. `npm test` รันทั้งหมด
2. `npm test -- cart` รันเฉพาะเรื่องตะกร้า
3. `npm run test:e2e` ลองสั่งซื้อในเครื่องจนจบ

ไม่รู้ว่าไฟล์อยู่ตรงไหน ดู [[โครงสร้างโค้ดร้าน]]"""),
    ("กติกาส่วนลดในตะกร้า", """ตกลงกันแล้ว ถ้าจะเปลี่ยน แก้โน้ตนี้ก่อนแก้โค้ด

## ลำดับการคิดส่วนลด
1. ส่วนลดของสินค้าแต่ละชิ้น
2. คูปองของร้าน ใช้ได้ **ครั้งละ 1 ใบ**
3. ส่งฟรีเมื่อยอดหลังลดถึง 500 บาท

โค้ดอยู่ใน `src/cart` ดูภาพรวมที่ [[โครงสร้างโค้ดร้าน]]

แก้เสร็จแล้วรันเทสต์ตาม [[วิธีรันชุดทดสอบ]]"""),
    ("เช็กลิสต์ก่อนปล่อยเวอร์ชัน", """- เทสต์ผ่านครบตาม [[วิธีรันชุดทดสอบ]]
- ลองสั่งซื้อหนึ่งรายการด้วยคูปอง
- ตรวจยอดในตะกร้าว่าไม่ติดลบ
- เตรียมวิธีย้อนกลับไว้ก่อนกดปล่อย"""),
    ("บันทึกประชุมก่อนเซลปีใหม่", """เซลปีใหม่เริ่ม 31 ธ.ค. ถึง 3 ม.ค.

## ที่ตกลงกัน
- ใช้คูปอง `NEWYEAR` ลด 10% ตาม [[กติกาส่วนลดในตะกร้า]]
- หยุดปล่อยฟีเจอร์ใหม่ตั้งแต่ 30 ธ.ค.
- ปล่อยรอบสุดท้ายให้ไล่ตาม [[เช็กลิสต์ก่อนปล่อยเวอร์ชัน]]

## ต้องตามต่อ
ส่วนลดยังซ้อนกันในตะกร้า ต้องแก้ก่อนเซล"""),
    ("บอก agent ก่อนเริ่มงาน", """อ่านสามโน้ตนี้ก่อนแตะโค้ด

- [[โครงสร้างโค้ดร้าน]]
- [[กติกาส่วนลดในตะกร้า]]
- [[วิธีรันชุดทดสอบ]]

ทำเสร็จแล้วย้ายการ์ดบนบอร์ดด้วย"""),
]

TASKS = [
    ("ตรวจลิงก์ทุกหน้า", "done", "2026-12-22", "ลิงก์เสียบนหน้าสินค้าแก้หมดแล้ว"),
    ("บีบอัดรูปสินค้าให้โหลดเร็วขึ้น", "done", "2026-12-23", "ใช้ WebP ทั้งหน้า catalog"),
    ("เตรียมวิธีย้อนกลับถ้าเว็บล่ม", "open", "2026-12-30", "ทำตาม [[เช็กลิสต์ก่อนปล่อยเวอร์ชัน]]"),
    ("อัปเดตค่าส่งในหน้า checkout", "open", "2026-12-29", "ส่งฟรีเมื่อยอดหลังลดถึง 500 บาท"),
    ("ทำแบนเนอร์เซลปีใหม่", "open", "2026-12-28", "ข้อความตาม [[บันทึกประชุมก่อนเซลปีใหม่]]"),
    ("เพิ่มเทสต์คูปองหมดอายุ", "doing", "2026-12-27", "ดูวิธีรันที่ [[วิธีรันชุดทดสอบ]]"),
    ("แก้ส่วนลดซ้อนในตะกร้า", "doing", "2026-12-26",
     "คูปองถูกคิดสองรอบเมื่อกดใช้ซ้ำ ยึดตาม [[กติกาส่วนลดในตะกร้า]]"),
]

ids = {}
for title, body in NOTES:
    r = m.call("create_note", {"title": title, "body": body})
    ids[title] = r["result"]["structuredContent"]["id"]
    time.sleep(0.05)
for title, status, due, body in TASKS:
    r = m.call("create_task", {"title": title, "status": status, "due_date": due, "body": body})
    ids[title] = r["result"]["structuredContent"]["id"]
    time.sleep(0.05)
json.dump(ids, open(f"{out}/../seed-ids.json", "w"), ensure_ascii=False, indent=2)

for name, tool, args in [("list_tasks", "list_tasks", {}),
                         ("search_notes", "search_notes", {"query": "คูปอง"})]:
    reply = m.call(tool, args)
    json.dump(reply, open(f"{out}/mcp-{name}.json", "w"), ensure_ascii=False, indent=2)

# Search behaviour probe (facts check, not saved as a deliverable)
for q in ["คูปอง", "ส่วนลด", "ตะกร้า", "โค้ด", "npm", "checkout", "cart"]:
    hits = m.call("search_notes", {"query": q})["result"]["structuredContent"]
    print("search", q, "->", hits["total_hits"], [h["title"] for h in hits["results"]])
print("backlinks:", json.dumps(m.call("get_backlinks", {"id": ids["กติกาส่วนลดในตะกร้า"]})
                               ["result"]["structuredContent"], ensure_ascii=False))
