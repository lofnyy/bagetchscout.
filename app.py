"""Bagetch Scout - FRC 2025 REEFSCAPE scout uygulaması.

Her maçta bir robotu izleyip formu doldurursun; uygulama puanı hesaplar
ve takımları ortalama puana göre sıralar.
"""
import os
import sqlite3

from flask import Flask, abort, g, redirect, render_template, request, url_for

app = Flask(__name__)
DB_PATH = os.environ.get("SCOUT_DB", os.path.join(os.path.dirname(__file__), "scout.db"))

# REEFSCAPE 2025 puan tablosu
AUTO_PUAN = {"auto_l1": 3, "auto_l2": 4, "auto_l3": 6, "auto_l4": 7, "auto_processor": 6, "auto_net": 4}
TELEOP_PUAN = {"tele_l1": 2, "tele_l2": 3, "tele_l3": 4, "tele_l4": 5, "tele_processor": 6, "tele_net": 4}
LEAVE_PUAN = 3
BITIS_PUAN = {"yok": 0, "park": 2, "sig": 6, "derin": 12}
BITIS_AD = {"yok": "Yok", "park": "Park", "sig": "Sığ kafes", "derin": "Derin kafes"}

SAYACLAR = list(AUTO_PUAN) + list(TELEOP_PUAN)


def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def kapat(_exc):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def tablo_olustur():
    conn = sqlite3.connect(DB_PATH)
    sayac_kolonlari = ",\n".join(f"{k} INTEGER NOT NULL DEFAULT 0" for k in SAYACLAR)
    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS maclar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            takim_no INTEGER NOT NULL,
            mac_no INTEGER NOT NULL,
            scout TEXT,
            auto_leave INTEGER NOT NULL DEFAULT 0,
            {sayac_kolonlari},
            bitis TEXT NOT NULL DEFAULT 'yok',
            defans INTEGER NOT NULL DEFAULT 0,
            notlar TEXT,
            auto_puan INTEGER NOT NULL,
            tele_puan INTEGER NOT NULL,
            bitis_puan INTEGER NOT NULL,
            toplam INTEGER NOT NULL,
            eklenme TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def puan_hesapla(veri):
    auto = (LEAVE_PUAN if veri["auto_leave"] else 0) + sum(veri[k] * p for k, p in AUTO_PUAN.items())
    tele = sum(veri[k] * p for k, p in TELEOP_PUAN.items())
    bitis = BITIS_PUAN[veri["bitis"]]
    return auto, tele, bitis, auto + tele + bitis


def sayi(alan, en_az=0, en_cok=99):
    try:
        deger = int(request.form.get(alan, 0))
    except ValueError:
        deger = 0
    return max(en_az, min(en_cok, deger))


@app.route("/")
def siralama():
    takimlar = db().execute("""
        SELECT takim_no,
               COUNT(*)                     AS mac,
               ROUND(AVG(toplam), 1)        AS ort_toplam,
               ROUND(AVG(auto_puan), 1)     AS ort_auto,
               ROUND(AVG(tele_puan), 1)     AS ort_tele,
               ROUND(AVG(bitis_puan), 1)    AS ort_bitis,
               ROUND(AVG(auto_l1+auto_l2+auto_l3+auto_l4+tele_l1+tele_l2+tele_l3+tele_l4), 1) AS ort_coral,
               ROUND(AVG(auto_processor+auto_net+tele_processor+tele_net), 1) AS ort_algae,
               MAX(toplam)                  AS en_iyi,
               SUM(bitis = 'derin')         AS derin
        FROM maclar
        GROUP BY takim_no
        ORDER BY ort_toplam DESC
    """).fetchall()
    return render_template("siralama.html", takimlar=takimlar)


@app.route("/scout", methods=["GET", "POST"])
def scout():
    if request.method == "POST":
        veri = {k: sayi(k) for k in SAYACLAR}
        veri["takim_no"] = sayi("takim_no", 1, 99999)
        veri["mac_no"] = sayi("mac_no", 1, 999)
        veri["auto_leave"] = 1 if request.form.get("auto_leave") else 0
        veri["defans"] = 1 if request.form.get("defans") else 0
        veri["bitis"] = request.form.get("bitis", "yok")
        if veri["bitis"] not in BITIS_PUAN:
            veri["bitis"] = "yok"
        veri["scout"] = request.form.get("scout", "").strip()[:40]
        veri["notlar"] = request.form.get("notlar", "").strip()[:500]
        veri["auto_puan"], veri["tele_puan"], veri["bitis_puan"], veri["toplam"] = puan_hesapla(veri)

        kolonlar = list(veri)
        db().execute(
            f"INSERT INTO maclar ({', '.join(kolonlar)}) VALUES ({', '.join('?' * len(kolonlar))})",
            [veri[k] for k in kolonlar],
        )
        db().commit()
        return redirect(url_for("scout", kaydedildi=veri["takim_no"], puan=veri["toplam"],
                                scout_adi=veri["scout"], sonraki_mac=veri["mac_no"]))

    return render_template("scout.html", auto=AUTO_PUAN, tele=TELEOP_PUAN, bitis=BITIS_AD,
                           bitis_puan=BITIS_PUAN, leave=LEAVE_PUAN)


@app.route("/takim/<int:takim_no>")
def takim(takim_no):
    maclar = db().execute("SELECT * FROM maclar WHERE takim_no = ? ORDER BY mac_no", (takim_no,)).fetchall()
    if not maclar:
        abort(404)
    return render_template("takim.html", takim_no=takim_no, maclar=maclar, bitis=BITIS_AD)


@app.route("/sil/<int:kayit_id>", methods=["POST"])
def sil(kayit_id):
    satir = db().execute("SELECT takim_no FROM maclar WHERE id = ?", (kayit_id,)).fetchone()
    if satir is None:
        abort(404)
    db().execute("DELETE FROM maclar WHERE id = ?", (kayit_id,))
    db().commit()
    kalan = db().execute("SELECT 1 FROM maclar WHERE takim_no = ?", (satir["takim_no"],)).fetchone()
    return redirect(url_for("takim", takim_no=satir["takim_no"]) if kalan else url_for("siralama"))


tablo_olustur()

if __name__ == "__main__":
    # host="0.0.0.0": aynı Wi-Fi'deki telefonlardan da açılabilsin
    app.run(host="0.0.0.0", port=5000, debug=True)
