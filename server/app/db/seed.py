from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.site import Equipment, SiteContent, TeamMember
from app.models.treatment import Treatment

TREATMENT_CATALOG_INITIALIZED = "_treatment_catalog_initialized"

SEED_TREATMENTS = (
    {
        "name": "טיפול זוהר לפנים",
        "category": "טיפולי פנים",
        "description": "ניקוי עמוק, הזנה ולחות למראה רענן ואחיד.",
        "duration_minutes": 60,
        "accent": "sage",
        "image_url": "/images/Skin_Treatment.png",
    },
    {
        "name": "אנטי אייג׳ינג מתקדם",
        "category": "אנטי אייג׳ינג",
        "description": "פרוטוקול מותאם לחידוש העור, מיצוק ושיפור המרקם.",
        "duration_minutes": 75,
        "accent": "sand",
        "image_url": "/images/Anti_Aging.png",
    },
    {
        "name": "הסרת שיער בלייזר",
        "category": "טיפולי לייזר",
        "description": "טיפול ממוקד בטכנולוגיה מתקדמת ובתוכנית אישית.",
        "duration_minutes": 45,
        "accent": "rose",
        "image_url": "/images/Hair_Removal.png",
    },
)


def seed_treatments(session: Session) -> None:
    if session.get(SiteContent, TREATMENT_CATALOG_INITIALIZED) is not None:
        return

    if session.scalar(select(Treatment.id).limit(1)) is None:
        session.add_all(Treatment(**treatment) for treatment in SEED_TREATMENTS)
    session.add(SiteContent(key=TREATMENT_CATALOG_INITIALIZED, value="1"))
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        if session.get(SiteContent, TREATMENT_CATALOG_INITIALIZED) is None:
            raise


DEFAULT_SITE_CONTENT = {
    "hero_title_first": "מדע, טכנולוגיה וטיפוח נפגשים",
    "hero_title_second": "במקום אחד",
    "hero_description": "קליניקה לקוסמטיקה פרה-רפואית המתמחה בטיפולי פנים, אנטי אייג׳ינג ולייזר — עם אבחון אישי, טכנולוגיה מתקדמת וליווי מקצועי.",
    "hero_video_url": "https://www.youtube.com/watch?v=vYOhK3kYq9U",
    "about_title": "יופי בריא מתחיל בהבנה עמוקה של העור.",
    "about_body": "ב־S Cosmetics אנחנו משלבות ניסיון מקצועי, מכשור מתקדם וחומרים פעילים כדי ליצור תוכנית טיפול מדויקת — בלי קיצורי דרך ובלי הבטחות גנריות.",
    "treatments_title": "הטיפול הנכון בזמן הנכון",
    "treatments_description": "תוכנית הטיפול מותאמת עבורך אישית, לאחר אבחון והיכרות עם הצרכים שלך.",
    "equipment_title": "טכנולוגיה שמותאמת לטיפול שלך.",
    "equipment_intro": "אנחנו בוחרות את המכשור לפי מטרת הטיפול וצרכי העור, עם תשומת לב לפרטים הקטנים.",
    "materials_title": "חומרים שנבחרים בקפידה.",
    "materials_body": "התאמת תכשירים וחומרים מקצועיים מתבצעת לאחר אבחון אישי ובהתאם לסוג העור ולמטרות הטיפול.",
    "contact_title": "בואי נכיר את העור שלך.",
    "contact_body": "ספרי לנו איזה טיפול מעניין אותך ונחזור אלייך לתיאום אישי.",
    "contact_phone": "",
    "whatsapp_number": "",
    "business_address": "",
    "instagram_url": "",
    "tiktok_url": "",
    "facebook_url": "",
    "youtube_url": "",
    "opening_hours": "א׳–ה׳, 09:00–17:00",
}


