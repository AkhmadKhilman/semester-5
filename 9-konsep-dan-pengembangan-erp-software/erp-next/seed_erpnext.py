import io
import os
import zlib
import struct
import requests

# ================= KONFIGURASI ERPNEXT =================
BASE_URL = "http://70.153.147.190"
API_KEY = "b31620859cb447f"
API_SECRET = "d4a95f6ffa26939"
COMPANY = "Retail And Product Logistics Indonesia"
WAREHOUSE = "Stores - RAPLI"

HEADERS = {
    "Authorization": f"token {API_KEY}:{API_SECRET}",
    "Content-Type": "application/json",
    "Accept": "application/json",
}

# ================= MASTER DATA =================
UOMS = [
    "Pcs",
    "Bungkus",
    "Botol",
    "Kaleng",
    "Pack",
    "Dus",
    "Karton",
    "Karung",
    "Jerigen",
]

CATEGORIES = [
    ("Bahan Pokok", (34, 139, 34)),
    ("Makanan Instan", (218, 112, 20)),
    ("Minuman Kemasan", (0, 119, 182)),
    ("Kopi & Teh", (111, 78, 55)),
    ("Susu & Olahan", (42, 157, 143)),
    ("Makanan Ringan", (230, 57, 70)),
    ("Bumbu Dapur", (181, 101, 29)),
    ("Perawatan Tubuh", (114, 9, 183)),
    ("Kebersihan Rumah", (0, 150, 199)),
    ("Perlengkapan Kantor", (73, 80, 87)),
]

BRANDS = [
    "Sania Nusantara",
    "Indorasa",
    "Segar Sari",
    "Kopi Kenangan Nusantara",
    "Frisian Dairy",
    "Kriuk Jaya",
    "Dapur Ibu",
    "Bersih Alami",
    "Kilau Bersih",
    "PaperOne Indo",
]

SUPPLIERS = [
    "PT Sinar Pangan Makmur",
    "PT Boga Rasa Indonesia",
    "CV Tirta Segar Abadi",
    "PT Aroma Kopi Jaya",
    "PT Susu Sehat Sentosa",
    "PT Camilan Nusantara",
    "CV Rempah Nusantara",
    "PT Kosmetika Sehat",
    "PT Kimia Rumah Tangga",
    "PT Kertas & ATK Utama",
]

