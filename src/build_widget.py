#!/usr/bin/env python3
"""
Vondera Companion Team Builder
Generates self-contained dist/Vondera_Companion.html from shared_docs/, config/, assets/, and src/widget_template.html.
Strictly excludes any personal local machine paths (/home/zey/) or expired seasonal promos.
"""
from datetime import datetime
import json
from pathlib import Path
import re
import sys
import urllib.parse

APP_DIR = Path(__file__).resolve().parent.parent
SHARED_DIR = APP_DIR / "shared_docs"
ASSETS_DIR = APP_DIR / "assets"
CONFIG_DIR = APP_DIR / "config"
SRC_DIR = APP_DIR / "src"
DIST_DIR = APP_DIR / "dist"

TEMPLATE_PATH = SRC_DIR / "widget_template.html"
OUT_HTML = DIST_DIR / "Vondera_Companion.html"
TEAM_PACK_PATH = CONFIG_DIR / "team_pack.json"
LOGO_URI_PATH = ASSETS_DIR / "logo_data_uri.txt"

FOLDER_META = {
    "01_PDF_Decks": ("عروض التجار والمميزات (PDF)", "📘", "عروض PDF عربي وإنجليزي الرسمية للتجار"),
    "02_Playbooks_Excel": ("أدلة المبيعات والمقارنات (Excel)", "📊", "أدلة السيلز، المنافسين، وبلاي بوك الميديا بايرز"),
    "03_Knowledge_Modules": ("قاعدة المعرفة التقنية (15 ملف)", "🧠", "توثيق الداشبورد الكامل، الشحن، VPay، والتقرير الشامل"),
    "04_Videos": ("فيديوهات الفريق المحلية", "🎬", "ملفات الفيديو المحلية لو متاحة مع التيم"),
    "05_VPAL_Official_Kit": ("مكتبة فونديرا الرسمية 2026 (30 ملف)", "📦", "كل عروض الأسعار، تدقيق قمرة، وبلاي بوك السيلز 2026"),
    "root": ("كتالوج الفيديوهات والملفات العامة", "📁", "كتالوج الكابشنات العام وأي ملفات مساعدة"),
}

