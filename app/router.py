"""The single API router: every HTTP endpoint. Thin; logic lives in services/ and auth.py."""

from fastapi import APIRouter, Depends, HTTPException

from app.api_models.notes import NoteIn, NotePatch
from app.api_models.users import Credentials, TokenOut
from app.auth import create_access_token, current_user, hash_password, verify_password
from app.services import notes, users

router = APIRouter(prefix="/api")


# ---------- public ----------
@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/auth/register", response_model=TokenOut, status_code=201)
def register(creds: Credentials):
    user = users.create_user(creds.email.lower(), hash_password(creds.password))
    return TokenOut(access_token=create_access_token(user["id"], user["email"]))


@router.post("/auth/login", response_model=TokenOut)
def login(creds: Credentials):
    user = users.get_user_by_email(creds.email.lower())
    if not user or not verify_password(creds.password, user["password_hash"]):
        raise HTTPException(401, "Invalid email or password")
    return TokenOut(access_token=create_access_token(user["id"], user["email"]))


# ---------- protected ----------
@router.get("/me")
def me(user: dict = Depends(current_user)):
    return user


@router.get("/notes")
def list_notes(q: str | None = None, user: dict = Depends(current_user)):
    return notes.list_notes(user["id"], q)


@router.post("/notes", status_code=201)
def create_note(note: NoteIn, user: dict = Depends(current_user)):
    return notes.create_note(user["id"], note.title, note.body)


@router.get("/notes/{note_id}")
def get_note(note_id: int, user: dict = Depends(current_user)):
    return notes.get_note(user["id"], note_id)


@router.patch("/notes/{note_id}")
def update_note(note_id: int, patch: NotePatch, user: dict = Depends(current_user)):
    return notes.update_note(user["id"], note_id, patch.title, patch.body)


@router.delete("/notes/{note_id}", status_code=204)
def delete_note(note_id: int, user: dict = Depends(current_user)):
    notes.delete_note(user["id"], note_id)
