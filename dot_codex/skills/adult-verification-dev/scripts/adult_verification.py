#!/usr/bin/env python3
"""crushpop/offblank dev DB에서 테스트 계정의 성인인증 상태를 조회·설정·해제한다.

접속 정보: ~/.config/crushpop/dev-db.env 의 POSTGRES_URL (회사 IP에서만 접속 가능)
실행: ~/project/crispy-chatbot/.venv/bin/python -I <이 파일> <command> ...

판정 규칙(BE services/adult_consent.py):
- 가입 국가 KR  → KCP: user_identity_verification_states → events → identity_profiles.adult_verified_at 이 365일 이내
- 가입 국가 그 외 → 팝업 동의: user_profiles.adult_consent_at 존재 + adult_consent_version == 현재 버전
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import subprocess
import sys
import uuid
from datetime import date, datetime, timedelta, timezone

import asyncpg

ENV_FILE = os.path.expanduser("~/.config/crushpop/dev-db.env")
BE_REPO = os.path.expanduser("~/project/crispy-chatbot")
VALID_DAYS = 365
TEST_CI_PREFIX = "devtest-"
FALLBACK_CONSENT_VERSION = "2026-10-13-v1"


def db_url() -> str:
    with open(ENV_FILE) as f:
        for line in f:
            if line.startswith("POSTGRES_URL="):
                url = line.split("=", 1)[1].strip().replace("postgresql+asyncpg://", "postgresql://")
                host = url.rsplit("@", 1)[-1]
                if "-dev." not in host:
                    sys.exit("dev DB가 아닌 주소라 중단합니다.")
                return url
    sys.exit(f"{ENV_FILE}에 POSTGRES_URL이 없습니다.")


def current_consent_version() -> str:
    """BE origin/development의 ADULT_CONSENT_VERSION을 읽는다."""
    try:
        subprocess.run(["git", "-C", BE_REPO, "fetch", "-q", "origin", "development"], check=False, timeout=30)
        src = subprocess.check_output(
            ["git", "-C", BE_REPO, "show", "origin/development:services/adult_consent.py"], text=True
        )
        m = re.search(r'ADULT_CONSENT_VERSION\s*=\s*"([^"]+)"', src)
        if m:
            return m.group(1)
    except Exception:
        pass
    return FALLBACK_CONSENT_VERSION


async def resolve_user(c: asyncpg.Connection, a: argparse.Namespace) -> asyncpg.Record:
    if a.user_id:
        rows = await c.fetch("select * from crushpop.user_profiles where id=$1", a.user_id)
    elif a.public_id:
        rows = await c.fetch("select * from crushpop.user_profiles where public_id=$1", a.public_id)
    else:
        rows = await c.fetch(
            """select distinct p.* from crushpop.user_profiles p
               join crushpop.user_authentications ua on ua.user_profile_id=p.id
               where lower(ua.email)=lower($1) and ua.deleted_at is null""",
            a.email,
        )
    rows = [r for r in rows if r["deleted_at"] is None]
    if not rows:
        sys.exit("대상 계정을 찾지 못했습니다.")
    if len(rows) > 1:
        print("여러 계정이 걸립니다. --user-id로 지정하세요:")
        for r in rows:
            print(f"  user_id={r['id']} public_id={r['public_id']} name={r['name']} country={r['country_code']}")
        sys.exit(1)
    return rows[0]


async def status(c: asyncpg.Connection, user_id: int, version: str) -> dict:
    p = await c.fetchrow("select * from crushpop.user_profiles where id=$1", user_id)
    k = await c.fetchrow(
        """select s.identity_profile_id, s.last_verification_event_id, ip.ci, ip.adult_verified_at,
                  e.verification_type, e.verified_at
           from crushpop.user_identity_verification_states s
           join crushpop.identity_verification_events e on e.id=s.last_verification_event_id
           join crushpop.identity_profiles ip on ip.id=s.identity_profile_id
           where s.user_profile_id=$1""",
        user_id,
    )
    auths = await c.fetch(
        "select auth_type, email from crushpop.user_authentications where user_profile_id=$1 and deleted_at is null",
        user_id,
    )
    now = datetime.now(timezone.utc)
    kcp_valid = bool(k and k["adult_verified_at"] and k["adult_verified_at"] + timedelta(days=VALID_DAYS) >= now)
    method = "kcp" if p["country_code"] == "KR" else "popup_consent"
    consent_ok = p["adult_consent_at"] is not None and p["adult_consent_version"] == version
    allowed = kcp_valid if method == "kcp" else consent_ok
    return {
        "user_id": p["id"],
        "public_id": p["public_id"],
        "name": p["name"],
        "logins": [f"{a['auth_type']}:{a['email']}" for a in auths],
        "country_code": p["country_code"],
        "method": method,
        "adult_content_allowed": allowed,
        "safe_only(stored)": p["safe_only"],
        "safe_only(effective)": p["safe_only"] or not allowed,
        "kcp": None if not k else {
            "identity_profile_id": k["identity_profile_id"],
            "is_test_data": k["ci"].startswith(TEST_CI_PREFIX),
            "adult_verified_at": k["adult_verified_at"],
            "valid": kcp_valid,
            "event_type": k["verification_type"],
        },
        "consent": {"at": p["adult_consent_at"], "version": p["adult_consent_version"], "current_version": version},
    }


def show(title: str, s: dict) -> None:
    print(f"== {title}")
    print(json.dumps(s, ensure_ascii=False, indent=2, default=str))


async def delete_kcp(c: asyncpg.Connection, user_id: int) -> None:
    state = await c.fetchrow(
        """select s.*, ip.ci from crushpop.user_identity_verification_states s
           join crushpop.identity_profiles ip on ip.id=s.identity_profile_id where s.user_profile_id=$1""",
        user_id,
    )
    if state and not state["ci"].startswith(TEST_CI_PREFIX):
        # 실제 KCP 인증이었다면 되돌릴 수 있게 백업을 출력한다.
        print("BACKUP(real KCP state) " + json.dumps(
            {"user_profile_id": user_id, "identity_profile_id": state["identity_profile_id"],
             "last_verification_event_id": state["last_verification_event_id"]}))
    await c.execute("delete from crushpop.user_identity_verification_states where user_profile_id=$1", user_id)
    test_ids = [r["id"] for r in await c.fetch(
        """select distinct ip.id from crushpop.identity_profiles ip
           join crushpop.identity_verification_events e on e.identity_profile_id=ip.id
           where e.user_profile_id=$1 and ip.ci like $2""",
        user_id, TEST_CI_PREFIX + "%",
    )]
    if test_ids:
        await c.execute("delete from crushpop.identity_verification_events where identity_profile_id = any($1::bigint[])", test_ids)
        await c.execute("delete from crushpop.identity_profiles where id = any($1::bigint[])", test_ids)


async def add_kcp(c: asyncpg.Connection, user_id: int, verified_at: datetime, adult: bool) -> None:
    await delete_kcp(c, user_id)
    token = f"{TEST_CI_PREFIX}{user_id}-{uuid.uuid4().hex[:12]}"
    birth = date(1990, 1, 1) if adult else date(datetime.now().year - 15, 1, 1)
    pid = await c.fetchval(
        """insert into crushpop.identity_profiles (ci, di, name, birth_date, gender, is_foreigner, adult_verified_at, metadata)
           values ($1, $1, 'DEV 테스트', $2, 'M', false, $3, '{"source":"adult-verification-dev skill"}'::jsonb) returning id""",
        token, birth, verified_at if adult else None,
    )
    eid = await c.fetchval(
        """insert into crushpop.identity_verification_events (identity_profile_id, user_profile_id, provider, verification_type, verified_at, payload)
           values ($1, $2, 'kcp', $3, $4, '{"source":"adult-verification-dev skill"}'::jsonb) returning id""",
        pid, user_id, "adult" if adult else "identity", verified_at,
    )
    await c.execute(
        """insert into crushpop.user_identity_verification_states (user_profile_id, identity_profile_id, last_verification_event_id)
           values ($1, $2, $3)""",
        user_id, pid, eid,
    )


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["status", "verify", "unverify", "safe-only"])
    who = ap.add_mutually_exclusive_group(required=True)
    who.add_argument("--email")
    who.add_argument("--user-id", type=int)
    who.add_argument("--public-id")
    ap.add_argument("--method", choices=["auto", "kcp", "consent", "both"], default="auto",
                    help="auto=가입 국가 기준(KR→kcp, 그 외→consent)")
    ap.add_argument("--days-ago", type=int, default=0, help="verify 시 인증 시각을 N일 전으로(366 이상이면 만료 상태)")
    ap.add_argument("--identity-only", action="store_true", help="KCP 본인인증만(미성년, 성인 아님) 상태로 넣기")
    ap.add_argument("--consent-version", help="verify 시 동의 버전 지정(구버전 동의 테스트용)")
    ap.add_argument("--safe-only", dest="safe_only_value", choices=["on", "off"],
                    help="safe-only 명령: on/off. verify에 같이 주면 함께 설정")
    a = ap.parse_args()

    version = current_consent_version()
    c = await asyncpg.connect(db_url(), timeout=10)
    try:
        user = await resolve_user(c, a)
        uid = user["id"]
        method = a.method
        if method == "auto":
            method = "kcp" if user["country_code"] == "KR" else "consent"
        before = await status(c, uid, version)
        if a.command == "status":
            show("status", before)
            return
        show("before", before)
        async with c.transaction():
            if a.command == "verify":
                at = datetime.now(timezone.utc) - timedelta(days=a.days_ago)
                if method in ("kcp", "both"):
                    await add_kcp(c, uid, at, adult=not a.identity_only)
                if method in ("consent", "both"):
                    await c.execute(
                        "update crushpop.user_profiles set adult_consent_at=$2, adult_consent_version=$3 where id=$1",
                        uid, at, a.consent_version or version,
                    )
            elif a.command == "unverify":
                if method in ("kcp", "both"):
                    await delete_kcp(c, uid)
                if method in ("consent", "both"):
                    await c.execute(
                        "update crushpop.user_profiles set adult_consent_at=null, adult_consent_version=null where id=$1", uid
                    )
            if a.safe_only_value:
                await c.execute("update crushpop.user_profiles set safe_only=$2 where id=$1", uid, a.safe_only_value == "on")
            elif a.command == "safe-only":
                sys.exit("--safe-only on|off 를 지정하세요.")
        show("after", await status(c, uid, version))
    finally:
        await c.close()


if __name__ == "__main__":
    asyncio.run(main())