MODULES_META = [
    ("01-orders.md", "دورة حياة الأوردرات وحماية الـ COD", "البيع والتشغيل", "/dashboard/orders",
     "9 حالات طلب، Trust Score (0–100)، الهاتف البديل، وتأكيد الواتساب.",
     "تخفيض المرتجع من ~18-25% لأقل من 6% قبل طباعة البوليصة."),
    ("02-products-inventory.md", "المنتجات، الفاريانت، والمخزون", "البيع والتشغيل", "/dashboard/products",
     "متغيرات متعددة، Group Bundles، خصومات كمية، ومخزون لحظي.",
     "رفع متوسط السلة (AOV) ومنع بيع المقاسات المخلصة."),
    ("09-shipping-couriers.md", "شركات الشحن، البوالص، و27 محافظة", "البيع والتشغيل", "/dashboard/orders/couriers",
     "ربط بوسطة ووينجز وتوربو و50+ شركة شحن وتسعير 27 محافظة.",
     "إلغاء النسخ اليدوي لعناوين العملاء وتوفير ساعات يومياً."),
    ("03-customers.md", "إدارة العملاء وملفات الـ VIP (CRM)", "البيع والتشغيل", "/dashboard/customers",
     "10 مؤشرات LTV، حظر أرقام السبام، وتصدير قوائم المشتركين.",
     "إعادة البيع للعميل الحالي أرخص 5 مرات من إعلان جديد."),
    ("08-payments-vpay.md", "بوابة الدفع VPay والعربون والتحصيل", "الدفع والتسويق", "/dashboard/vpay",
     "تفعيل بالبطاقة الشخصية بدون سجل: فيزا/ميزة، محافظ، تقسيط، وعربون.",
     "كاش فلو خلال 48 ساعة بدل انتظار شركات الشحن أسبوعين."),
    ("05-website-themes-funnels.md", "القوالب، منشئ الصفحات، والفانلز", "الدفع والتسويق", "/dashboard/store-design",
     "ثيمات Prestige/Onyx، محرر سحب وإفلات، VFunnel، ودعم Liquid.",
     "زيادة معدل التحويل (CVR) وتقليل الـ CPA للميديا بايرز."),
    ("06-marketing-pixels.md", "التسويق، Meta CAPI، وكتالوجات XML", "الدفع والتسويق", "/dashboard/marketing/campaigns",
     "ربط Pixel + Server-Side CAPI (جودة EMQ 9.1/10) وكتالوجات XML.",
     "استرجاع +35% من إشارات الشراء الضائعة بسبب iOS."),
    ("07-discounts-coupons.md", "الخصومات، الكوبونات، والدفع المسبق", "الدفع والتسويق", "/dashboard/discount-codes",
     "خصم % أو مبلغ، شحن مجاني، BXGY، وقصر الكوبون على VPay فقط.",
     "تحويل عملاء الكاش للدفع المسبق وتقليل رفض الاستلام."),
    ("00-sitemap.md", "خريطة لوحة التحكم والنظام كاملة", "الإدارة والأمان", "/dashboard",
     "هيكلة SPA بـ 15 قسم، بحث Ctrl+K، عربي RTL/إنجليزي، وضع ليلي.",
     "كل أدوات البيع والشحن والدفع والتقارير في شاشة واحدة."),
    ("04-reports-analytics.md", "التقارير، صافي الربح، وذكاء الأعمال", "الإدارة والأمان", "/dashboard/statistics/overview",
     "صافي الربح الحقيقي، تقييم شركات الشحن، وليدربورد الموظفين.",
     "كشف الأرباح الحقيقي بدل وهم المبيعات الإجمالية."),
    ("10-store-settings-security.md", "الإعدادات، الدفع السريع، وحماية Turnstile", "الإدارة والأمان", "/dashboard/settings",
     "تشيك أوت خطوة واحدة بدون إيميل، Turnstile للبوتات، حظر IP.",
     "رفع التحويل ومنع الطلبات الوهمية الآلية بدون كابتشا."),
    ("11-staff-permissions.md", "فريق العمل والصلاحيات (RBAC)", "الإدارة والأمان", "/dashboard/settings?section=team-members",
     "صلاحيات دقيقة لإخفاء سعر التكلفة وأرقام العملاء والبنك.",
     "حماية أسرار التاجر وقاعدة بيانات عملائه."),
    ("12-talents-apps-marketplace.md", "سوق الخبراء V-Talents والتطبيقات", "التوسع والتدقيق", "/dashboard/v-talents",
     "تعيين ميديا بايرز ومصممين بنظام حماية مالية Escrow + متجر تطبيقات.",
     "تنفيذ مضمون الحقوق بدون خسارة عربون الفريلانسرز."),
    ("13-subscriptions-billing.md", "الباقات والاشتراكات والفواتير الضريبية", "التوسع والتدقيق", "/dashboard/subscriptions",
     "Launch 799 / Growth 999 / Scale 1,499 بالجنيه وفواتير ضريبية.",
     "تسعير ثابت بالجنيه بدون تقلب دولار و0% عمولة متجر."),
    ("REPORT.md", "تقرير التدقيق الشامل: 15 قوة + 20 احتكاك", "التوسع والتدقيق", "Audit Report",
     "أقوى 15 ميزة للبيع، 20 نقطة احتكاك مصنفة، وفجوات المنافسين.",
     "مرجع شامل للردود التقنية والقيود الحقيقية بالنظام."),
]

STD_PLANS = [
    {
        "id": "launch",
        "name": "Launch",
        "arName": "البداية",
        "badge": "VPay 5%",
        "monthly": 799,
        "quarterly": 2399,
        "halfAnnual": 4799,
        "annual": 7990,
        "vpay": "5%",
        "staff": "عضو واحد",
        "desc": "لإطلاق أول متجر بدون تعقيد",
        "features": [
            "منتجات وطلبات غير محدودة (0% عمولة)",
            "COD + بوابة VPay بالبطاقة الشخصية",
            "إدارة مخزون أساسية + كود خصم واحد",
            "استيراد من Shopify وWooCommerce + شحن",
        ],
    },
    {
        "id": "growth",
        "name": "Growth",
        "arName": "الأكثر طلباً",
        "badge": "VPay 4%",
        "monthly": 999,
        "quarterly": 2999,
        "halfAnnual": 5999,
        "annual": 9990,
        "vpay": "4%",
        "staff": "3 أعضاء",
        "desc": "للنمو، الإعلانات، والفانلز",
        "features": [
            "كل Launch + منشئ الصفحات وVFunnel",
            "دومين خاص (.com) + عربي/إنجليزي + PopUps",
            "باقات Bundles + Upsell + اقتراحات السلة",
            "Meta & TikTok Pixels + كتالوج Meta + V-AI",
            "سوق المواهب + دروبشيبينج (تاجر وصفقة)",
        ],
    },
    {
        "id": "scale",
        "name": "Scale",
        "arName": "الاحترافية",
        "badge": "VPay 3%",
        "monthly": 1499,
        "quarterly": 4499,
        "halfAnnual": 8999,
        "annual": 14990,
        "vpay": "3%",
        "staff": "فريق بلا حدود",
        "desc": "للبراندات الكبيرة والسكيل",
        "features": [
            "إزالة Powered by Vondera (White-Label)",
            "استرجاع السلات المتروكة + HeatMap + مخازن متعددة",
            "Order Risk + الحماية من السبام والطلبات الوهمية",
            "5 دول + VInbox موحد + لوحة Affiliate + API/Webhooks",
            "مدير حساب مخصص + دروبشيبينج CJ & Printify",
        ],
    },
]