# Format: (SKU, Nama, Kategori, Brand, Supplier, StockUOM, PurchaseUOM, Konversi, HargaJual, StokAwal, ReorderLevel, ReorderQty)
ITEMS = [
    (
        "BP-SN-001",
        "Beras Premium Pulen 5 kg",
        "Bahan Pokok",
        "Sania Nusantara",
        "PT Sinar Pangan Makmur",
        "Pack",
        "Karung",
        5,
        74000,
        25,
        8,
        20,
    ),
    (
        "BP-SN-002",
        "Minyak Goreng Sawit 2 Liter",
        "Bahan Pokok",
        "Sania Nusantara",
        "PT Sinar Pangan Makmur",
        "Botol",
        "Dus",
        6,
        36000,
        30,
        10,
        24,
    ),
    (
        "BP-SN-003",
        "Gula Pasir Putih Kristal 1 kg",
        "Bahan Pokok",
        "Sania Nusantara",
        "PT Sinar Pangan Makmur",
        "Bungkus",
        "Karung",
        20,
        17500,
        40,
        12,
        40,
    ),
    (
        "BP-SN-004",
        "Tepung Terigu Serbaguna 1 kg",
        "Bahan Pokok",
        "Sania Nusantara",
        "PT Sinar Pangan Makmur",
        "Bungkus",
        "Dus",
        12,
        13000,
        35,
        10,
        24,
    ),
    (
        "MI-IR-001",
        "Mi Goreng Spesial 85 gr (5 Bungkus)",
        "Makanan Instan",
        "Indorasa",
        "PT Boga Rasa Indonesia",
        "Pack",
        "Dus",
        8,
        15500,
        45,
        15,
        32,
    ),
    (
        "MI-IR-002",
        "Mi Kuah Soto Ayam 75 gr (5 Bungkus)",
        "Makanan Instan",
        "Indorasa",
        "PT Boga Rasa Indonesia",
        "Pack",
        "Dus",
        8,
        15000,
        40,
        15,
        32,
    ),
    (
        "MI-IR-003",
        "Bubur Ayam Instan Cup 50 gr",
        "Makanan Instan",
        "Indorasa",
        "PT Boga Rasa Indonesia",
        "Pcs",
        "Dus",
        24,
        6500,
        50,
        15,
        48,
    ),
    (
        "MK-SS-001",
        "Air Mineral Botol 600 ml",
        "Minuman Kemasan",
        "Segar Sari",
        "CV Tirta Segar Abadi",
        "Botol",
        "Dus",
        24,
        4000,
        72,
        24,
        72,
    ),
    (
        "MK-SS-002",
        "Teh Melati Siap Minum 350 ml",
        "Minuman Kemasan",
        "Segar Sari",
        "CV Tirta Segar Abadi",
        "Botol",
        "Dus",
        24,
        5500,
        48,
        15,
        48,
    ),
    (
        "MK-SS-003",
        "Jus Jeruk Bulir 250 ml",
        "Minuman Kemasan",
        "Segar Sari",
        "CV Tirta Segar Abadi",
        "Botol",
        "Dus",
        24,
        7500,
        36,
        12,
        48,
    ),
    (
        "KT-KK-001",
        "Kopi Hitam Bubuk Robusta 200 gr",
        "Kopi & Teh",
        "Kopi Kenangan Nusantara",
        "PT Aroma Kopi Jaya",
        "Bungkus",
        "Dus",
        20,
        22000,
        30,
        10,
        20,
    ),
    (
        "KT-KK-002",
        "Kopi Susu Gula Aren Sachet (10 Sachet)",
        "Kopi & Teh",
        "Kopi Kenangan Nusantara",
        "PT Aroma Kopi Jaya",
        "Pack",
        "Dus",
        12,
        18000,
        35,
        10,
        24,
    ),
    (
        "KT-KK-003",
        "Teh Celup Hitam Asli (25 Kantong)",
        "Kopi & Teh",
        "Kopi Kenangan Nusantara",
        "PT Aroma Kopi Jaya",
        "Pack",
        "Dus",
        24,
        9500,
        40,
        12,
        24,
    ),
    (
        "SO-FD-001",
        "Susu UHT Full Cream 1 Liter",
        "Susu & Olahan",
        "Frisian Dairy",
        "PT Susu Sehat Sentosa",
        "Pack",
        "Karton",
        12,
        19500,
        36,
        12,
        24,
    ),
    (
        "SO-FD-002",
        "Susu Kental Manis Kaleng 370 gr",
        "Susu & Olahan",
        "Frisian Dairy",
        "PT Susu Sehat Sentosa",
        "Kaleng",
        "Karton",
        48,
        12500,
        48,
        15,
        48,
    ),
    (
        "MR-KJ-001",
        "Keripik Kentang Rasa Original 120 gr",
        "Makanan Ringan",
        "Kriuk Jaya",
        "PT Camilan Nusantara",
        "Bungkus",
        "Dus",
        16,
        14000,
        32,
        10,
        32,
    ),
    (
        "MR-KJ-002",
        "Biskuit Gandum Cokelat 150 gr",
        "Makanan Ringan",
        "Kriuk Jaya",
        "PT Camilan Nusantara",
        "Bungkus",
        "Dus",
        20,
        11500,
        40,
        12,
        40,
    ),
    (
        "MR-KJ-003",
        "Wafer Krim Vanila 140 gr",
        "Makanan Ringan",
        "Kriuk Jaya",
        "PT Camilan Nusantara",
        "Bungkus",
        "Dus",
        20,
        10500,
        40,
        12,
        40,
    ),
    (
        "BD-DI-001",
        "Kecap Manis Kedelai Hitam 520 ml",
        "Bumbu Dapur",
        "Dapur Ibu",
        "CV Rempah Nusantara",
        "Botol",
        "Dus",
        12,
        21000,
        24,
        8,
        24,
    ),
    (
        "BD-DI-002",
        "Saus Sambal Ekstra Pedas 335 ml",
        "Bumbu Dapur",
        "Dapur Ibu",
        "CV Rempah Nusantara",
        "Botol",
        "Dus",
        24,
        14500,
        36,
        10,
        24,
    ),
    (
        "BD-DI-003",
        "Kaldu Ayam Bubuk Serbaguna 250 gr",
        "Bumbu Dapur",
        "Dapur Ibu",
        "CV Rempah Nusantara",
        "Bungkus",
        "Dus",
        20,
        12000,
        30,
        10,
        20,
    ),
    (
        "PT-BA-001",
        "Sabun Mandi Cair Antibakteri 450 ml",
        "Perawatan Tubuh",
        "Bersih Alami",
        "PT Kosmetika Sehat",
        "Pack",
        "Karton",
        12,
        24500,
        24,
        8,
        24,
    ),
    (
        "PT-BA-002",
        "Sampo Perawatan Rambut Rontok 340 ml",
        "Perawatan Tubuh",
        "Bersih Alami",
        "PT Kosmetika Sehat",
        "Botol",
        "Karton",
        12,
        31000,
        20,
        6,
        12,
    ),
    (
        "PT-BA-003",
        "Pasta Gigi Perlindungan Gusi 190 gr",
        "Perawatan Tubuh",
        "Bersih Alami",
        "PT Kosmetika Sehat",
        "Pcs",
        "Dus",
        24,
        16000,
        36,
        10,
        24,
    ),
    (
        "KR-KB-001",
        "Deterjen Bubuk Konsentrat 1.5 kg",
        "Kebersihan Rumah",
        "Kilau Bersih",
        "PT Kimia Rumah Tangga",
        "Bungkus",
        "Karung",
        10,
        32000,
        20,
        6,
        20,
    ),
    (
        "KR-KB-002",
        "Cairan Pencuci Piring Jeruk Nipis 750 ml",
        "Kebersihan Rumah",
        "Kilau Bersih",
        "PT Kimia Rumah Tangga",
        "Pack",
        "Karton",
        12,
        15500,
        30,
        10,
        24,
    ),
    (
        "KR-KB-003",
        "Cairan Pembersih Lantai Karbol 800 ml",
        "Kebersihan Rumah",
        "Kilau Bersih",
        "PT Kimia Rumah Tangga",
        "Pack",
        "Jerigen",
        6,
        14000,
        24,
        8,
        18,
    ),
    (
        "PK-PI-001",
        "Kertas HVS A4 80 gsm (500 Lembar)",
        "Perlengkapan Kantor",
        "PaperOne Indo",
        "PT Kertas & ATK Utama",
        "Pack",
        "Dus",
        5,
        54000,
        25,
        8,
        15,
    ),
]


