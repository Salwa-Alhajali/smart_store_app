"""
queries_config.py
─────────────────
كل الـ queries مركّزة هنا. عدّل SQL بدون ما تلمس smart_store_app.py

أنواع الـ queries:
  - STATIC  : تشتغل مباشرة بدون input
  - DYNAMIC : تحتاج params من المستخدم (tuple)
  - COMBO   : تملأ dropdown من DB
"""

# ═══════════════════════════════════════════════════════
# COMBO QUERIES — تملأ الـ dropdowns ديناميكياً
# ═══════════════════════════════════════════════════════

COMBO_YEARS = """
    SELECT DISTINCT YEAR(date_s)
    FROM salesInvoice
    ORDER BY YEAR(date_s) DESC
"""

COMBO_PURCHASE_YEARS = """
    SELECT DISTINCT YEAR(get_date)
    FROM purchaseinvoice
    ORDER BY YEAR(get_date) DESC
"""

COMBO_EMPLOYEE_ROLES = """
    SELECT DISTINCT TheRole FROM employee ORDER BY TheRole
"""

COMBO_PAYMENT_METHODS = """
    SELECT DISTINCT payment_method FROM salesInvoice ORDER BY payment_method
"""

COMBO_CUSTOMER_STATES = """
    SELECT DISTINCT state FROM customer ORDER BY state
"""

COMBO_PRODUCT_GENDERS = """
    SELECT DISTINCT gender FROM product ORDER BY gender
"""

COMBO_CATEGORIES = """
    SELECT id, c_name FROM categorie ORDER BY c_name
"""

COMBO_CUSTOMERS = """
    SELECT id, c_name FROM customer ORDER BY c_name
"""

COMBO_EMPLOYEES = """
    SELECT id, CONCAT(first_name,' ',last_name) FROM employee ORDER BY first_name
"""

COMBO_SUPPLIERS = """
    SELECT id, name FROM supplier ORDER BY name
"""

# ═══════════════════════════════════════════════════════
# STATIC QUERIES — لا تحتاج input
# ═══════════════════════════════════════════════════════

# Q1 — عدد الموردين
Q1_SUPPLIER_COUNT = "SELECT COUNT(id) AS عدد_الموردين FROM supplier"

# Q2 — عدد العملاء
Q2_CUSTOMER_COUNT = "SELECT COUNT(id) AS عدد_العملاء FROM customer"

# Q3 — عدد الموظفين
Q3_EMPLOYEE_COUNT = "SELECT COUNT(id) AS عدد_الموظفين FROM employee"

# Q4 — عدد المنتجات
Q4_PRODUCT_COUNT = "SELECT COUNT(id) AS عدد_المنتجات FROM product"

# Q5 — الأرباح الإجمالية (مشتريات - مبيعات)
Q5_TOTAL_PROFIT = """
    SELECT
        (SELECT SUM(total_amount) FROM purchaseinvoice) AS إجمالي_المشتريات,
        (SELECT SUM(totalamount)  FROM salesInvoice)    AS إجمالي_المبيعات,
        (SELECT SUM(totalamount)  FROM salesInvoice) -
        (SELECT SUM(total_amount) FROM purchaseinvoice) AS صافي_الربح
"""

# Q6 — المنتجات المتوفرة في المخزن (فوق الحد الأدنى)
Q6_IN_STOCK = """
    SELECT p.id, p.p_name AS المنتج, pv.color AS اللون,
           pv.size AS الحجم, pv.quntity AS الكمية
    FROM product p JOIN productVariant pv ON p.id = pv.product_id
    WHERE pv.quntity >= pv.min_stok_level
"""

# Q7 — جميع المنتجات مع متغيراتها
Q7_ALL_PRODUCTS = """
    SELECT p.id, p.p_name AS المنتج, pv.color AS اللون,
           pv.size AS الحجم, pv.quntity AS الكمية
    FROM product p JOIN productVariant pv ON p.id = pv.product_id
"""

# Q8 — جميع الموظفين
Q8_ALL_EMPLOYEES = "SELECT * FROM employee ORDER BY id"

# Q11 — جميع فواتير المشتريات
Q11_ALL_PURCHASE_INVOICES = "SELECT * FROM purchaseinvoice ORDER BY get_date DESC"

# Q12 — جميع الموردين
Q12_ALL_SUPPLIERS = "SELECT * FROM supplier ORDER BY id"

# Q15 — مقارنة إجمالي المبيعات والمشتريات
Q15_SALES_VS_PURCHASES = """
    SELECT
        (SELECT SUM(total_amount) FROM purchaseinvoice) AS إجمالي_المشتريات,
        (SELECT SUM(totalamount)  FROM salesInvoice)    AS إجمالي_المبيعات
"""

