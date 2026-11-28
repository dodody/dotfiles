# /// script
# dependencies = ["psycopg[binary]"]
# ///
"""dev DB에서 테스트 계정의 가입 국가(user_profiles.country_code)를 조회·변경한다.

user_profiles.country_code는 트리거로 변경이 막혀 있고, 같은 트랜잭션에서
`crushpop.signup_country_correction` 설정을 주면 변경과 함께
dashboard_signup_country_changes에 이력이 남는다.

사용법:
  # 조회 (계정 지정: --email + --auth-type, --public-id, --id 중 하나)
  uv run ~/.codex/skills/brand-variant-check/scripts/set_country.py --email <이메일> --auth-type google
  # 변경
  uv run ~/.codex/skills/brand-variant-check/scripts/set_country.py --email <이메일> --auth-type google --country JP
접속 주소는 ~/.config/crushpop/dev-db.env 의 DEV_POSTGRES_URL을 읽는다.
"""
import argparse
import json
import os
import re
import sys

import psycopg

ENV_FILE = os.path.expanduser("~/.config/crushpop/dev-db.env")


def dev_url() -> str:
    with open(ENV_FILE) as f:
        for line in f:
            m = re.match(r"\s*DEV_POSTGRES_URL\s*=\s*'?([^'\n]+)'?", line)
            if m:
                url = m.group(1)
                if "-dev" not in url:
                    sys.exit("DEV_POSTGRES_URL이 dev DB 주소로 보이지 않아 중단합니다.")
                return url
    sys.exit(f"{ENV_FILE}에 DEV_POSTGRES_URL이 없습니다.")


def main() -> int:
    ap = argparse.ArgumentParser()
    key = ap.add_mutually_exclusive_group(required=True)
    key.add_argument("--public-id")
    key.add_argument("--id", type=int)
    key.add_argument("--email", help="로그인 계정 이메일(user_authentications)")
    ap.add_argument("--auth-type", help="--email과 함께 로그인 방식으로 좁힌다(google, kakao, line, apple 등)")
    ap.add_argument("--country", help="바꿀 국가 코드(예: KR, JP). 없으면 조회만 한다.")
    ap.add_argument("--reason", default="brand-variant-check 화면 비교 테스트")
    a = ap.parse_args()

    if a.public_id:
        where, val = ("public_id = %s", a.public_id)
    elif a.email:
        where, val = (
            "id IN (SELECT user_profile_id FROM crushpop.user_authentications "
            "WHERE email_normalized = lower(btrim(%s)) AND deleted_at IS NULL"
            + (" AND auth_type = %s)" if a.auth_type else ")"),
            (a.email, a.auth_type) if a.auth_type else a.email,
        )
    else:
        where, val = ("id = %s", a.id)
    with psycopg.connect(dev_url(), connect_timeout=10) as conn:
        rows = conn.execute(
            f"SELECT id, public_id, name, country_code FROM crushpop.user_profiles "
            f"WHERE {where} AND deleted_at IS NULL",
            val if isinstance(val, tuple) else (val,),
        ).fetchall()
        if not rows:
            sys.exit("계정을 찾지 못했습니다.")
        if len(rows) > 1:
            for r in rows:
                print(f"후보 id={r[0]} public_id={r[1]} name={r[2]} 국가={r[3]}")
            sys.exit("계정이 여러 개라 중단합니다. --id나 --public-id로 지정하세요.")
        row = rows[0]
        uid, public_id, name, current = row
        print(f"계정 id={uid} public_id={public_id} name={name} 현재 국가={current}")
        if not a.country or a.country == current:
            return 0

        correction = json.dumps({
            "user_profile_id": str(uid),
            "previous_country_code": current,
            "country_code": a.country,
            "reason": a.reason,
            "changed_by": "brand-variant-check",
        })
        with conn.transaction():
            conn.execute("SELECT set_config('crushpop.signup_country_correction', %s, true)", (correction,))
            conn.execute("UPDATE crushpop.user_profiles SET country_code = %s WHERE id = %s", (a.country, uid))
        print(f"국가 변경: {current} → {a.country} (되돌릴 때 --country {current})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
