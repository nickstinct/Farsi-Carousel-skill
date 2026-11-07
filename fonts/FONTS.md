# Persian Typography & Font Licensing Documentation
## مستندات تایپوگرافی فارسی، فونت‌های پیش‌فرض و راهنمای افزودن قلم‌های جدید

---

### ۱. فونت‌های پیش‌فرض متن‌باز (Openly Licensed Fonts)
این مهارت به صورت پیش‌فرض شامل قلم معتبر و متن‌باز **وزیرمتن (Vazirmatn)** است:
* **طراح**: صابر راستی‌کردار (Saber Rastikerdar)
* **مجوز (License)**: SIL Open Font License 1.1 (متن کامل در فایل `OFL.txt` موجود است).
* **حق استفاده و بازنشر**: آزاد، رایگان و مجاز برای پروژه‌های تجاری و متن‌باز بدون نیاز به پرداخت هزینه یا حق‌الامتیاز.
* **وزن‌های گنجانده شده**:
  - `Vazirmatn-Regular.ttf` (وزن عادی - ۴۰۰)
  - `Vazirmatn-Medium.ttf` (وزن متوسط - ۵۰۰)
  - `Vazirmatn-Bold.ttf` (وزن ضخیم - ۷۰۰)
  - `Vazirmatn-Black.ttf` (وزن فوق‌ضخیم - ۹۰۰)

---

### ۲. راهنمای افزودن فونت‌های سفارشی یا دارای لایسنس تجاری
اگر آژانس یا کارفرمای شما دارای مجوز استفاده از فونت‌های تجاری فارسی (مانند **ایران‌سنس X**، **دانا**، **پلاک**، **کلمه** یا فونت‌های نرم‌افزاری فونت‌ایران) است:

1. فایل‌های فونت با فرمت `ttf`، `otf` یا `woff2` را در پوشه `fonts/` کپی کنید (مثلاً `iransans-bold.woff2`).
2. در فایل `design_systems/core.css` بخش `@font-face` اختصاصی را اضافه نمایید:
   ```css
   @font-face {
     font-family: 'IranSansX';
     src: url('../fonts/IranSansX-Bold.woff2') format('woff2');
     font-weight: 700;
     font-style: normal;
   }
   ```
3. در فایل پروفایل برند کارفرما (مثلاً `brands/client.json`) نام فونت را در بخش `font_family_primary` تنظیم کنید:
   ```json
   {
     "typography": {
       "font_family_primary": "IranSansX",
       "numeral_format": "persian"
     }
   }
   ```

---

### ۳. زنجیره فونت‌های جایگزین (Font Fallback Stack)
در صورتی که فونت اولیه بارگذاری نشود، موتور رندر به طور خودکار از قلم‌های سیستمی استاندارد استفاده می‌کند:
```css
--font-persian: 'Vazirmatn', 'Noto Sans Arabic', 'Tahoma', system-ui, sans-serif;
```
این امر مانع از نمایش متن به صورت به هم ریخته یا نامرتب بر روی هر سیستم عامل (لینوکس، مک، ویندوز) می‌گردد.
