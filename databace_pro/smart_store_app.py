"""
Smart Clothing Store System
pip install PyQt5 pymysql
py smart_store_app.py
"""
import faulthandler; faulthandler.enable()
import sys
import traceback
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
import pymysql
import pymysql.cursors
import queries_config as QC

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "***********",
    "database": "Smart_Clothing_Store_System",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
}

BG       = "#0A0A0F"
SURFACE  = "#111118"
CARD     = "#16161F"
BORDER   = "#2A2A3A"
ACCENT   = "#C8A96E"
ACCENT2  = "#7B8CDE"
GREEN    = "#4CAF7D"
RED      = "#E05C5C"
TEXT     = "#F0EDE8"
MUTED    = "#6B6878"
HOVER    = "#1E1E2A"
SEL      = "#1E1C2E"

GLOBAL_SS = f"""
QMainWindow,QWidget {{ background:{BG}; color:{TEXT}; font-family:'Segoe UI'; }}
QScrollBar:vertical {{ background:{SURFACE}; width:6px; border-radius:3px; }}
QScrollBar::handle:vertical {{ background:{BORDER}; border-radius:3px; }}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {{ height:0; }}
QScrollBar:horizontal {{ background:{SURFACE}; height:6px; }}
QScrollBar::handle:horizontal {{ background:{BORDER}; border-radius:3px; }}
QToolTip {{ background:{CARD}; color:{TEXT}; border:1px solid {BORDER}; padding:4px; }}
"""

def db_exec(sql, params=None, fetch=True):
    try:
        conn = pymysql.connect(**DB_CONFIG)
        cur  = conn.cursor()
        cur.execute(sql, params or [])
        if fetch:
            raw = cur.fetchall()
            if raw and isinstance(raw[0], dict):
                cols = list(raw[0].keys())
                rows = [tuple(r.values()) for r in raw]
            else:
                cols = [d[0] for d in cur.description] if cur.description else []
                rows = raw or []
            cur.close(); conn.close()
            return rows, cols
        else:
            conn.commit()
            cur.close(); conn.close()
            return None, None
    except pymysql.Error as e:
        raise Exception(f"خطأ في قاعدة البيانات: {e}")

def load_combo_from_db(query, display_col=0):
    """يجيب قيم الـ combo من DB — يرجع list of strings"""
    try:
        rows, _ = db_exec(query)
        return [str(r[display_col]) for r in rows if r[display_col] is not None]
    except:
        return []

def fill_combo(combo, query, placeholder=None, display_col=0):
    """يملأ QComboBox من query — يضيف placeholder اختياري في الأول"""
    combo.blockSignals(True)
    combo.clear()
    if placeholder:
        combo.addItem(placeholder)
    items = load_combo_from_db(query, display_col)
    combo.addItems(items)
    combo.blockSignals(False)

# ── REUSABLE WIDGETS ─────────────────────────────────────────
def make_btn(text, color=ACCENT, w=None, h=36):
    b = QPushButton(text)
    b.setCursor(Qt.PointingHandCursor)
    if w: b.setFixedWidth(w)
    b.setFixedHeight(h)
    b.setFont(QFont("Segoe UI", 9, QFont.Bold))
    b.setStyleSheet(f"""
        QPushButton {{ background:{color}; color:#0A0A0F; border:none; border-radius:8px; padding:0 16px; }}
        QPushButton:hover {{ background:{color}DD; }}
        QPushButton:pressed {{ background:{color}99; }}
        QPushButton:disabled {{ background:{BORDER}; color:{MUTED}; }}
    """)
    return b

def make_input(placeholder="", w=None):
    e = QLineEdit()
    e.setPlaceholderText(placeholder)
    if w: e.setFixedWidth(w)
    e.setFixedHeight(34)
    e.setFont(QFont("Segoe UI", 9))
    e.setStyleSheet(f"""
        QLineEdit {{ background:{SURFACE}; color:{TEXT}; border:1px solid {BORDER};
                     border-radius:7px; padding:0 10px; }}
        QLineEdit:focus {{ border:1px solid {ACCENT}; }}
    """)
    return e

def make_combo(items=None):
    c = QComboBox()
    if items:
        c.addItems(items)
    c.setFixedHeight(34)
    c.setFont(QFont("Segoe UI", 9))
    c.setStyleSheet(f"""
        QComboBox {{ background:{SURFACE}; color:{TEXT}; border:1px solid {BORDER};
                     border-radius:7px; padding:0 10px; }}
        QComboBox:focus {{ border:1px solid {ACCENT}; }}
        QComboBox QAbstractItemView {{ background:{CARD}; color:{TEXT}; border:1px solid {BORDER}; }}
        QComboBox::drop-down {{ border:none; width:24px; }}
    """)
    return c

def make_table():
    t = QTableWidget()
    t.setAlternatingRowColors(True)
    t.setSelectionBehavior(QTableWidget.SelectRows)
    t.setEditTriggers(QTableWidget.NoEditTriggers)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    t.verticalHeader().setVisible(False)
    t.setShowGrid(False)
    t.setFont(QFont("Segoe UI", 9))
    t.setStyleSheet(f"""
        QTableWidget {{ background:{CARD}; alternate-background-color:{SURFACE};
                        color:{TEXT}; border:1px solid {BORDER}; border-radius:10px;
                        outline:none; gridline-color:{BORDER}; }}
        QTableWidget::item {{ padding:10px 14px; border-bottom:1px solid {BORDER}; }}
        QTableWidget::item:selected {{ background:{SEL}; color:{ACCENT}; }}
        QHeaderView::section {{ background:{SURFACE}; color:{MUTED}; border:none;
                                 border-bottom:1px solid {BORDER}; padding:10px 14px;
                                 font-weight:bold; font-size:10px; text-transform:uppercase; }}
    """)
    return t

def fill_table(tbl, rows, cols):
    tbl.clearContents()
    tbl.setColumnCount(len(cols))
    tbl.setHorizontalHeaderLabels(cols)
    tbl.setRowCount(len(rows))
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            item = QTableWidgetItem(str(val) if val is not None else "—")
            item.setTextAlignment(Qt.AlignCenter)
            tbl.setItem(r, c, item)