# ================= HELPER API =================
def api_get(path):
    return requests.get(f"{BASE_URL}{path}", headers=HEADERS, timeout=20)


def api_post(path, payload):
    return requests.post(f"{BASE_URL}{path}", headers=HEADERS, json=payload, timeout=20)


def api_put(path, payload):
    return requests.put(f"{BASE_URL}{path}", headers=HEADERS, json=payload, timeout=20)


def ensure_doc(doctype, name, payload):
    check = api_get(f"/api/resource/{doctype}/{requests.utils.quote(name)}")
    if check.status_code == 200:
        return True
    res = api_post(f"/api/resource/{doctype}", payload)
    if res.status_code not in (200, 201):
        print(f"  [!] Gagal buat {doctype} '{name}': {res.text[:160]}")
        return False
    return True


def generate_product_png(sku, name, category, rgb):
    """Membuat gambar kartu produk 600x600 PNG menggunakan Pillow (atau fallback pure-Python)."""
    try:
        from PIL import Image, ImageDraw, ImageFont

        img = Image.new("RGB", (600, 600), color=(248, 250, 252))
        draw = ImageDraw.Draw(img)
        # Header & Accent Card
        draw.rectangle([0, 0, 600, 170], fill=rgb)
        draw.rounded_rectangle(
            [40, 130, 560, 530], radius=24, fill=(255, 255, 255), outline=rgb, width=4
        )
        draw.rectangle([40, 545, 560, 565], fill=rgb)

        font_lg = (
            ImageFont.load_default(size=30)
            if hasattr(ImageFont, "load_default")
            else ImageFont.load_default()
        )
        font_md = (
            ImageFont.load_default(size=24)
            if hasattr(ImageFont, "load_default")
            else ImageFont.load_default()
        )
        font_sm = (
            ImageFont.load_default(size=18)
            if hasattr(ImageFont, "load_default")
            else ImageFont.load_default()
        )

        draw.text((60, 45), "RAPLI STORE", fill=(255, 255, 255), font=font_lg)
        draw.text((60, 90), category.upper(), fill=(235, 245, 255), font=font_sm)
        draw.text((70, 175), f"SKU: {sku}", fill=rgb, font=font_md)

        # Bungkus teks nama produk
        words = name.split()
        lines, line = [], ""
        for w in words:
            if len(line + " " + w) <= 26:
                line = (line + " " + w).strip()
            else:
                lines.append(line)
                line = w
        if line:
            lines.append(line)

        y = 240
        for ln in lines[:4]:
            draw.text((70, y), ln, fill=(30, 41, 59), font=font_lg)
            y += 44

        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()
    except Exception:
        # Fallback pure-Python PNG 200x200 solid berwarna
        w, h = 200, 200
        raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))

        def chunk(tag, data):
            return (
                struct.pack("!I", len(data))
                + tag
                + data
                + struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF)
            )

        ihdr = struct.pack("!IIBBBBB", w, h, 8, 2, 0, 0, 0)
        return (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw))
            + chunk(b"IEND", b"")
        )