# Q16 — أكثر متغير منتج مبيعاً
Q16_BEST_SELLING_VARIANT = """
    WITH sub AS (
        SELECT productVariant_id, SUM(total_price) AS total
        FROM salesltem GROUP BY productVariant_id
    ),
    max_total AS (SELECT MAX(total) AS max_valu FROM sub)
    SELECT DISTINCT pv.barcode, p.p_name AS المنتج, p.brand AS الماركة,
           p.gender AS الجنس, pv.color AS اللون, pv.quntity AS الكمية,
           pv.size AS الحجم, pv.cost_price AS 'سعر التكلفة',
           pv.selling_price AS 'سعر البيع', max_valu AS 'إجمالي المبيعات'
    FROM product p
    JOIN productVariant pv ON p.id = pv.product_id
    JOIN salesltem si ON pv.id = si.productVariant_id
    JOIN sub ON sub.productVariant_id = pv.id
    RIGHT JOIN max_total ON sub.total = max_total.max_valu
    WHERE sub.productVariant_id = pv.id
"""

# Q26 — أكثر العملاء شراءً
Q26_BEST_CUSTOMERS = """
    WITH sum_product AS (
        SELECT si.customer_id, SUM(st.quntity) AS total_qty
        FROM salesInvoice si JOIN salesltem st ON si.id = st.salesInvoice_id
        GROUP BY si.customer_id
    ),
    pc AS (SELECT MAX(total_qty) AS max_val FROM sum_product)
    SELECT DISTINCT c.id AS 'رقم العميل', c.c_name AS العميل,
           total_qty AS 'الكمية المشتراة'
    FROM customer c
    JOIN salesInvoice si ON c.id = si.customer_id
    JOIN sum_product sp ON si.customer_id = sp.customer_id, pc
    WHERE pc.max_val = total_qty
"""

# Q27 — المخزون المنخفض
Q27_LOW_STOCK = """
    SELECT p.p_name AS المنتج, pv.color AS اللون, pv.size AS الحجم,
           pv.quntity AS الكمية, pv.min_stok_level AS 'الحد الأدنى'
    FROM productVariant pv JOIN product p ON pv.product_id = p.id
    WHERE pv.quntity <= pv.min_stok_level
    ORDER BY pv.quntity
"""

# Q28 — أداء الموظفين
Q28_EMPLOYEE_PERFORMANCE = """
    SELECT e.id AS 'رقم الموظف',
           CONCAT(e.first_name,' ',e.last_name) AS الموظف,
           e.TheRole AS الدور,
           COUNT(si.id) AS 'عدد الفواتير',
           COALESCE(SUM(si.totalamount), 0) AS 'إجمالي المبيعات'
    FROM employee e LEFT JOIN salesInvoice si ON si.employee_id = e.id
    GROUP BY e.id ORDER BY SUM(si.totalamount) DESC
"""

# Q29 — مبيعات المنتجات
Q29_PRODUCT_SALES = """
    SELECT p.id AS 'رقم المنتج', p.p_name AS المنتج,
           SUM(st.total_price) AS 'إجمالي المبيعات'
    FROM salesltem st
    JOIN productVariant pv ON st.productVariant_id = pv.id
    JOIN product p ON pv.product_id = p.id
    GROUP BY p.id, p.p_name ORDER BY SUM(st.total_price) DESC
"""

# Q30 — العملاء حسب الكمية المشتراة
Q30_CUSTOMERS_BY_QTY = """
    SELECT si.customer_id AS 'رقم العميل',
           c.c_name AS العميل,
           SUM(st.quntity) AS 'إجمالي الكميات'
    FROM salesInvoice si
    JOIN salesltem st ON si.id = st.salesInvoice_id
    JOIN customer c ON c.id = si.customer_id
    GROUP BY si.customer_id, c.c_name
    ORDER BY SUM(st.quntity) DESC
"""

# Q31 — ربح كل وحدة مباعة
Q31_PROFIT_PER_UNIT = """
    SELECT DISTINCT p.p_name AS المنتج, pv.color AS اللون, pv.size AS الحجم,
           pv.selling_price AS 'سعر البيع', pv.cost_price AS 'سعر التكلفة',
           (pv.selling_price - pv.cost_price) AS 'ربح الوحدة'
    FROM salesltem st
    JOIN productVariant pv ON st.productVariant_id = pv.id
    JOIN product p ON pv.product_id = p.id
    ORDER BY (pv.selling_price - pv.cost_price) DESC
"""

# Q32 — العملاء في نفس المدينة
Q32_SAME_CITY_CUSTOMERS = """
    SELECT c.c_name AS العميل, c.phone AS الهاتف,
           c.city AS المدينة, c.street AS الشارع
    FROM customer c, customer c1
    WHERE c.city = c1.city AND c.id != c1.id
    ORDER BY c.city
"""

# Q33 — عملاء VIP فقط
Q33_VIP_CUSTOMERS = """
    SELECT c_name AS العميل, phone AS الهاتف,
           city AS المدينة, street AS الشارع, state AS الحالة
    FROM customer WHERE state = 'VIP'
"""

