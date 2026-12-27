from backend.core.catalog import themes
from pydantic import (
    ConfigDict,
    TypeAdapter,
    BaseModel,
    Field,
    EmailStr,
    HttpUrl,
    field_validator,
)

_url = TypeAdapter(HttpUrl)


def media_url(value):
    if value in {f"/art/{code}{tier}.png" for code in "hrie" for tier in range(4)}:
        return value
    parsed = _url.validate_python(value)
    if parsed.username or parsed.password:
        raise ValueError("Image links cannot contain credentials")
    return value


class Entry(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("image", "plan")
    @classmethod
    def valid_media(cls, value):
        return media_url(value) if value else ""

    title: str = Field(min_length=1)
    description: str = Field(min_length=1)

    image: str = ""
    category: str = ""
    price: int = Field(default=0, ge=0)
    diet: str = ""
    spice: str = ""
    schedule: str = ""
    tech: str = ""
    result: str = ""
    area: int = Field(default=0, ge=0)
    bhk: int = Field(default=0, ge=0)
    locality: str = ""
    status: str = ""
    features: str = ""
    plan: str = ""


class Profile(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("banner", "logo", "photo")
    @classmethod
    def valid_media(cls, value):
        return media_url(value) if value else ""

    @field_validator("gallery")
    @classmethod
    def photos(cls, values):
        return [media_url(v) for v in values if v]

    @field_validator("social", mode="before")
    @classmethod
    def optional_links(cls, values):
        if isinstance(values, list):
            return [v for v in values if not isinstance(v, str) or v.strip()]
        return values

    @field_validator("clients", "completed", mode="before")
    @classmethod
    def whole_numbers(cls, value):
        if type(value) is int or (
            isinstance(value, str) and value.isascii() and value.isdigit()
        ):
            return value
        raise ValueError("Enter a whole number of zero or more")

    doctors: list[Entry] = []
    faq: list[Entry] = []
    hours: str = ""
    amenities: str = ""
    stack: str = ""
    banner: str = ""
    demo: bool = False
    company: str = Field(min_length=1, max_length=120)
    tagline: str = Field(min_length=1)
    about: str = Field(min_length=1)
    industry: str
    phone: str = Field(pattern=r"^\+?[0-9]{7,15}$")
    email: EmailStr
    address: str = Field(min_length=1)
    location: str = ""
    social: list[HttpUrl] = []
    logo: str = ""
    photo: str = ""
    founder: str = ""
    bio: str = ""
    clients: int = Field(default=0, ge=0)
    completed: int = Field(default=0, ge=0)
    services: list[Entry] = []
    projects: list[Entry] = []
    reviews: list[Entry] = []
    gallery: list[str] = []

    @field_validator("industry")
    @classmethod
    def industry_valid(cls, v):
        if v not in themes:
            raise ValueError("Unknown industry")
        return v
