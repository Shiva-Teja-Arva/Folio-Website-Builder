"""Owner-only list operations. Item indexes refer to the current ordered list."""

from typing import Annotated, Literal
from fastapi import APIRouter, Depends, HTTPException, Path, Response
from pydantic import BaseModel, ConfigDict
from backend.core.security import owner
from backend.database import db
from backend.models import Site
from backend.schemas.website import Entry, media_url
from pydantic import field_validator

router = APIRouter(prefix="/api/websites/{site_id}", tags=["Website content"])
Section = Literal["services", "projects", "gallery", "reviews"]
Index = Annotated[int, Path(ge=0)]


class Photo(BaseModel):
    model_config = ConfigDict(extra="forbid")
    url: str

    @field_validator("url")
    @classmethod
    def validate_url(cls, value):
        return media_url(value.strip())


def owned_site(site_id: int, uid=Depends(owner), s=Depends(db)):
    site = s.query(Site).filter_by(id=site_id, owner=uid).with_for_update().first()
    if site is None:
        raise HTTPException(404, "Website not found")
    return site


def item(value, section):
    if section == "gallery" and isinstance(value, Photo):
        return value.url
    if section != "gallery" and isinstance(value, Entry):
        return value.model_dump(mode="json")
    raise HTTPException(
        422, "Gallery expects a url. Other sections require title and description."
    )


def fetch(site, section, index=None):
    items = list(site.data.get(section) or [])
    if index is not None and index >= len(items):
        raise HTTPException(404, "Item not found")
    return items


def store(s, site, section, items):
    site.data = {**site.data, section: items}
    s.commit()


@router.get("/{section}")
def list_items(section: Section, site=Depends(owned_site)):
    return fetch(site, section)


@router.get("/{section}/{index}")
def read_item(section: Section, index: Index, site=Depends(owned_site)):
    return fetch(site, section, index)[index]


@router.post("/{section}", status_code=201)
def add_item(
    section: Section, body: Entry | Photo, site=Depends(owned_site), s=Depends(db)
):
    items = fetch(site, section)
    value = item(body, section)
    store(s, site, section, [*items, value])
    return value


@router.put("/{section}/{index}")
def replace_item(
    section: Section,
    index: Index,
    body: Entry | Photo,
    site=Depends(owned_site),
    s=Depends(db),
):
    items = fetch(site, section, index)
    items[index] = item(body, section)
    store(s, site, section, items)
    return items[index]


@router.delete("/{section}/{index}", status_code=204)
def remove_item(
    section: Section, index: Index, site=Depends(owned_site), s=Depends(db)
):
    items = fetch(site, section, index)
    items.pop(index)
    store(s, site, section, items)
    return Response(status_code=204)