def section_label(text):
    l = QLabel(text)
    l.setFont(QFont("Segoe UI", 11, QFont.Bold))
    l.setStyleSheet(f"color:{ACCENT}; padding:4px 0;")
    return l

def msg_ok(parent, text):
    QMessageBox.information(parent, "✅ نجاح", text)

def msg_err(parent, text):
    QMessageBox.critical(parent, "❌ خطأ", text)

def confirm(parent, text):
    r = QMessageBox.question(parent, "تأكيد", text,
        QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
    return r == QMessageBox.Yes

# ═══════════════════════════════════════════════════════
# PAGES
# ═══════════════════════════════════════════════════════

class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet(f"background:{BG};")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32,28,32,28); lay.setSpacing(24)

        title = QLabel("لوحة التحكم")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setStyleSheet(f"color:{TEXT};"); title.setAlignment(Qt.AlignRight)
        lay.addWidget(title)

        cards_row = QHBoxLayout(); cards_row.setSpacing(16)
        self.stat_cards = {}
        stats = [
            ("👥","العملاء","SELECT COUNT(*) FROM customer",ACCENT2),
            ("🧑‍💼","الموظفون","SELECT COUNT(*) FROM employee",ACCENT),
            ("📦","المنتجات","SELECT COUNT(*) FROM product",GREEN),
            ("🚚","الموردون","SELECT COUNT(*) FROM supplier","#E0885C"),
            ("💰","إجمالي المبيعات","SELECT COALESCE(SUM(totalamount),0) FROM salesInvoice","#E05C8C"),
        ]
        for icon, label, query, color in stats:
            cards_row.addWidget(self._stat_card(icon, label, query, color))
        lay.addLayout(cards_row)

        low_lbl = section_label("⚠️  منتجات بمخزون منخفض")
        low_lbl.setAlignment(Qt.AlignRight)
        lay.addWidget(low_lbl)
        self.low_tbl = make_table()
        lay.addWidget(self.low_tbl)
        QTimer.singleShot(200, self.refresh)

    def _stat_card(self, icon, label, query, color):
        f = QFrame()
        f.setStyleSheet(f"QFrame{{background:{CARD};border:1px solid {BORDER};border-radius:14px;}}")
        f.setFixedHeight(110)
        v = QVBoxLayout(f); v.setContentsMargins(18,14,18,14)
        top = QHBoxLayout()
        ico = QLabel(icon); ico.setFont(QFont("Segoe UI",22))
        val = QLabel("…"); val.setFont(QFont("Segoe UI",26,QFont.Bold))
        val.setStyleSheet(f"color:{color};")
        top.addWidget(val); top.addStretch(); top.addWidget(ico)
        lbl = QLabel(label); lbl.setFont(QFont("Segoe UI",10))
        lbl.setStyleSheet(f"color:{MUTED};"); lbl.setAlignment(Qt.AlignRight)
        v.addLayout(top); v.addWidget(lbl)
        f._val = val; f._query = query
        self.stat_cards[label] = f
        return f

    def refresh(self):
        for label, card in self.stat_cards.items():
            try:
                rows, _ = db_exec(card._query)
                v = rows[0][0] if rows else 0
                card._val.setText(f"{v:,.0f}" if isinstance(v, float) else str(v))
            except: card._val.setText("—")
        try:
            rows, cols = db_exec("""
                SELECT p.p_name AS المنتج, pv.color AS اللون, pv.size AS الحجم,
                       pv.quntity AS الكمية, pv.min_stok_level AS 'الحد الأدنى'
                FROM productVariant pv JOIN product p ON pv.product_id=p.id
                WHERE pv.quntity <= pv.min_stok_level ORDER BY pv.quntity""")
            fill_table(self.low_tbl, rows, cols)
        except: pass