def upload_item_image(sku, png_bytes):
    url = f"{BASE_URL}/api/method/upload_file"
    auth_only = {"Authorization": f"token {API_KEY}:{API_SECRET}"}
    files = {"file": (f"{sku}.png", png_bytes, "image/png")}
    data = {"doctype": "Item", "docname": sku, "fieldname": "image", "is_private": 0}
    res = requests.post(url, headers=auth_only, files=files, data=data, timeout=25)
    if res.status_code == 200:
        file_url = res.json().get("message", {}).get("file_url")
        if file_url:
            api_put(f"/api/resource/Item/{sku}", {"image": file_url})


def main():
    print("1. Membuat Satuan (UOM)...")
    for u in UOMS:
        ensure_doc("UOM", u, {"uom_name": u, "must_be_whole_number": 1})

    print("2. Memeriksa Root Item Group & Membuat 10 Kategori...")
    ig_check = api_get(
        '/api/resource/Item Group?filters=[["is_group","=",1]]&limit_page_length=1'
    )
    root_ig = "All Item Groups"
    if ig_check.status_code == 200 and ig_check.json().get("data"):
        root_ig = ig_check.json()["data"][0]["name"]
    else:
        ensure_doc(
            "Item Group",
            "All Item Groups",
            {"item_group_name": "All Item Groups", "is_group": 1},
        )

    cat_colors = {}
    for cat, color in CATEGORIES:
        cat_colors[cat] = color
        ensure_doc(
            "Item Group",
            cat,
            {"item_group_name": cat, "parent_item_group": root_ig, "is_group": 0},
        )

    print("3. Membuat 10 Brand...")
    for b in BRANDS:
        ensure_doc("Brand", b, {"brand": b})

    print("4. Memeriksa Supplier Group & Membuat 10 Supplier...")
    sg_root_check = api_get(
        '/api/resource/Supplier Group?filters=[["is_group","=",1]]&limit_page_length=1'
    )
    root_sg = "All Supplier Groups"
    if sg_root_check.status_code == 200 and sg_root_check.json().get("data"):
        root_sg = sg_root_check.json()["data"][0]["name"]
    else:
        ensure_doc(
            "Supplier Group",
            "All Supplier Groups",
            {"supplier_group_name": "All Supplier Groups", "is_group": 1},
        )

    ensure_doc(
        "Supplier Group",
        "Distributor",
        {
            "supplier_group_name": "Distributor",
            "parent_supplier_group": root_sg,
            "is_group": 0,
        },
    )
    sup_group = "Distributor"

    for s in SUPPLIERS:
        payload = {"supplier_name": s, "supplier_type": "Company"}
        if sup_group:
            payload["supplier_group"] = sup_group
        ensure_doc("Supplier", s, payload)

    print("5. Membuat 28 Item Produk + Gambar + Konversi Satuan + Auto-Reorder...")
    stock_entries = []
    for row in ITEMS:
        (
            sku,
            name,
            cat,
            brand,
            supplier,
            stock_uom,
            purch_uom,
            conv,
            rate,
            init_qty,
            r_lvl,
            r_qty,
        ) = row
        uoms_table = [{"uom": stock_uom, "conversion_factor": 1}]
        if purch_uom != stock_uom:
            uoms_table.append({"uom": purch_uom, "conversion_factor": conv})

        item_payload = {
            "item_code": sku,
            "item_name": name,
            "item_group": cat,
            "brand": brand,
            "stock_uom": stock_uom,
            "purchase_uom": purch_uom,
            "standard_rate": rate,
            "is_stock_item": 1,
            "is_sales_item": 1,
            "is_purchase_item": 1,
            "description": f"{name} - Brand {brand} (Kategori {cat}). Satuan jual: {stock_uom}, satuan pembelian: {purch_uom} (isi {conv} {stock_uom}).",
            "uoms": uoms_table,
            "supplier_items": [{"supplier": supplier}],
            "reorder_levels": [
                {
                    "warehouse": WAREHOUSE,
                    "warehouse_reorder_level": r_lvl,
                    "warehouse_reorder_qty": r_qty,
                    "material_request_type": "Purchase",
                }
            ],
        }
        ok = ensure_doc("Item", sku, item_payload)
        if ok:
            png_data = generate_product_png(sku, name, cat, cat_colors[cat])
            upload_item_image(sku, png_data)
            print(f"  [+] {sku} - {name} (Gambar & Reorder terpasang)")
            stock_entries.append(
                {
                    "item_code": sku,
                    "qty": init_qty,
                    "uom": stock_uom,
                    "stock_uom": stock_uom,
                    "conversion_factor": 1,
                    "t_warehouse": WAREHOUSE,
                    "basic_rate": round(rate * 0.75),
                }
            )

    print("6. Mengisi Stok Awal ke Gudang Stores - RAPLI (Material Receipt)...")
    if stock_entries:
        se_res = api_post(
            "/api/resource/Stock Entry",
            {
                "stock_entry_type": "Material Receipt",
                "company": COMPANY,
                "to_warehouse": WAREHOUSE,
                "items": stock_entries,
                "docstatus": 1,
            },
        )
        if se_res.status_code in (200, 201):
            print(f"  [+] Stok awal berhasil disubmit: {se_res.json()['data']['name']}")
        else:
            print(f"  [!] Gagal submit Stock Entry: {se_res.text[:200]}")

    print(
        "7. Mengaktifkan Auto-Reorder di Stock Settings & Notifikasi ke Warehouse/Purchasing..."
    )
    api_put("/api/resource/Stock Settings", {"auto_indent": 1})

    notif_name = "Peringatan Stok Menipis - Material Request"
    ensure_doc(
        "Notification",
        notif_name,
        {
            "name": notif_name,
            "subject": "Peringatan Stok Menipis: {{ doc.name }}",
            "document_type": "Material Request",
            "event": "New",
            "condition": "doc.material_request_type == 'Purchase'",
            "channel": "System Notification",
            "enabled": 1,
            "recipients": [
                {"receiver_by_role": "Stock User"},
                {"receiver_by_role": "Stock Manager"},
                {"receiver_by_role": "Purchase User"},
                {"receiver_by_role": "Purchase Manager"},
            ],
            "message": "Stok item di gudang telah menyentuh batas minimum. Dokumen Material Request {{ doc.name }} telah dibuat otomatis—silakan ditinjau oleh Warehouse dan diproses ke Supplier oleh Purchasing.",
        },
    )

    print(
        "\nSELESAI! Seluruh 28 produk, gambar, stok awal, dan sistem peringatan stok kritis siap digunakan."
    )


if __name__ == "__main__":
    main()