# Q34 — كميات الشراء لكل مورد
Q34_SUPPLIER_PURCHASE_QTY = """
    SELECT s.name AS المورد, SUM(pt.quntity) AS 'إجمالي الكميات'
    FROM supplier s
    JOIN purchaseinvoice pi ON s.id = pi.supplier_id
    JOIN purchaseItem pt ON pt.purchaselnvoice_id = pi.id
    GROUP BY s.name ORDER BY SUM(pt.quntity) DESC
"""

# Q36 — الموظفون الذين لديهم حسابات
Q36_EMPLOYEES_WITH_ACCOUNTS = """
    SELECT e.id AS 'رقم الموظف', e.first_name AS الاسم, e.TheRole AS الدور
    FROM employee e
    WHERE e.id IN (SELECT employee_id FROM UserAccount)
"""

# ═══════════════════════════════════════════════════════
# DYNAMIC QUERIES — تحتاج params من المستخدم (%s)
# ═══════════════════════════════════════════════════════

# Q9 — فواتير المشتريات لسنة محددة (param: سنة مثل 2023)
Q9_PURCHASE_INVOICES_BY_YEAR = """
    SELECT * FROM purchaseinvoice
    WHERE get_date LIKE %s
    ORDER BY get_date DESC
"""
# الاستخدام: db_exec(Q9_PURCHASE_INVOICES_BY_YEAR, ['2023%'])

# Q10 — فواتير المبيعات لعميل محدد (param: customer_id)
Q10_SALES_BY_CUSTOMER = """
    SELECT si.id AS 'رقم الفاتورة', si.date_s AS التاريخ,
           c.c_name AS العميل, si.payment_method AS 'طريقة الدفع',
           si.discount AS الخصم, si.totalamount AS الإجمالي
    FROM salesInvoice si JOIN customer c ON c.id = si.customer_id
    WHERE c.id = %s
    ORDER BY si.date_s DESC
"""
# الاستخدام: db_exec(Q10_SALES_BY_CUSTOMER, [customer_id])

# Q13 — تصفية المنتجات حسب الجنس والفئة (params: gender, category_name)
Q13_FILTER_PRODUCTS = """
    SELECT p.p_name AS المنتج, p.brand AS الماركة, p.gender AS الجنس,
           c.c_name AS الفئة, pv.color AS اللون, pv.quntity AS الكمية,
           pv.barcode, pv.size AS الحجم, pv.cost_price AS 'سعر التكلفة',
           pv.selling_price AS 'سعر البيع', pv.min_stok_level AS 'الحد الأدنى'
    FROM productVariant pv
    JOIN product p ON p.id = pv.product_id
    JOIN categorie c ON c.id = p.categorie_id
    WHERE p.gender = %s AND c.c_name = %s
"""
# الاستخدام: db_exec(Q13_FILTER_PRODUCTS, ['F', 'Shirts'])

# Q14 — أرباح سنة محددة (param: سنة مثل 2023)
Q14_PROFIT_BY_YEAR = """
    SELECT SUM(totalamount) AS الأرباح, %s AS السنة
    FROM salesInvoice WHERE date_s LIKE %s
"""
# الاستخدام: db_exec(Q14_PROFIT_BY_YEAR, ['2023', '2023%'])

# Q21 — تسجيل دخول المدير (params: employee_id, password)
Q21_MANAGER_LOGIN = """
    SELECT uc.username, uc.password, e.id AS 'رقم الموظف'
    FROM UserAccount uc
    JOIN employee e ON e.id = uc.employee_id
    WHERE e.TheRole = 'Manager'
      AND e.id = %s
      AND uc.password = %s
"""
# الاستخدام: db_exec(Q21_MANAGER_LOGIN, [emp_id, password])

# Q35 — الراتب بالساعة حسب الدور (param: TheRole مثل 'Manager')
Q35_SALARY_PER_HOUR_BY_ROLE = """
    SELECT first_name AS الاسم,
           salary / working_hours AS 'الراتب بالساعة',
           TheRole AS الدور
    FROM employee WHERE TheRole = %s
"""
# الاستخدام: db_exec(Q35_SALARY_PER_HOUR_BY_ROLE, ['Manager'])

# Q_SALES_BY_YEAR — فواتير المبيعات لسنة محددة (param: سنة)
Q_SALES_BY_YEAR = """
    SELECT si.id, si.date_s AS التاريخ, c.c_name AS العميل,
           CONCAT(e.first_name,' ',e.last_name) AS الموظف,
           si.discount AS الخصم, si.totalamount AS الإجمالي,
           si.payment_method AS 'طريقة الدفع'
    FROM salesInvoice si
    JOIN customer c ON c.id = si.customer_id
    JOIN employee e ON e.id = si.employee_id
    WHERE YEAR(si.date_s) = %s
    ORDER BY si.date_s DESC
"""
# الاستخدام: db_exec(Q_SALES_BY_YEAR, [2023])