BATTLECARDS_DATA = [
    {
        "short": "Shopify",
        "name": "Shopify (شوبيفاي)",
        "sector": "Global SaaS",
        "strength": "استقرار عالمي وسوق تطبيقات ضخم (+8,000 أداة)",
        "friction": "اشتراك وتطبيقات بالدولار + 2% غرامة إضافية لعدم وجود بوابة شوبيفاي بمصر + لا يوجد VPay أو شحن مصري مدمج.",
        "angle": "باقات بالجنيه المصري، 0% عمولة متجر، VPay بالبطاقة، وربط شحن مصري فوري بدون تطبيقات مدفوعة.",
        "question": "بتدير دفع اشتراك وتطبيقات شوبيفاي بالدولار إزاي مع حدود الكروت؟ وبتتكلف كام في تطبيقات الشحن والـ COD؟",
        "script": "شوبيفاي منصة عالمية ممتازة لو بتبيع في أمريكا وأوروبا، بس في مصر فونديرا بتشيل عنك مصاريف الدولار وغرامة الـ 2% وتطبيقات الشحن والـ COD، وتديك VPay بالبطاقة وربط بوسطة ووينجز جاهز بباقة ثابتة بالجنيه.",
    },
    {
        "short": "WooCommerce",
        "name": "WooCommerce (ووكومرس)",
        "sector": "Open Source",
        "strength": "كود مجاني 0$ وتحكم كامل في قاعدة البيانات",
        "friction": "سقوط السيرفرات وقت الإعلانات، ثغرات أمنية في الإضافات، وتكاليف المطورين والصيانة المستمرة.",
        "angle": "SaaS سحابي باستقرار 99.9%، سرعة فتح فائقة للموبايل، وصيانة ودعم فني عربي بالكامل علينا.",
        "question": "مين بيتأكد إن صفحة الدفع شغالة بعد كل تحديث للإضافات؟ ودفعت كام للمطور آخر 3 شهور؟",
        "script": "ووكومرس خيار تقني كويس للي معاه فريق برمجة متفرغ، بس فونديرا بتشيل عنك صداع السيرفرات وتحديثات البلجنز وأجر المطورين عشان تركز وقتك وميزانيتك في البيع والسكيل.",
    },
    {
        "short": "Salla / Zid",
        "name": "Salla / Zid (سلة وزد)",
        "sector": "MENA / GCC SaaS",
        "strength": "واجهات عربية متقنة وربط خليجي (ZATCA, Mada, Tabby)",
        "friction": "اشتراكات بالريال السعودي، وبنية شحن وتحصيل مصممة أساساً للسوق السعودي والخليجي.",
        "angle": "نظام متفصل للسوق المصري بالجنيه، ربط 50+ شركة شحن مصرية، وتأكيد وحماية أوردرات الكاش (COD).",
        "question": "أغلب عملائك وشحناتك حالياً داخل مصر ولا في السعودية والخليج؟",
        "script": "سلة وزد ممتازين لو شغلك كله جوا السعودية، لكن لو زبونك في مصر فونديرا بتديك نفس القوة بأسعار بالجنيه وشحن مصري جاهز وحماية من الأوردرات الوهمية وكمان تقدر تدير أكتر من دولة من لوحة واحدة.",
    },
    {
        "short": "Wuilt",
        "name": "Wuilt (ويلت)",
        "sector": "Local Freemium",
        "strength": "بناء متجر سريع وبسيط وسهولة البداية",
        "friction": "غياب الفانلز التسويقية المتقدمة ومحدودية إدارة المخزون، الصلاحيات، وأتمتة الـ COD.",
        "angle": "Commerce OS متكامل: VFunnel + مخازن وصلاحيات موظفين + Meta CAPI + رسايل موحدة.",
        "question": "بتستخدم صفحات هبوط مخصصة (Funnels) لحملاتك الإعلانية ولا بتبعت الزبون للموقع العام؟",
        "script": "ويلت بداية لطيفة للتجربة، بس لما تبدأ تصرف إعلانات بجد وتكبر الفريق، فونديرا بتديك VFunnel لرفع التحويل، Meta CAPI لتقليل الـ CPA، وإدارة كاملة للمخازن والمرتجعات.",
    },
    {
        "short": "EasyOrders",
        "name": "EasyOrders (إيزي أوردرز)",
        "sector": "COD One-Page",
        "strength": "فورم سريع جداً للدروب شيبنج وصفحة المنتج الواحد",
        "friction": "عمولة الطلب بتاكل الهامش لما الأوردرات تزيد (أو باقة أعلى)، ومحدودية براندينج المتجر الكامل.",
        "angle": "اشتراك ثابت بالجنيه 0% عمولة على الأوردرات + VFunnel سريع + متجر براند كامل.",
        "question": "حاسب إجمالي العمولات اللي بتدفعها بالطلب مجمعة كام في الشهر لما أوردراتك تعدي الـ 300 أو 500 طلب؟",
        "script": "الفورم السريع فكرة ممتازة، وفي فونديرا بتاخد نفس سرعة الـ 1-Step Checkout والـ VFunnel باشتراك ثابت بالجنيه 0% عمولة على الطلب، ومعاه متجر كامل وبراندينج صافي.",
    },
    {
        "short": "ExpandCart",
        "name": "ExpandCart (إكسباند كارت)",
        "sector": "Regional Legacy",
        "strength": "اسم قديم وتاريخ في السوق وحلول B2B",
        "friction": "لوحة تحكم أبطأ وتكلفة أعلى بالدولار وحجب ميزات حيوية زي السلات المتروكة بباقات مرتفعة ($149).",
        "angle": "داشبورد عصرية أسرع، تسعير بالجنيه المصري، وسلات متروكة وفانلز مدمجة.",
        "question": "هل ميزة استرجاع السلات المتروكة والـ CAPI شغالة عندك حالياً ولا طالبين ترقية بالدولار؟",
        "script": "إكسباند كارت اسم معروف، بس في فونديرا بتاخد سيستم أسرع وعصري وبالجنيه المصري وكل أدوات التحويل زي السلات المتروكة والـ CAPI من غير قيود الباقات الدولارية.",
    },
    {
        "short": "Qumra",
        "name": "Qumra (قمرة)",
        "sector": "Local Modern SaaS",
        "strength": "واجهة Next.js سريعة وسعر دخول أولي منخفض (199ج)",
        "friction": "فحص فعلي: متجر تطبيقات محدود بـ 10 تطبيقات فقط، قيود خفية على الموظفين والواتساب في الباقة الاقتصادية، بدون VPay بالبطاقة أو Order Risk.",
        "angle": "متجر متكامل مع VPay بالرقم القومي فوري (3%-5%)، 50+ شركة شحن، VFunnel، درع حماية COD، وصلاحيات فريق.",
        "question": "ناوي تفعل الدفع بالفيزا والمحافظ بالبطاقة الشخصية ولا عندك سجل تجاري؟ وهل تكفيك 10 تطبيقات بس في متجر التطبيقات؟",
        "script": "البداية الرخيصة في قمرة مغرية، بس الفحص الميداني أثبت إن متجر تطبيقاتها 10 تطبيقات فقط والباقة الاقتصادية بدون موظفين أو واتساب أو VPay بالبطاقة؛ في فونديرا بتاخد المنظومة كاملة بتفعيل فوري بالبطاقة.",
    },
    {
        "short": "بيع يدوي",
        "name": "Instagram / WhatsApp (بيع يدوي)",
        "sector": "Manual Social",
        "strength": "صفر تكلفة تأسيس وشات إنساني مباشر",
        "friction": "فوضى في الـ DMs، أوردرات بتسقط، ضياع وقت في تسجيل العناوين، ومرتجع كاش يصل لـ 25%.",
        "angle": "متجر شغال 24 ساعة يستقبل الطلبات أثناء نومك، بوليصة شحن بضغطة زر، وحماية ضد الطلبات الوهمية.",
        "question": "فريقك بيقضي كام ساعة في اليوم ينسخ عناوين العملاء ويبعتها لشركة الشحن؟",
        "script": "البيع في الشات بداية حلوة، بس مع فونديرا العميل بيطلب لوحده في 30 ثانية في أي وقت، والأوردر بيتأكد ويتبعت لبوسطة أوتوماتيك من غير ما تضيع ساعة في النسخ واللصق.",
    },
]