# ── EMPLOYEES ───────────────────────────────────────────
class EmployeesPage(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32,28,32,28); lay.setSpacing(18)

        hdr = QHBoxLayout()
        t = QLabel("الموظفون"); t.setFont(QFont("Segoe UI",18,QFont.Bold))
        t.setStyleSheet(f"color:{TEXT};")
        hdr.addStretch(); hdr.addWidget(t)
        lay.addLayout(hdr)

        form_card = QFrame()
        form_card.setStyleSheet(f"QFrame{{background:{CARD};border:1px solid {BORDER};border-radius:12px;}}")
        fl = QVBoxLayout(form_card); fl.setContentsMargins(18,14,18,14); fl.setSpacing(10)
        fl.addWidget(section_label("➕ إضافة موظف جديد"))
        row1 = QHBoxLayout(); row1.setSpacing(10)
        self.f_fname = make_input("الاسم الأول")
        self.f_lname = make_input("اسم العائلة")
        self.f_phone = make_input("رقم الهاتف")
        self.f_email = make_input("البريد الإلكتروني")
        for w in [self.f_fname,self.f_lname,self.f_phone,self.f_email]:
            row1.addWidget(w)
        row2 = QHBoxLayout(); row2.setSpacing(10)
        # ✅ ديناميكي من DB
        self.f_role  = make_combo()
        self.f_id    = make_input("رقم الهوية (9 أرقام)")
        self.f_hire  = make_input("تاريخ التوظيف (YYYY-MM-DD)")
        self.f_sal   = make_input("الراتب")
        self.f_hours = make_input("ساعات العمل")
        for w in [self.f_role,self.f_id,self.f_hire,self.f_sal,self.f_hours]:
            row2.addWidget(w)
        btn_row = QHBoxLayout()
        add_btn = make_btn("➕ إضافة", GREEN, 130)
        add_btn.clicked.connect(self.add_emp)
        btn_row.addStretch(); btn_row.addWidget(add_btn)
        fl.addLayout(row1); fl.addLayout(row2); fl.addLayout(btn_row)
        lay.addWidget(form_card)

        act_row = QHBoxLayout(); act_row.setSpacing(10)
        self.edit_id    = make_input("رقم الموظف للتعديل", 160)
        self.edit_field = make_combo(["salary","phone","working_hours","TheRole"])
        self.edit_val   = make_input("القيمة الجديدة", 160)
        upd_btn = make_btn("✏️ تعديل", ACCENT2, 110)
        upd_btn.clicked.connect(self.update_emp)
        self.del_id = make_input("رقم الموظف للحذف", 160)
        del_btn = make_btn("🗑 حذف", RED, 100)
        del_btn.clicked.connect(self.delete_emp)
        act_row.addStretch()
        for w in [self.del_id,del_btn,QLabel(" "),self.edit_id,self.edit_field,self.edit_val,upd_btn]:
            if isinstance(w,QLabel): w.setStyleSheet(f"color:{BORDER};")
            act_row.addWidget(w)
        lay.addLayout(act_row)

        self.tbl = make_table()
        lay.addWidget(self.tbl)
        QTimer.singleShot(200, self.load)

    def load(self):
        fill_combo(self.f_role, QC.COMBO_EMPLOYEE_ROLES)
        try:
            rows,cols = db_exec("SELECT id,first_name,last_name,phone,email,TheRole,salary,working_hours FROM employee ORDER BY id")
            fill_table(self.tbl, rows, cols)
        except Exception as e: msg_err(self, str(e))

    def add_emp(self):
        try:
            db_exec("""INSERT INTO employee (first_name,last_name,phone,email,TheRole,Id_number,hire_date,salary,working_hours)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    [self.f_fname.text(),self.f_lname.text(),self.f_phone.text(),
                     self.f_email.text(),self.f_role.currentText(),self.f_id.text(),
                     self.f_hire.text(),float(self.f_sal.text() or 0),
                     int(self.f_hours.text() or 0)], fetch=False)
            msg_ok(self,"تمت إضافة الموظف بنجاح ✅")
            for w in [self.f_fname,self.f_lname,self.f_phone,self.f_email,self.f_id,self.f_hire,self.f_sal,self.f_hours]:
                w.clear()
            self.load()
        except Exception as e: msg_err(self, str(e))

    def update_emp(self):
        eid = self.edit_id.text().strip()
        field = self.edit_field.currentText()
        val = self.edit_val.text().strip()
        if not eid or not val: return msg_err(self,"أدخل رقم الموظف والقيمة")
        if not confirm(self, f"تعديل {field} للموظف #{eid}؟"): return
        try:
            db_exec(f"UPDATE employee SET {field}=%s WHERE id=%s", [val, eid], fetch=False)
            msg_ok(self,"تم التعديل ✅"); self.load()
        except Exception as e: msg_err(self, str(e))

    def delete_emp(self):
        eid = self.del_id.text().strip()
        if not eid: return msg_err(self,"أدخل رقم الموظف")
        if not confirm(self, f"حذف الموظف #{eid} وكل فواتيره؟"): return
        try:
            db_exec("DELETE FROM salesltem WHERE salesInvoice_id IN (SELECT id FROM salesInvoice WHERE employee_id=%s)",[eid],fetch=False)
            db_exec("DELETE FROM salesInvoice WHERE employee_id=%s",[eid],fetch=False)
            db_exec("DELETE FROM employee WHERE id=%s",[eid],fetch=False)
            msg_ok(self,"تم الحذف ✅"); self.load()
        except Exception as e: msg_err(self, str(e))

# ── CUSTOMERS ───────────────────────────────────────────
class CustomersPage(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32,28,32,28); lay.setSpacing(18)
        t = QLabel("العملاء"); t.setFont(QFont("Segoe UI",18,QFont.Bold))
        t.setStyleSheet(f"color:{TEXT};"); t.setAlignment(Qt.AlignRight)
        lay.addWidget(t)

        form_card = QFrame()
        form_card.setStyleSheet(f"QFrame{{background:{CARD};border:1px solid {BORDER};border-radius:12px;}}")
        fl = QVBoxLayout(form_card); fl.setContentsMargins(18,14,18,14); fl.setSpacing(10)
        fl.addWidget(section_label("➕ إضافة عميل جديد"))
        row1 = QHBoxLayout(); row1.setSpacing(10)
        self.c_name  = make_input("الاسم الكامل")
        self.c_phone = make_input("رقم الهاتف")
        self.c_city  = make_input("المدينة")
        self.c_street= make_input("الشارع")
        # ✅ ديناميكي من DB
        self.c_state = make_combo()
        self.c_date  = make_input("تاريخ الانضمام (YYYY-MM-DD)")
        for w in [self.c_name,self.c_phone,self.c_city,self.c_street,self.c_state,self.c_date]:
            row1.addWidget(w)
        btn_row = QHBoxLayout()
        add_btn = make_btn("➕ إضافة", GREEN, 130)
        add_btn.clicked.connect(self.add_cust)
        btn_row.addStretch(); btn_row.addWidget(add_btn)
        fl.addLayout(row1); fl.addLayout(btn_row)
        lay.addWidget(form_card)

        act = QHBoxLayout(); act.setSpacing(10)
        self.search = make_input("🔍 بحث باسم العميل أو المدينة", 220)
        self.search.textChanged.connect(self.load)
        self.del_id = make_input("رقم العميل للحذف", 160)
        del_btn = make_btn("🗑 حذف", RED, 100)
        del_btn.clicked.connect(self.delete_cust)
        act.addWidget(del_btn); act.addWidget(self.del_id); act.addStretch(); act.addWidget(self.search)
        lay.addLayout(act)

        self.tbl = make_table()
        lay.addWidget(self.tbl)
        QTimer.singleShot(200, self.load)

    def load(self):
        fill_combo(self.c_state, QC.COMBO_CUSTOMER_STATES)
        q = self.search.text().strip()
        try:
            if q:
                rows,cols = db_exec("SELECT * FROM customer WHERE c_name LIKE %s OR city LIKE %s ORDER BY id",[f"%{q}%",f"%{q}%"])
            else:
                rows,cols = db_exec("SELECT * FROM customer ORDER BY id")
            fill_table(self.tbl, rows, cols)
        except Exception as e: msg_err(self, str(e))

    def add_cust(self):
        try:
            db_exec("INSERT INTO customer (c_name,phone,city,street,state,created_at) VALUES (%s,%s,%s,%s,%s,%s)",
                    [self.c_name.text(),self.c_phone.text(),self.c_city.text(),
                     self.c_street.text(),self.c_state.currentText(),self.c_date.text()],fetch=False)
            msg_ok(self,"تمت الإضافة ✅")
            for w in [self.c_name,self.c_phone,self.c_city,self.c_street,self.c_date]: w.clear()
            self.load()
        except Exception as e: msg_err(self, str(e))

    def delete_cust(self):
        cid = self.del_id.text().strip()
        if not cid: return msg_err(self,"أدخل رقم العميل")
        if not confirm(self, f"حذف العميل #{cid}؟"): return
        try:
            db_exec("DELETE FROM salesltem WHERE salesInvoice_id IN (SELECT id FROM salesInvoice WHERE customer_id=%s)",[cid],fetch=False)
            db_exec("DELETE FROM salesInvoice WHERE customer_id=%s",[cid],fetch=False)
            db_exec("DELETE FROM customer WHERE id=%s",[cid],fetch=False)
            msg_ok(self,"تم الحذف ✅"); self.load()
        except Exception as e: msg_err(self, str(e))

# ── PRODUCTS ────────────────────────────────────────────
class ProductsPage(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32,28,32,28); lay.setSpacing(18)
        t = QLabel("المنتجات"); t.setFont(QFont("Segoe UI",18,QFont.Bold))
        t.setStyleSheet(f"color:{TEXT};"); t.setAlignment(Qt.AlignRight)
        lay.addWidget(t)

        form_card = QFrame()
        form_card.setStyleSheet(f"QFrame{{background:{CARD};border:1px solid {BORDER};border-radius:12px;}}")
        fl = QVBoxLayout(form_card); fl.setContentsMargins(18,14,18,14); fl.setSpacing(10)
        fl.addWidget(section_label("➕ إضافة منتج جديد"))
        row1 = QHBoxLayout(); row1.setSpacing(10)
        self.p_name  = make_input("اسم المنتج")
        self.p_brand = make_input("الماركة")
        # ✅ ديناميكي من DB
        self.p_gender = make_combo()
        self.p_cat    = make_combo()
        self.p_desc  = make_input("الوصف")
        for w in [self.p_name,self.p_brand,self.p_gender,self.p_cat,self.p_desc]:
            row1.addWidget(w)
        btn_row = QHBoxLayout()
        add_btn = make_btn("➕ إضافة", GREEN, 130)
        add_btn.clicked.connect(self.add_prod)
        btn_row.addStretch(); btn_row.addWidget(add_btn)
        fl.addLayout(row1); fl.addLayout(btn_row)
        lay.addWidget(form_card)

        act = QHBoxLayout(); act.setSpacing(10)
        self.del_id = make_input("رقم المنتج للحذف", 160)
        del_btn = make_btn("🗑 حذف المنتج وكل متغيراته", RED, 220)
        del_btn.clicked.connect(self.delete_prod)
        act.addWidget(del_btn); act.addWidget(self.del_id); act.addStretch()
        lay.addLayout(act)

        tabs = QTabWidget()
        tabs.setStyleSheet(f"""
            QTabWidget::pane {{background:{CARD};border:1px solid {BORDER};border-radius:10px;}}
            QTabBar::tab {{background:{SURFACE};color:{MUTED};padding:8px 20px;border-radius:7px 7px 0 0;margin-right:4px;}}
            QTabBar::tab:selected {{background:{CARD};color:{ACCENT};font-weight:bold;}}
        """)
        self.tbl_prod = make_table()
        self.tbl_var  = make_table()
        tabs.addTab(self.tbl_prod,"المنتجات")
        tabs.addTab(self.tbl_var, "متغيرات المنتجات")
        lay.addWidget(tabs)
        QTimer.singleShot(200, self.load)

    def load(self):
        fill_combo(self.p_gender, QC.COMBO_PRODUCT_GENDERS)
        # فئات المنتجات: نعرض الاسم بس نحفظ الـ id
        self.p_cat.blockSignals(True)
        self.p_cat.clear()
        self._cat_ids = []
        try:
            rows, _ = db_exec(QC.COMBO_CATEGORIES)
            for row in rows:
                self._cat_ids.append(row[0])
                self.p_cat.addItem(str(row[1]))
        except: pass
        self.p_cat.blockSignals(False)

        try:
            rows,cols = db_exec("""SELECT p.id,p.p_name AS المنتج,p.brand AS الماركة,
                p.gender AS الجنس,c.c_name AS الفئة,p.description AS الوصف
                FROM product p JOIN categorie c ON c.id=p.categorie_id ORDER BY p.id""")
            fill_table(self.tbl_prod, rows, cols)
            rows2,cols2 = db_exec("""SELECT pv.id,p.p_name AS المنتج,pv.color AS اللون,
                pv.size AS الحجم,pv.quntity AS الكمية,pv.cost_price AS 'سعر التكلفة',
                pv.selling_price AS 'سعر البيع',pv.min_stok_level AS 'الحد الأدنى',pv.barcode
                FROM productVariant pv JOIN product p ON p.id=pv.product_id ORDER BY pv.id""")
            fill_table(self.tbl_var, rows2, cols2)
        except Exception as e: msg_err(self, str(e))

    def add_prod(self):
        try:
            cat_idx = self.p_cat.currentIndex()
            cat_id  = self._cat_ids[cat_idx] if self._cat_ids else 1
            db_exec("INSERT INTO product (p_name,brand,gender,categorie_id,description) VALUES (%s,%s,%s,%s,%s)",
                    [self.p_name.text(),self.p_brand.text(),self.p_gender.currentText(),
                     cat_id, self.p_desc.text()],fetch=False)
            msg_ok(self,"تمت الإضافة ✅")
            for w in [self.p_name,self.p_brand,self.p_desc]: w.clear()
            self.load()
        except Exception as e: msg_err(self, str(e))

    def delete_prod(self):
        pid = self.del_id.text().strip()
        if not pid: return msg_err(self,"أدخل رقم المنتج")
        if not confirm(self, f"حذف المنتج #{pid} وكل متغيراته؟"): return
        try:
            db_exec("DELETE FROM salesltem WHERE productVariant_id IN (SELECT id FROM productVariant WHERE product_id=%s)",[pid],fetch=False)
            db_exec("DELETE FROM purchaseItem WHERE product_id=%s",[pid],fetch=False)
            db_exec("DELETE FROM productVariant WHERE product_id=%s",[pid],fetch=False)
            db_exec("DELETE FROM product WHERE id=%s",[pid],fetch=False)
            msg_ok(self,"تم الحذف ✅"); self.load()
        except Exception as e: msg_err(self, str(e))

# ── SUPPLIERS ───────────────────────────────────────────
class SuppliersPage(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32,28,32,28); lay.setSpacing(18)
        t = QLabel("الموردون"); t.setFont(QFont("Segoe UI",18,QFont.Bold))
        t.setStyleSheet(f"color:{TEXT};"); t.setAlignment(Qt.AlignRight)
        lay.addWidget(t)

        form_card = QFrame()
        form_card.setStyleSheet(f"QFrame{{background:{CARD};border:1px solid {BORDER};border-radius:12px;}}")
        fl = QVBoxLayout(form_card); fl.setContentsMargins(18,14,18,14); fl.setSpacing(10)
        fl.addWidget(section_label("➕ إضافة مورد جديد"))
        row1 = QHBoxLayout(); row1.setSpacing(10)
        self.s_name  = make_input("اسم المورد")
        self.s_phone = make_input("رقم الهاتف")
        self.s_email = make_input("البريد الإلكتروني")
        self.s_addr  = make_input("العنوان")
        self.s_date  = make_input("تاريخ التعاقد (YYYY-MM-DD)")
        for w in [self.s_name,self.s_phone,self.s_email,self.s_addr,self.s_date]:
            row1.addWidget(w)
        btn_row = QHBoxLayout()
        add_btn = make_btn("➕ إضافة", GREEN, 130)
        add_btn.clicked.connect(self.add_sup)
        btn_row.addStretch(); btn_row.addWidget(add_btn)
        fl.addLayout(row1); fl.addLayout(btn_row)
        lay.addWidget(form_card)

        act = QHBoxLayout(); act.setSpacing(10)
        self.del_id = make_input("رقم المورد للحذف", 160)
        del_btn = make_btn("🗑 حذف", RED, 100)
        del_btn.clicked.connect(self.delete_sup)
        act.addWidget(del_btn); act.addWidget(self.del_id); act.addStretch()
        lay.addLayout(act)

        self.tbl = make_table()
        lay.addWidget(self.tbl)
        QTimer.singleShot(200, self.load)

    def load(self):
        try:
            rows,cols = db_exec("SELECT * FROM supplier ORDER BY id")
            fill_table(self.tbl, rows, cols)
        except Exception as e: msg_err(self, str(e))

    def add_sup(self):
        try:
            db_exec("INSERT INTO supplier (name,phone,email,address,created_at) VALUES (%s,%s,%s,%s,%s)",
                    [self.s_name.text(),self.s_phone.text(),self.s_email.text(),
                     self.s_addr.text(),self.s_date.text()],fetch=False)
            msg_ok(self,"تمت الإضافة ✅")
            for w in [self.s_name,self.s_phone,self.s_email,self.s_addr,self.s_date]: w.clear()
            self.load()
        except Exception as e: msg_err(self, str(e))

    def delete_sup(self):
        sid = self.del_id.text().strip()
        if not sid: return msg_err(self,"أدخل رقم المورد")
        if not confirm(self, f"حذف المورد #{sid}؟"): return
        try:
            db_exec("DELETE FROM supplier WHERE id=%s",[sid],fetch=False)
            msg_ok(self,"تم الحذف ✅"); self.load()
        except Exception as e: msg_err(self, str(e))

# ── SALES INVOICES ──────────────────────────────────────
class SalesInvoicePage(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32,28,32,28); lay.setSpacing(18)
        t = QLabel("فواتير المبيعات"); t.setFont(QFont("Segoe UI",18,QFont.Bold))
        t.setStyleSheet(f"color:{TEXT};"); t.setAlignment(Qt.AlignRight)
        lay.addWidget(t)

        form_card = QFrame()
        form_card.setStyleSheet(f"QFrame{{background:{CARD};border:1px solid {BORDER};border-radius:12px;}}")
        fl = QVBoxLayout(form_card); fl.setContentsMargins(18,14,18,14); fl.setSpacing(10)
        fl.addWidget(section_label("➕ إضافة فاتورة مبيعات"))
        row1 = QHBoxLayout(); row1.setSpacing(10)
        self.si_date  = make_input("التاريخ (YYYY-MM-DD)")
        self.si_cust  = make_input("رقم العميل")
        self.si_emp   = make_input("رقم الموظف")
        self.si_disc  = make_input("الخصم %")
        self.si_total = make_input("الإجمالي")
        # ✅ ديناميكي من DB
        self.si_pay   = make_combo()
        for w in [self.si_date,self.si_cust,self.si_emp,self.si_disc,self.si_total,self.si_pay]:
            row1.addWidget(w)
        btn_row = QHBoxLayout()
        add_btn = make_btn("➕ إضافة", GREEN, 130)
        add_btn.clicked.connect(self.add_inv)
        btn_row.addStretch(); btn_row.addWidget(add_btn)
        fl.addLayout(row1); fl.addLayout(btn_row)
        lay.addWidget(form_card)

        # ✅ فلتر السنة ديناميكي من DB
        filt = QHBoxLayout(); filt.setSpacing(10)
        lbl = QLabel("فلتر بالسنة:"); lbl.setStyleSheet(f"color:{MUTED};")
        self.f_year = make_combo()
        # ✅ FIX: نربط الـ signal بـ fetch_data فقط، مش load كاملة
        self.f_year.currentTextChanged.connect(self.fetch_data)
        filt.addStretch(); filt.addWidget(lbl); filt.addWidget(self.f_year)
        lay.addLayout(filt)

        self.tbl = make_table()
        lay.addWidget(self.tbl)
        QTimer.singleShot(200, self.load)

    def load(self):
        """تحميل الـ combos مرة وحدة، بعدين جيب البيانات"""
        fill_combo(self.si_pay, QC.COMBO_PAYMENT_METHODS)
        fill_combo(self.f_year, QC.COMBO_YEARS, placeholder="كل السنوات")
        self.fetch_data()

    def fetch_data(self):
        """جيب بيانات الجدول فقط حسب السنة المختارة"""
        yr = self.f_year.currentText()
        try:
            if yr and yr != "كل السنوات":
                rows,cols = db_exec("""SELECT si.id,si.date_s,c.c_name,
                    CONCAT(e.first_name,' ',e.last_name) AS الموظف,
                    si.discount,si.totalamount,si.payment_method
                    FROM salesInvoice si JOIN customer c ON c.id=si.customer_id
                    JOIN employee e ON e.id=si.employee_id
                    WHERE YEAR(si.date_s)=%s ORDER BY si.date_s DESC""",[yr])
            else:
                rows,cols = db_exec("""SELECT si.id,si.date_s,c.c_name,
                    CONCAT(e.first_name,' ',e.last_name) AS الموظف,
                    si.discount,si.totalamount,si.payment_method
                    FROM salesInvoice si JOIN customer c ON c.id=si.customer_id
                    JOIN employee e ON e.id=si.employee_id
                    ORDER BY si.date_s DESC""")
            fill_table(self.tbl, rows, cols)
        except Exception as e: msg_err(self, str(e))

    def add_inv(self):
        try:
            db_exec("""INSERT INTO salesInvoice (date_s,customer_id,employee_id,discount,totalamount,payment_method)
                        VALUES (%s,%s,%s,%s,%s,%s)""",
                    [self.si_date.text(),int(self.si_cust.text()),int(self.si_emp.text()),
                     float(self.si_disc.text() or 0),float(self.si_total.text()),
                     self.si_pay.currentText()],fetch=False)
            msg_ok(self,"تمت الإضافة ✅")
            for w in [self.si_date,self.si_cust,self.si_emp,self.si_disc,self.si_total]: w.clear()
            self.load()
        except Exception as e: msg_err(self, str(e))

# ── PURCHASE INVOICES ───────────────────────────────────
class PurchaseInvoicePage(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32,28,32,28); lay.setSpacing(18)
        t = QLabel("فواتير المشتريات"); t.setFont(QFont("Segoe UI",18,QFont.Bold))
        t.setStyleSheet(f"color:{TEXT};"); t.setAlignment(Qt.AlignRight)
        lay.addWidget(t)

        form_card = QFrame()
        form_card.setStyleSheet(f"QFrame{{background:{CARD};border:1px solid {BORDER};border-radius:12px;}}")
        fl = QVBoxLayout(form_card); fl.setContentsMargins(18,14,18,14); fl.setSpacing(10)
        fl.addWidget(section_label("➕ إضافة فاتورة مشتريات"))
        row1 = QHBoxLayout(); row1.setSpacing(10)
        self.pi_sup   = make_input("رقم المورد")
        self.pi_date  = make_input("التاريخ (YYYY-MM-DD)")
        self.pi_emp   = make_input("رقم الموظف")
        self.pi_total = make_input("الإجمالي")
        for w in [self.pi_sup,self.pi_date,self.pi_emp,self.pi_total]:
            row1.addWidget(w)
        btn_row = QHBoxLayout()
        add_btn = make_btn("➕ إضافة", GREEN, 130)
        add_btn.clicked.connect(self.add_inv)
        btn_row.addStretch(); btn_row.addWidget(add_btn)
        fl.addLayout(row1); fl.addLayout(btn_row)
        lay.addWidget(form_card)

        self.tbl = make_table()
        lay.addWidget(self.tbl)
        QTimer.singleShot(200, self.load)

    def load(self):
        try:
            rows,cols = db_exec("""SELECT pi.id,pi.get_date,s.name AS المورد,
                CONCAT(e.first_name,' ',e.last_name) AS الموظف, pi.total_amount
                FROM purchaseinvoice pi JOIN supplier s ON s.id=pi.supplier_id
                JOIN employee e ON e.id=pi.employee_id ORDER BY pi.get_date DESC""")
            fill_table(self.tbl, rows, cols)
        except Exception as e: msg_err(self, str(e))

    def add_inv(self):
        try:
            db_exec("INSERT INTO purchaseinvoice (supplier_id,get_date,employee_id,total_amount) VALUES (%s,%s,%s,%s)",
                    [int(self.pi_sup.text()),self.pi_date.text(),
                     int(self.pi_emp.text()),float(self.pi_total.text())],fetch=False)
            msg_ok(self,"تمت الإضافة ✅")
            for w in [self.pi_sup,self.pi_date,self.pi_emp,self.pi_total]: w.clear()
            self.load()
        except Exception as e: msg_err(self, str(e))

# ── REPORTS ─────────────────────────────────────────────
class ReportsPage(QWidget):
    # تقارير ثابتة بدون input
    STATIC_REPORTS = [
        ("🏆 أكثر المنتجات مبيعاً",   QC.Q29_PRODUCT_SALES),
        ("👑 أكثر العملاء شراءً",      QC.Q30_CUSTOMERS_BY_QTY),
        ("⭐ أداء الموظفين",            QC.Q28_EMPLOYEE_PERFORMANCE),
        ("💰 مبيعات vs مشتريات",       QC.Q15_SALES_VS_PURCHASES),
        ("📦 مشتريات لكل مورد",        QC.Q34_SUPPLIER_PURCHASE_QTY),
        ("💡 ربح كل وحدة",             QC.Q31_PROFIT_PER_UNIT),
        ("🥇 أكثر متغير مبيعاً",       QC.Q16_BEST_SELLING_VARIANT),
        ("🌟 أفضل عميل",               QC.Q26_BEST_CUSTOMERS),
        ("⚠️ مخزون منخفض",            QC.Q27_LOW_STOCK),
        ("🏙️ عملاء نفس المدينة",      QC.Q32_SAME_CITY_CUSTOMERS),
        ("💎 عملاء VIP",               QC.Q33_VIP_CUSTOMERS),
        ("🔑 موظفون لديهم حسابات",     QC.Q36_EMPLOYEES_WITH_ACCOUNTS),
        ("📦 المنتجات المتوفرة",        QC.Q6_IN_STOCK),
        ("📋 كل المنتجات",             QC.Q7_ALL_PRODUCTS),
    ]

    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32,28,32,28); lay.setSpacing(16)
        t = QLabel("التقارير"); t.setFont(QFont("Segoe UI",18,QFont.Bold))
        t.setStyleSheet(f"color:{TEXT};"); t.setAlignment(Qt.AlignRight)
        lay.addWidget(t)

        tabs = QTabWidget()
        tabs.setStyleSheet(f"""
            QTabWidget::pane {{background:{CARD};border:1px solid {BORDER};border-radius:10px;}}
            QTabBar::tab {{background:{SURFACE};color:{MUTED};padding:8px 18px;border-radius:7px 7px 0 0;margin-right:4px;}}
            QTabBar::tab:selected {{background:{CARD};color:{ACCENT};font-weight:bold;}}
        """)

        # ── تاب 1: تقارير ثابتة ──
        static_w = QWidget()
        sv = QVBoxLayout(static_w); sv.setContentsMargins(12,12,12,12); sv.setSpacing(10)
        # أزرار في صفين
        row1 = QHBoxLayout(); row1.setSpacing(8); row1.addStretch()
        row2 = QHBoxLayout(); row2.setSpacing(8); row2.addStretch()
        for i,(label,_) in enumerate(self.STATIC_REPORTS):
            b = make_btn(label, ACCENT2 if i%2==0 else ACCENT, h=32)
            b.clicked.connect(lambda _,idx=i: self.run_static(idx))
            (row1 if i < 7 else row2).addWidget(b)
        sv.addLayout(row1); sv.addLayout(row2)
        self.static_tbl = make_table()
        sv.addWidget(self.static_tbl)
        tabs.addTab(static_w, "📊 تقارير ثابتة")

        # ── تاب 2: فواتير مبيعات لعميل ──
        cust_w = QWidget()
        cv = QVBoxLayout(cust_w); cv.setContentsMargins(16,16,16,16); cv.setSpacing(12)
        cv.addWidget(section_label("🔍 فواتير المبيعات لعميل محدد"))
        cr = QHBoxLayout(); cr.setSpacing(10)
        lbl = QLabel("اختر العميل:"); lbl.setStyleSheet(f"color:{MUTED};")
        self.cust_combo = make_combo()
        run_btn = make_btn("🔍 بحث", ACCENT, 100)
        run_btn.clicked.connect(self.run_by_customer)
        cr.addStretch(); cr.addWidget(lbl); cr.addWidget(self.cust_combo); cr.addWidget(run_btn)
        cv.addLayout(cr)
        self.cust_tbl = make_table()
        cv.addWidget(self.cust_tbl)
        tabs.addTab(cust_w, "👥 فواتير عميل")

        # ── تاب 3: أرباح سنة ──
        year_w = QWidget()
        yv = QVBoxLayout(year_w); yv.setContentsMargins(16,16,16,16); yv.setSpacing(12)
        yv.addWidget(section_label("💰 أرباح سنة محددة"))
        yr = QHBoxLayout(); yr.setSpacing(10)
        lbl2 = QLabel("اختر السنة:"); lbl2.setStyleSheet(f"color:{MUTED};")
        self.year_combo = make_combo()
        run_yr = make_btn("📊 عرض", ACCENT, 100)
        run_yr.clicked.connect(self.run_by_year)
        yr.addStretch(); yr.addWidget(lbl2); yr.addWidget(self.year_combo); yr.addWidget(run_yr)
        yv.addLayout(yr)
        self.year_tbl = make_table()
        yv.addWidget(self.year_tbl)
        tabs.addTab(year_w, "📅 أرباح سنة")

        # ── تاب 4: فلتر المنتجات ──
        prod_w = QWidget()
        pv2 = QVBoxLayout(prod_w); pv2.setContentsMargins(16,16,16,16); pv2.setSpacing(12)
        pv2.addWidget(section_label("🔍 تصفية المنتجات حسب الجنس والفئة"))
        pr = QHBoxLayout(); pr.setSpacing(10)
        lbl3 = QLabel("الجنس:"); lbl3.setStyleSheet(f"color:{MUTED};")
        self.gender_combo = make_combo()
        lbl4 = QLabel("الفئة:"); lbl4.setStyleSheet(f"color:{MUTED};")
        self.cat_combo = make_combo()
        run_pr = make_btn("🔍 بحث", ACCENT, 100)
        run_pr.clicked.connect(self.run_filter_products)
        pr.addStretch(); pr.addWidget(lbl3); pr.addWidget(self.gender_combo)
        pr.addWidget(lbl4); pr.addWidget(self.cat_combo); pr.addWidget(run_pr)
        pv2.addLayout(pr)
        self.prod_tbl = make_table()
        pv2.addWidget(self.prod_tbl)
        tabs.addTab(prod_w, "🧥 فلتر منتجات")

        # ── تاب 5: راتب بالساعة حسب الدور ──
        sal_w = QWidget()
        salv = QVBoxLayout(sal_w); salv.setContentsMargins(16,16,16,16); salv.setSpacing(12)
        salv.addWidget(section_label("💵 الراتب بالساعة حسب الدور الوظيفي"))
        sr = QHBoxLayout(); sr.setSpacing(10)
        lbl5 = QLabel("الدور:"); lbl5.setStyleSheet(f"color:{MUTED};")
        self.role_combo = make_combo()
        run_sal = make_btn("📊 عرض", ACCENT, 100)
        run_sal.clicked.connect(self.run_salary_per_hour)
        sr.addStretch(); sr.addWidget(lbl5); sr.addWidget(self.role_combo); sr.addWidget(run_sal)
        salv.addLayout(sr)
        self.sal_tbl = make_table()
        salv.addWidget(self.sal_tbl)
        tabs.addTab(sal_w, "💵 راتب بالساعة")

        lay.addWidget(tabs)
        QTimer.singleShot(200, self.load_combos)

    def load_combos(self):
        fill_combo(self.cust_combo,   QC.COMBO_CUSTOMERS,    display_col=1)
        fill_combo(self.year_combo,   QC.COMBO_YEARS)
        fill_combo(self.gender_combo, QC.COMBO_PRODUCT_GENDERS)
        fill_combo(self.cat_combo,    QC.COMBO_CATEGORIES,   display_col=1)
        fill_combo(self.role_combo,   QC.COMBO_EMPLOYEE_ROLES)

    def run_static(self, idx):
        try:
            rows,cols = db_exec(self.STATIC_REPORTS[idx][1])
            fill_table(self.static_tbl, rows, cols)
        except Exception as e: msg_err(self, str(e))

    def run_by_customer(self):
        idx = self.cust_combo.currentIndex()
        try:
            rows2, _ = db_exec(QC.COMBO_CUSTOMERS)
            cid = rows2[idx][0]
            rows,cols = db_exec(QC.Q10_SALES_BY_CUSTOMER, [cid])
            fill_table(self.cust_tbl, rows, cols)
        except Exception as e: msg_err(self, str(e))

    def run_by_year(self):
        yr = self.year_combo.currentText()
        if not yr: return
        try:
            rows,cols = db_exec(QC.Q14_PROFIT_BY_YEAR, [yr, f"{yr}%"])
            fill_table(self.year_tbl, rows, cols)
        except Exception as e: msg_err(self, str(e))

    def run_filter_products(self):
        gender = self.gender_combo.currentText()
        cat    = self.cat_combo.currentText()
        if not gender or not cat: return
        try:
            rows,cols = db_exec(QC.Q13_FILTER_PRODUCTS, [gender, cat])
            fill_table(self.prod_tbl, rows, cols)
        except Exception as e: msg_err(self, str(e))

    def run_salary_per_hour(self):
        role = self.role_combo.currentText()
        if not role: return
        try:
            rows,cols = db_exec(QC.Q35_SALARY_PER_HOUR_BY_ROLE, [role])
            fill_table(self.sal_tbl, rows, cols)
        except Exception as e: msg_err(self, str(e))

# ── NAV BUTTON ──────────────────────────────────────────
class NavBtn(QPushButton):
    def __init__(self, icon, text):
        super().__init__(f"  {icon}  {text}")
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(46)
        self.setFont(QFont("Segoe UI", 10))
        self.setLayoutDirection(Qt.RightToLeft)
        self.setStyleSheet(f"""
            QPushButton {{ background:transparent; color:{MUTED}; border:none;
                           border-radius:10px; padding:0 16px; text-align:right; }}
            QPushButton:hover {{ background:{HOVER}; color:{TEXT}; }}
            QPushButton:checked {{ background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 {ACCENT}22, stop:1 {ACCENT}08);
                color:{ACCENT}; font-weight:bold;
                border-left:3px solid {ACCENT}; }}
        """)

# ── MAIN WINDOW ─────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smart Clothing Store")
        self.setMinimumSize(1200,720)
        self.resize(1440,860)
        self.setStyleSheet(GLOBAL_SS)
        self._build()

    def _build(self):
        root = QWidget(); self.setCentralWidget(root)
        hl = QHBoxLayout(root); hl.setContentsMargins(0,0,0,0); hl.setSpacing(0)

        sb = QWidget(); sb.setFixedWidth(240)
        sb.setStyleSheet(f"background:{SURFACE}; border-right:1px solid {BORDER};")
        sv = QVBoxLayout(sb); sv.setContentsMargins(12,20,12,20); sv.setSpacing(4)

        logo_frame = QFrame()
        logo_frame.setStyleSheet("background:transparent; border:none;")
        lf = QVBoxLayout(logo_frame); lf.setContentsMargins(12,0,12,16)
        l1 = QLabel("Clothing Storepy"); l1.setFont(QFont("Segoe UI",15,QFont.Bold))
        l1.setStyleSheet(f"color:{ACCENT};"); l1.setAlignment(Qt.AlignRight)
        l2 = QLabel("نظام إدارة المتجر"); l2.setFont(QFont("Segoe UI",8))
        l2.setStyleSheet(f"color:{MUTED};"); l2.setAlignment(Qt.AlignRight)
        lf.addWidget(l1); lf.addWidget(l2)
        sv.addWidget(logo_frame)

        sep = QFrame(); sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"color:{BORDER}; margin:0 4px 12px 4px;")
        sv.addWidget(sep)

        pages_data = [
            ("🏠","لوحة التحكم", DashboardPage),
            ("📦","المنتجات",    ProductsPage),
            ("👥","العملاء",     CustomersPage),
            ("🧑‍💼","الموظفون",  EmployeesPage),
            ("🚚","الموردون",    SuppliersPage),
            ("📄","فواتير البيع",SalesInvoicePage),
            ("📋","فواتير الشراء",PurchaseInvoicePage),
            ("📊","التقارير",    ReportsPage),
        ]

        self.stack = QStackedWidget()
        self.nav_btns = []
        self._pages = []

        for icon,name,PageClass in pages_data:
            btn = NavBtn(icon, name)
            btn.clicked.connect(lambda _,i=len(self._pages): self._switch(i))
            sv.addWidget(btn)
            self.nav_btns.append(btn)
            self._pages.append(PageClass())
            self.stack.addWidget(self._pages[-1])

        sv.addStretch()
        ver = QLabel("v2.0 — Smart Store"); ver.setFont(QFont("Segoe UI",7))
        ver.setStyleSheet(f"color:{MUTED};"); ver.setAlignment(Qt.AlignCenter)
        sv.addWidget(ver)

        scroll = QScrollArea(); scroll.setWidget(sb)
        scroll.setFixedWidth(240); scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet(f"background:{SURFACE}; border:none;")

        hl.addWidget(scroll)
        hl.addWidget(self.stack)
        self._switch(0)

    def _switch(self, idx):
        for i,b in enumerate(self.nav_btns): b.setChecked(i==idx)
        self.stack.setCurrentIndex(idx)

def main():
    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.RightToLeft)
    app.setStyle("Fusion")
    pal = QPalette()
    for role,color in [
        (QPalette.Window,BG),(QPalette.WindowText,TEXT),(QPalette.Base,CARD),
        (QPalette.AlternateBase,SURFACE),(QPalette.Text,TEXT),(QPalette.Button,SURFACE),
        (QPalette.ButtonText,TEXT),(QPalette.Highlight,ACCENT),(QPalette.HighlightedText,"#0A0A0F"),
    ]: pal.setColor(role, QColor(color))
    app.setPalette(pal)

    try:
        w = MainWindow()
        w.show()
    except Exception as e:
        traceback.print_exc()
        err_box = QMessageBox()
        err_box.setIcon(QMessageBox.Critical)
        err_box.setWindowTitle("❌ خطأ في التشغيل")
        err_box.setText(f"تعذّر تشغيل التطبيق:\n\n{e}")
        err_box.exec_()
        sys.exit(1)

    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
