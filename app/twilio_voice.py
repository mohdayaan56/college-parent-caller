"""Twilio Voice callbacks for the existing keypad-only faculty announcement."""

from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
import time
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlencode
from xml.etree import ElementTree as ET

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse, Response

from app.audio_cache import cache_path, call_audio_status, valid_audio
from app.conversation import close_session, create_session, get_session

router = APIRouter()


@dataclass
class PendingCall:
    phone: str
    account_sid: str
    auth_token: str
    public_base: str
    session_id: str
    greeting: str
    expires_at: float
    call_sid: str = ""
    next_step: int = 1
    responses: dict[str, str] = field(default_factory=dict)
    audio: dict[str, Path] = field(default_factory=dict)


_pending: dict[str, PendingCall] = {}


def _digits(value: str) -> str:
    return "".join(char for char in str(value) if char.isdigit())[-10:]


def arm_call(phone: str, account_sid: str, auth_token: str, public_base: str) -> dict:
    if not public_base.startswith("https://") or public_base.rstrip("/").count("/") != 2:
        raise ValueError("PublicHttpsBase must be an HTTPS origin without a path")
    if not account_sid.startswith("AC") or not auth_token:
        raise ValueError("A Twilio Account SID and Auth Token are required")
    for key, item in list(_pending.items()):
        if item.expires_at <= time.monotonic():
            cancel_call(key)
    if len(_pending) >= 64:
        raise RuntimeError("Too many pending Twilio calls")
    session = create_session(phone)
    opening = session.greeting()
    if opening.hangup:
        close_session(session.session_id)
        raise ValueError("The parent number has no unambiguous student record")
    if not call_audio_status(session)["ready"]:
        close_session(session.session_id)
        raise ValueError("Prepare announcement audio before dialing")
    token = secrets.token_urlsafe(32)
    base = public_base.rstrip("/")
    _pending[token] = PendingCall(phone, account_sid, auth_token, base,
                                  session.session_id, opening.reply,
                                  time.monotonic() + 1800)
    return {"url": f"{base}/twilio/answer/{token}", "expires_in": 1800, "token": token}


def cancel_call(token: str) -> None:
    item = _pending.pop(token, None)
    if item:
        close_session(item.session_id)


def _get_call(token: str) -> PendingCall:
    item = _pending.get(token)
    if not item or item.expires_at <= time.monotonic():
        if item:
            cancel_call(token)
        raise HTTPException(404, "Unknown or expired call")
    return item


def valid_twilio_signature(auth_token: str, signature: str, url: str,
                           fields: dict[str, str]) -> bool:
    signed = url + "".join(key + value for key, value in sorted(fields.items()))
    digest = hmac.new(auth_token.encode("utf-8"), signed.encode("utf-8"), hashlib.sha1).digest()
    expected = base64.b64encode(digest).decode("ascii")
    return bool(signature) and hmac.compare_digest(signature, expected)


async def _validated_fields(request: Request, item: PendingCall) -> dict[str, str]:
    form = await request.form()
    fields = {str(key): str(value) for key, value in form.items()}
    url = item.public_base + request.url.path
    if request.url.query:
        url += "?" + request.url.query
    if not valid_twilio_signature(item.auth_token,
                                  request.headers.get("X-Twilio-Signature", ""),
                                  url, fields):
        raise HTTPException(403, "Invalid Twilio signature")
    if fields.get("AccountSid") != item.account_sid or _digits(fields.get("To", "")) != _digits(item.phone):
        raise HTTPException(403, "Call does not match the prepared parent")
    call_sid = fields.get("CallSid", "")
    if not call_sid.startswith("CA"):
        raise HTTPException(403, "Missing Twilio Call SID")
    if item.call_sid and item.call_sid != call_sid:
        raise HTTPException(403, "Call SID changed")
    item.call_sid = call_sid
    return fields


def _twiml(item: PendingCall, token: str, text: str, language: str,
           hangup: bool = False) -> str:
    path = cache_path(text, language)
    if not valid_audio(path):
        raise HTTPException(503, "Prepared announcement audio is missing")
    digest = path.stem
    item.audio[digest] = path
    audio_url = f"{item.public_base}/twilio/audio/{token}/{digest}.wav"
    root = ET.Element("Response")
    if hangup:
        ET.SubElement(root, "Play").text = audio_url
        ET.SubElement(root, "Hangup")
    else:
        action = f"{item.public_base}/twilio/turn/{token}?{urlencode({'step': item.next_step})}"
        gather = ET.SubElement(root, "Gather", {
            "input": "dtmf", "numDigits": "1", "timeout": "10",
            "actionOnEmptyResult": "true", "method": "POST", "action": action,
        })
        ET.SubElement(gather, "Play").text = audio_url
    return ET.tostring(root, encoding="unicode", xml_declaration=True)


def _xml(value: str) -> Response:
    return Response(value, media_type="application/xml")


@router.post("/twilio/answer/{token}")
async def answer_call(token: str, request: Request):
    item = _get_call(token)
    await _validated_fields(request, item)
    if "answer" not in item.responses:
        item.responses["answer"] = _twiml(item, token, item.greeting, "en")
    return _xml(item.responses["answer"])


@router.post("/twilio/turn/{token}")
async def keypad_turn(token: str, request: Request):
    item = _get_call(token)
    fields = await _validated_fields(request, item)
    try:
        step = int(request.query_params.get("step", ""))
    except ValueError as exc:
        raise HTTPException(400, "Invalid turn number") from exc
    if step < 1 or step > item.next_step:
        raise HTTPException(409, "Out-of-order turn")
    cache_key = f"turn-{step}"
    if cache_key in item.responses:
        return _xml(item.responses[cache_key])
    session = get_session(item.session_id)
    if not session:
        raise HTTPException(410, "Call session ended")
    turn = session.handle_text(fields.get("Digits", ""))
    item.next_step += 1
    result = _twiml(item, token, turn.reply, session.language, turn.hangup)
    item.responses[cache_key] = result
    return _xml(result)


@router.get("/twilio/audio/{token}/{digest}.wav")
def call_audio(token: str, digest: str):
    item = _get_call(token)
    path = item.audio.get(digest)
    if not path or not valid_audio(path):
        raise HTTPException(404, "Audio unavailable")
    return FileResponse(path, media_type="audio/wav",
                        headers={"Cache-Control": "private, max-age=0, no-store"})
