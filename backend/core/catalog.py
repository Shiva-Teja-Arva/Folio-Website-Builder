themes = {
    "Hospital": {"color": "#096968", "font": "Arial", "icon": "HeartPulse"},
    "Restaurant": {"color": "#a83c20", "font": "Georgia", "icon": "Utensils"},
    "IT & Software": {"color": "#4532af", "font": "monospace", "icon": "CodeXml"},
    "Real Estate": {"color": "#28452e", "font": "Georgia", "icon": "House"},
}
plans = ["Basic", "Standard", "Professional", "Premium"]


palettes = {
    "h": [
        "#00786e|#eaf7fc|Public Sans|Public Sans",
        "#007369|#e4f5ef|Lora|DM Sans",
        "#00775e|#e9faf4|Source Sans 3|Source Sans 3",
        "#007c74|#e1f6fd|Inter|Roboto",
    ],
    "r": [
        "#db432f|#fff0e6|Poppins|Inter",
        "#ac391b|#fff9f4|Lora|Source Sans 3",
        "#226416|#eef6e9|Manrope|DM Sans",
        "#be400e|#fff1e5|Plus Jakarta Sans|Noto Sans",
    ],
    "i": [
        "#134ce0|#e6efff|Plus Jakarta Sans|Inter",
        "#006149|#e5f9ef|Newsreader|Lato",
        "#4934d7|#efedff|Space Grotesk|IBM Plex Sans",
        "#00796d|#e0f8f7|Manrope|Source Sans 3",
    ],
    "e": [
        "#1249ce|#e4f6ff|DM Sans|Open Sans",
        "#345f33|#edf5e9|Lora|Source Sans 3",
        "#4133c1|#efeeff|Space Grotesk|Inter",
        "#00645b|#e7f5f3|Manrope|Noto Sans",
    ],
}

prices = [999, 1999, 2999, 3999]
features = [
    "Company, branding, services and contact",
    "Founder profile, counters and map",
    "Projects, gallery and reviews",
    "Enhanced hero, motion and interactive tools",
]


def seed(conn):
    from backend.models import Template, IndustryTheme
    from sqlalchemy import select

    for model, rows in (
        (
            Template,
            [
                dict(
                    id=i + 1,
                    tier_name=name,
                    price=prices[i],
                    included_features=features[: i + 1],
                )
                for i, name in enumerate(plans)
            ],
        ),
        (IndustryTheme, [theme_row(i, name) for i, name in enumerate(themes)]),
    ):
        table = model.__table__
        keys = set(conn.scalars(select(table.c.id)))
        for row in rows:
            if row["id"] not in keys:
                conn.execute(table.insert().values(**row))


def theme_row(i, name):
    key = "hrie"[i]
    variants = palettes[key]
    color, wash, font, _ = variants[0].split("|")
    return dict(
        id=i + 1,
        industry_key=name,
        primary_color=color,
        secondary_color=wash,
        accent_color=variants[-1].split("|")[0],
        banner_image_url=f"/art/{key}0.png",
        font_style=font,
        icon=themes[name]["icon"],
        palettes=variants,
    )


def config(s):
    from backend.models import Template, IndustryTheme

    rows = s.query(Template).order_by(Template.id).all()
    return dict(
        plans=[r.tier_name for r in rows],
        prices=[r.price for r in rows],
        features=[r.included_features for r in rows],
        themes={
            r.industry_key: dict(
                color=r.primary_color,
                secondary=r.secondary_color,
                accent=r.accent_color,
                font=r.font_style,
                icon=r.icon,
                banner=r.banner_image_url,
                palettes=r.palettes,
            )
            for r in s.query(IndustryTheme).order_by(IndustryTheme.id)
        },
    )