BASE_VIDEOS_1_TO_11 = [
    (1, "ريل الـ Gen-Z السريع: تشغيل متجرك بالكامل", "21s", "16.8 MB", "مبيعات", "ابدأ"),
    (2, "أسلوب 1: موشن كي-فريمز بالذكاء الاصطناعي", "9s", "7.2 MB", "عروض ستايل", "فونديرا"),
    (3, "أسلوب 2: شيدر 3D WebGL تفاعلي", "9s", "5.9 MB", "عروض ستايل", "فونديرا"),
    (4, "أسلوب 3: موشن واجهة مستخدم وفيكتور", "9s", "1.3 MB", "عروض ستايل", "فونديرا"),
    (5, "البراند الشخصي: حقيقة الـ ROAS وتقليل المرتجعات", "17s", "5.5 MB", "ميديا بايرز", "ROAS"),
    (6, "تحصيل العربون أوتوماتيك (VPay / InstaPay)", "18s", "6.6 MB", "شحن ودفع", "عربون"),
    (7, "ربط 50+ شركة شحن وبوالص بضغطة زر", "18s", "7.2 MB", "شحن ودفع", "شحن"),
    (8, "فونديرا vs شوبيفاي (Shopify): وفر الدولار والـ 2%", "18s", "7.7 MB", "مقارنات", "مقارنة"),
    (9, "بناء متجرك الاحترافي بالذكاء الاصطناعي في 60 ثانية", "18s", "7.7 MB", "مبيعات", "متجر"),
    (10, "صلاحيات الفريق والمخازن بدون تسريب الداتا", "18s", "8.0 MB", "إدارة وأمان", "فريق"),
    (11, "استرجاع السلات المتروكة وتأكيد الواتساب آلياً", "18s", "8.2 MB", "مبيعات", "واتساب"),
]

