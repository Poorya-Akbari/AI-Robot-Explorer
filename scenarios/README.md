# اجرای سناریوهای آماده

از ریشهٔ پروژه اجرا کنید.

```powershell
.\.venv\Scripts\python.exe main.py --scenario-file scenarios/hard.json --algorithm astar --policy smart
```

هر فایل دو فیلد دارد. نام سناریو را در `scenario` و بذر صحیح را در `seed` بنویسید.
برای تغییر نقشهٔ تصادفی، مقدار بذر را عوض کنید. فایل‌ها چیدمان کامل خانه‌ها را ذخیره نمی‌کنند.

| فایل | ابعاد | تعداد مانع |
|---|---|---|
| easy.json | ۲۰×۲۰ | ۴۰ |
| medium.json | ۲۰×۲۰ | ۸۰ |
| hard.json | ۲۰×۲۰ | ۱۲۰ |

گزینه‌های دیگر شامل `default` و پنج نقشهٔ ثابت `open`، `hidden`، `sealed`، `wall` و `zigzag` هستند.
در نقشه‌های ثابت بذر اثری ندارد. گزینه‌های `--seed`، `--scenario` و `--map-id` را همراه این دستور به کار نبرید.
