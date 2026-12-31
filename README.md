# SCosmetics v1.1

אתר תדמית ומערכת ניהול תוכן עבור מכון הקוסמטיקה S Cosmetics.

גרסה זו נבנתה בעקבות אפיון מחודש עם בעלת העסק: הגולשת אינה נרשמת לאתר
ואינה קובעת תור ביומן מקוון. האתר מציג את העסק, הטיפולים, הצוות והציוד,
ומפנה ליצירת קשר ישירה. רק מנהלת האתר מתחברת למערכת ה־CMS.

## מבנה הפרויקט

- `client` — אתר ציבורי ב־Next.js.
- `admin` — מערכת CMS למנהלת ב־Next.js.
- `server` — FastAPI, אימות מנהלת, תוכן האתר ו־MySQL.

## היכולות הפעילות

### אתר ציבורי

- דף בית עברי ו־RTL.
- אזורי אודות, טיפולים, ציוד, צוות ויצירת קשר.
- כפתורי יצירת קשר ו־WhatsApp במקום רישום ויומן תורים.
- קישורי Facebook, Instagram, TikTok, WhatsApp ו־YouTube ב־Footer, הניתנים לעדכון דרך ה־CMS.
- תוכן דינמי המגיע מה־API, עם fallback כאשר השרת אינו זמין.
- אין הרשמת לקוחות, אזור אישי, חנות, רכישת חבילות או קביעת תורים.

### מערכת ניהול

- כניסת מנהלת בלבד באמצעות JWT Access/Refresh Token.
- עריכת טקסטים ופרטי יצירת קשר.
- הוספה, עריכה והעברה לארכיון של טיפולים.
- הוספה, עריכה והעברה לארכיון של ציוד וכרטיסי צוות.
- הרשאות ה־CMS נאכפות בשרת ולא רק בממשק המשתמש.

## הפעלה מקומית

יש ליצור `server/.env` על בסיס `.env.example` ולהגדיר MySQL וסוד JWT.
אין לשמור קובצי `.env` או סיסמאות ב־Git.

הגבלת הבקשות נשמרת בזיכרון של כל תהליך שרת בנפרד.

### API

```powershell
cd server
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8004
```

Swagger זמין ב־`http://127.0.0.1:8004/docs`.

יצירת מנהלת ראשונה מתבצעת מקומית, והסיסמה נקלטת בצורה מוסתרת:

```powershell
.\.venv\Scripts\python.exe -m scripts.create_admin --email admin@example.com --first-name Sigal --last-name Levi --phone 050-0000000
```

אין endpoint ציבורי ליצירת מנהלת או משתמשת.

### אתר ציבורי

```powershell
cd client
npm ci
npm run dev
```

האתר זמין ב־`http://localhost:3000`.

### CMS

```powershell
cd admin
npm ci
npm run dev
```

מערכת הניהול זמינה ב־`http://localhost:3001`.

## בדיקות

```powershell
cd server
.\.venv\Scripts\python.exe -m pytest

cd ..\client
npm run lint
npm run build

cd ..\admin
npm run lint
npm run build
```

## API פעיל

- `GET /health`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `GET /api/v1/auth/me`
- `GET /api/v1/treatments`
- `GET /api/v1/site/content`
- `GET /api/v1/site/equipment`
- `GET /api/v1/site/team`
- נתיבי `/api/v1/cms/*` המוגנים למנהלת בלבד.

אוסף Postman נמצא ב־`docs/SCosmetics.postman_collection.json` וניתן לחדש אותו
מתוך `server` באמצעות:

```powershell
.\.venv\Scripts\python.exe -m scripts.export_postman
```