VIDEO_TAGS_13_20 = {
    13: ("إدارة وأمان", "حماية"),
    14: ("مبيعات", "مبيعات"),
    15: ("ميديا بايرز", "بيكسل"),
    16: ("إدارة وأمان", "أرباح"),
    17: ("مبيعات", "خبراء"),
    18: ("مبيعات", "طلب"),
    19: ("مقارنات", "توسع"),
    20: ("مقارنات", "براند"),
}


def human_size(num: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if num < 1024 or unit == "GB":
            return f"{num} B" if unit == "B" else f"{num:.1f} {unit}".replace(".0 ", " ")
        num /= 1024.0
    return f"{num:.1f} GB"


def clean_cell(val) -> str:
    if val is None:
        return ""
    return str(val).strip()


def scan_shared_files() -> tuple[list[dict], list[dict]]:
    files = []
    counts_by_cat: dict[str, int] = {}
    if SHARED_DIR.exists():
        for p in sorted(SHARED_DIR.rglob("*")):
            if not p.is_file() or p.name.startswith("."):
                continue
            rel = p.relative_to(SHARED_DIR)
            parts = rel.parts
            cat = parts[0] if len(parts) > 1 else "root"
            label, _icon, _desc = FOLDER_META.get(cat, (cat.replace("_", " "), "📂", f"مجلد {cat}"))
            st = p.stat()
            rel_posix = rel.as_posix()
            files.append({
                "name": p.name,
                "path": f"shared_docs/{rel_posix}",
                "uri": f"../shared_docs/{urllib.parse.quote(rel_posix)}",
                "cat": cat,
                "catLabel": label,
                "ext": (p.suffix[1:].upper() if p.suffix else "FILE"),
                "size": human_size(st.st_size),
                "bytes": st.st_size,
                "date": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d"),
                "subpath": rel.parent.as_posix() if rel.parent.as_posix() != "." else "",
            })
            counts_by_cat[cat] = counts_by_cat.get(cat, 0) + 1

    vpal_dir = ASSETS_DIR / "vpal_docs"
    if vpal_dir.exists():
        cat = "05_VPAL_Official_Kit"
        label, _icon, _desc = FOLDER_META[cat]
        for p in sorted(vpal_dir.iterdir()):
            if not p.is_file() or p.name.startswith("."):
                continue
            st = p.stat()
            files.append({
                "name": p.name,
                "path": f"assets/vpal_docs/{p.name}",
                "uri": f"../assets/vpal_docs/{urllib.parse.quote(p.name)}",
                "cat": cat,
                "catLabel": label,
                "ext": (p.suffix[1:].upper() if p.suffix else "FILE"),
                "size": human_size(st.st_size),
                "bytes": st.st_size,
                "date": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d"),
                "subpath": "vpal_docs",
            })
            counts_by_cat[cat] = counts_by_cat.get(cat, 0) + 1

    folders = []
    for cat, count in sorted(counts_by_cat.items(), key=lambda x: (x[0] == "root", x[0])):
        label, icon, desc = FOLDER_META.get(cat, (cat.replace("_", " "), "📂", f"مجلد {cat}"))
        folders.append({
            "cat": cat,
            "label": label,
            "icon": icon,
            "desc": desc,
            "count": count,
        })
    return files, folders


def load_modules() -> list[dict]:
    mod_dir = SHARED_DIR / "03_Knowledge_Modules"
    modules = []
    for fname, title, group, route, summary, pitch in MODULES_META:
        fpath = mod_dir / fname
        full_text = fpath.read_text(encoding="utf-8", errors="ignore").strip() if fpath.exists() else ""
        modules.append({
            "file": fname,
            "title": title,
            "group": group,
            "route": route,
            "summary": summary,
            "pitch": pitch,
            "fullText": full_text,
            "path": f"shared_docs/03_Knowledge_Modules/{fname}",
            "uri": f"../shared_docs/03_Knowledge_Modules/{urllib.parse.quote(fname)}",
        })
    return modules


def load_vpal_extra_modules() -> list[dict]:
    extra = []
    vpal_dir = ASSETS_DIR / "vpal_docs"
    if not vpal_dir.exists():
        return extra
    try:
        import openpyxl
    except ImportError:
        return extra

    def _add(fname, sheet, title, group, route, summary, pitch, fmt_fn):
        xp = vpal_dir / fname
        if not xp.exists():
            return
        wb = openpyxl.load_workbook(xp, read_only=True, data_only=True)
        if sheet in wb.sheetnames:
            lines = []
            for r in wb[sheet].iter_rows(min_row=2, max_row=18, values_only=True):
                line = fmt_fn(r)
                if line:
                    lines.append(line)
            if lines:
                extra.append({
                    "file": fname,
                    "title": title,
                    "group": group,
                    "route": route,
                    "summary": summary,
                    "pitch": pitch,
                    "fullText": "\n".join(lines),
                    "path": f"assets/vpal_docs/{fname}",
                    "uri": f"../assets/vpal_docs/{urllib.parse.quote(fname)}",
                })
        wb.close()

    _add("team-master-orientation.xlsx", "تشريح باقة Scale",
         "تشريح باقة Scale (1,499 ج / سنوي 14,990 ج)", "الباقات والعروض", "/dashboard/subscriptions",
         "كل مميزات باقة التوسع الكامل والفائدة التجارية للتاجر الكبير.",
         "VPay بعمولة 3% + White-Label + 5 دول + Order Risk + API + فريق لا محدود.",
         lambda r: f"• {r[1]}: {r[2]} (الفائدة: {r[3]})" if r and len(r) > 3 and r[1] and r[2] else None)
    _add("qumra-audit-sheet.xlsx", "6. أسلحة السيلز والاعتراضات",
         "تدقيق قمرة (Qumra Audit) وأسلحة السيلز", "المنافسين والتدقيق", "Qumra Audit",
         "القيود الفعلية في قمرة (10 تطبيقات فقط) وطريقة الرد على اعتراضات السعر.",
         "فونديرا بتحل قيود الموظفين والواتساب وVPay بالبطاقة بدون سجل تجاري.",
         lambda r: f"• {r[0]}: {r[1]}" if r and len(r) > 1 and r[0] and r[1] else None)
    _add("sales-mastery-playbook.xlsx", "1. سكريبتات الميديا باير والوكالات",
         "سكريبتات الميديا باير والوكالات (بالمصري)", "البيع والتشغيل", "Media Buyer Playbook",
         "ردود جاهزة للميديا بايرز على سرعة VFunnel وربط CAPI وتقليل الـ CPA.",
         "VFunnel بيفتح في ثانية ومربوط CAPI جاهز بدون تطبيقات بالدولار.",
         lambda r: f"• {r[0]}: {r[3]}" if r and len(r) > 3 and r[0] and r[3] else None)
    _add("sales-mastery-playbook.xlsx", "2. مسار الأونبوردنج أول 48 ساعة",
         "خريطة أونبوردنج التاجر أول 48 ساعة", "البيع والتشغيل", "48h Onboarding",
         "خطوات تفعيل VPay بالبطاقة، ربط الشحن، وإطلاق أول فانل بدون تسريب.",
         "تفعيل الدفع والشحن في أول ساعتين يضمن استمرار العميل.",
         lambda r: f"• {r[0]}: {r[1]} ({r[3] or ''})" if r and len(r) > 3 and r[0] and r[1] else None)
    _add("team-master-orientation.xlsx", "بلايبوك السيلز",
         "بلايبوك السيلز والديسكفري بالمصري (2026)", "البيع والتشغيل", "Sales Playbook",
         "أسئلة الاستكشاف ومعالجة الاعتراضات باللهجة المصرية الطبيعية.",
         "ردود طبيعية جاهزة للنسخ السريع في المكالمات والواتساب.",
         lambda r: f"• {r[1]} -> {r[2]}" if r and len(r) > 2 and r[1] and r[2] else None)
    return extra


def load_excel_playbooks() -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    sales_guide = []
    upgrade_triggers = []
    media_scripts = []
    onboarding = []

    try:
        import openpyxl
    except ImportError:
        print("Warning: openpyxl not installed; Excel playbooks will be empty.", file=sys.stderr)
        return sales_guide, upgrade_triggers, media_scripts, onboarding

    xl_dir = SHARED_DIR / "02_Playbooks_Excel"
    guide_xl = xl_dir / "Vondera_Sales_Guide_Audited_Aug2026.xlsx"
    if guide_xl.exists():
        wb = openpyxl.load_workbook(guide_xl, data_only=True)
        if "دليل البيع" in wb.sheetnames:
            for row in list(wb["دليل البيع"].iter_rows(values_only=True))[2:]:
                kind, text, goal, note = (clean_cell(row[i]) if i < len(row) else "" for i in range(4))
                if not text:
                    continue
                if "بلاك" in text or "Black Friday" in text:
                    continue
                sales_guide.append({"kind": kind, "text": text, "goal": goal, "note": note})
        if "نقاط الترقية" in wb.sheetnames:
            for row in list(wb["نقاط الترقية"].iter_rows(values_only=True))[2:]:
                situation, current, trigger, target, pitch = (
                    clean_cell(row[i]) if i < len(row) else "" for i in range(5)
                )
                if not situation:
                    continue
                upgrade_triggers.append({
                    "situation": situation,
                    "current": current,
                    "trigger": trigger,
                    "target": target,
                    "pitch": pitch,
                })

    playbook_xl = xl_dir / "Vondera_Sales_Mastery_Playbook.xlsx"
    if playbook_xl.exists():
        wb = openpyxl.load_workbook(playbook_xl, data_only=True)
        s_sheet = "1. سكريبتات الميديا باير والوكالات"
        if s_sheet in wb.sheetnames:
            for row in list(wb[s_sheet].iter_rows(values_only=True))[1:]:
                audience, pain, question, script, cta = (
                    clean_cell(row[i]) if i < len(row) else "" for i in range(5)
                )
                if not audience:
                    continue
                media_scripts.append({
                    "audience": audience,
                    "pain": pain,
                    "question": question,
                    "script": script,
                    "cta": cta,
                })
        o_sheet = "2. مسار الأونبوردنج أول 48 ساعة"
        if o_sheet in wb.sheetnames:
            for row in list(wb[o_sheet].iter_rows(values_only=True))[1:]:
                stage, task, owner, goal, red_flag = (
                    clean_cell(row[i]) if i < len(row) else "" for i in range(5)
                )
                if not stage:
                    continue
                onboarding.append({
                    "stage": stage,
                    "task": task,
                    "owner": owner,
                    "goal": goal,
                    "redFlag": red_flag,
                })

    return sales_guide, upgrade_triggers, media_scripts, onboarding


def find_optional_local_video(filename: str) -> tuple[str, str]:
    vid_dir = SHARED_DIR / "04_Videos"
    if not filename or not vid_dir.exists():
        return "", ""
    cand = vid_dir / filename
    if cand.is_file():
        return f"shared_docs/04_Videos/{filename}", f"../shared_docs/04_Videos/{urllib.parse.quote(filename)}"
    return "", ""


def load_videos() -> list[dict]:
    videos = []
    for num, title, dur, size, tag, cta in BASE_VIDEOS_1_TO_11:
        caption = (
            f"فيديو {title} — مقاس 9:16 جاهز للنشر على Reels وTikTok وShorts.\n"
            f"اكتب «{cta}» في الكومنتات وهنبعتلك التفاصيل ولينك التجربة المجانية 3 أيام 👇"
        )
        videos.append({
            "num": num,
            "title": title,
            "path": "",
            "uri": "",
            "duration": dur,
            "size": size,
            "tag": tag,
            "cta": cta,
            "caption": caption,
        })

    vid_md = SHARED_DIR / "Vondera_Videos_Catalog_And_Captions.md"
    if vid_md.exists():
        txt = vid_md.read_text(encoding="utf-8", errors="ignore")
        blocks = re.split(r"(?=^###\s+\d+\.)", txt, flags=re.M)
        for blk in blocks:
            m_head = re.match(r"^###\s+(\d+)\.\s*(.+)$", blk.splitlines()[0].strip() if blk.strip() else "")
            if not m_head:
                continue
            num = int(m_head.group(1))
            title = m_head.group(2).strip()
            if num == 12 or "بلاك فرايداي" in title:
                continue
            m_src = re.search(r"\(([^)]+\.mp4)\)", blk)
            m_cta = re.search(r"CTA\):\*\*\s*`([^`]+)`", blk)
            cap_lines = [l[2:].strip() if l.strip().startswith(">") else "" for l in blk.splitlines()]
            caption = "\n".join(c for c in cap_lines if c)
            tag, default_cta = VIDEO_TAGS_13_20.get(num, ("مبيعات", "ابدأ"))
            cta = m_cta.group(1).strip() if m_cta else default_cta
            local_name = m_src.group(1).strip() if m_src else ""
            path, uri = find_optional_local_video(local_name)
            videos.append({
                "num": num,
                "title": title,
                "path": path,
                "uri": uri,
                "duration": "18s",
                "size": "Drive Ready",
                "tag": tag,
                "cta": cta,
                "caption": caption,
            })

    videos.sort(key=lambda v: v["num"])
    return videos


def main() -> int:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    if not TEMPLATE_PATH.exists():
        raise FileNotFoundError(f"Missing template: {TEMPLATE_PATH}")

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    logo_uri = LOGO_URI_PATH.read_text(encoding="utf-8").strip() if LOGO_URI_PATH.exists() else ""
    team_pack = {}
    if TEAM_PACK_PATH.exists():
        team_pack = json.loads(TEAM_PACK_PATH.read_text(encoding="utf-8"))

    files, folders = scan_shared_files()
    modules = load_modules() + load_vpal_extra_modules()
    sales_guide, upgrade_triggers, media_scripts, onboarding = load_excel_playbooks()
    videos = load_videos()

    data = {
        "files": files,
        "folders": folders,
        "archives": [],
        "videos": videos,
        "modules": modules,
        "battlecards": BATTLECARDS_DATA,
        "stdPlans": STD_PLANS,
        "upgradeTriggers": upgrade_triggers,
        "salesGuide": sales_guide,
        "mediaScripts": media_scripts,
        "onboarding": onboarding,
        "counts": {
            "files": len(files),
            "videos": len(videos),
            "modules": len(modules),
            "battlecards": len(BATTLECARDS_DATA),
        },
    }

    data_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    pack_json = json.dumps(team_pack, ensure_ascii=False).replace("</", "<\\/")

    out_html = (
        template.replace("__LOGO_URI__", logo_uri)
        .replace("__DATA_JSON__", data_json)
        .replace("__TEAM_PACK_JSON__", pack_json)
    )

    if "/home/zey" in out_html:
        raise RuntimeError("Privacy leak detected: personal path '/home/zey' present in output HTML!")

    OUT_HTML.write_text(out_html, encoding="utf-8")
    print(
        f"Built {OUT_HTML} ({len(out_html.encode('utf-8'))/1024:.1f} KB) | "
        f"files={len(files)}, modules={len(modules)}, videos={len(videos)}, "
        f"battlecards={len(BATTLECARDS_DATA)}, salesGuide={len(sales_guide)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