def seed_site_content(session: Session) -> None:
    existing = set(session.scalars(select(SiteContent.key)))
    missing_keys = DEFAULT_SITE_CONTENT.keys() - existing
    if not missing_keys:
        return
    session.add_all(SiteContent(key=key, value=DEFAULT_SITE_CONTENT[key]) for key in missing_keys)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        if not DEFAULT_SITE_CONTENT.keys() <= set(session.scalars(select(SiteContent.key))):
            raise


def seed_equipment(session: Session) -> None:
    if session.scalar(select(Equipment.id).limit(1)) is not None:
        return
    laser = session.scalar(select(Treatment).where(Treatment.name == "הסרת שיער בלייזר"))
    if laser is None:
        return
    session.add(Equipment(
        name="מכשיר לייזר להסרת שיער",
        manufacturer="",
        description="טכנולוגיה להסרת שיער במסגרת תוכנית טיפול אישית המותאמת ללקוחה.",
        image_url="/images/Hair_Removal_Soprano.png",
        treatments=[laser],
    ))
    session.commit()


SEED_TEAM_MEMBERS = (
    {
        "name": "סיגל לוי", "title": "מייסדת מכון היופי S.Cosmetics",
        "description": "סיגל הקימה את המכון מתוך אהבה לעולם הטיפוח והאסתטיקה ומתוך אמונה שטיפול מקצועי מתחיל בהקשבה. היא משלבת יחס אישי, ניסיון והתאמה לצרכים הייחודיים של כל מטופלת.",
        "image_url": "/images/Sigal_Levi.png", "featured": True, "display_order": 0, "pinned_order": 1,
    },
    {
        "name": "שיראל לוי", "title": "קוסמטקאית פרה-רפואית",
        "description": "שיראל עוסקת בתחום היופי 5 שנים, מתוך תשוקה לטיפוח ואסתטיקה. היא מתמחה בכלל טיפולי היופי, הסרות שיער בכל חלקי הגוף וטיפולי פנים.",
        "image_url": "/images/Shirel_Levi.png", "featured": True, "display_order": 1, "pinned_order": 2,
    },
    {
        "name": "מטפלת1", "title": "קוסמטיקאית פרה-רפואית",
        "description": "קוסמטיקאית מקצועית המתמחה בהתאמת טיפולי פנים לצורכי העור, תוך הקפדה על עבודה עדינה, אבחון אישי וליווי לאורך התהליך.",
        "image_url": "/images/logo-scosmetics.png", "display_order": 1,
    },
    {
        "name": "מטפלת2", "title": "מומחית להזרקות ועיצוב שפתיים",
        "description": "מטפלת בתחום האסתטיקה המתמקדת בתכנון אישי וביצירת מראה מאוזן וטבעי, מתוך הקשבה לרצונות המטופלת ושמירה על תהליך מקצועי ומדויק.",
        "image_url": "/images/logo-scosmetics.png", "display_order": 2,
    },
    {
        "name": "מטפלת3", "title": "קוסמטיקאית פרה-רפואית",
        "description": "קוסמטיקאית בעלת גישה אישית ואהבה לעולם הטיפוח, המשלבת ידע מקצועי עם התאמת שגרת טיפול שמטרתה לשמור על עור בריא ומטופח.",
        "image_url": "/images/logo-scosmetics.png", "display_order": 3,
    },
    {
        "name": "מטפלת4", "title": "מומחית להזרקות ועיצוב שפתיים",
        "description": "מטפלת אסתטית המתמחה בהתאמת טיפולים למבנה הפנים, עם תשומת לב לפרטים, תקשורת פתוחה ושאיפה לתוצאה עדינה והרמונית.",
        "image_url": "/images/logo-scosmetics.png", "display_order": 4,
    },
)


def seed_team(session: Session) -> None:
    if session.scalar(select(TeamMember.id).limit(1)) is not None:
        return
    session.add_all(TeamMember(**member) for member in SEED_TEAM_MEMBERS)
    session.commit()
