#!/usr/bin/env python3
"""crushpop/offblank dev DB의 구조를 보고, 조회·수정·복원한다.

접속 정보: ~/.config/crushpop/dev-db.env 의 POSTGRES_URL (회사 IP에서만 접속 가능)
실행: ~/project/crispy-chatbot/.venv/bin/python -I <이 파일> <command> ...
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
from datetime import datetime
from urllib.parse import urlsplit

import asyncpg

ENV_FILE = os.path.expanduser("~/.config/crushpop/dev-db.env")
SNAPSHOT_DIR = os.path.expanduser("~/.local/state/crushpop-dev-db")
WRITE_KEYWORDS = {"insert", "update", "delete", "with", "select"}


def db_url() -> str:
    with open(ENV_FILE) as f:
        for line in f:
            if line.startswith("POSTGRES_URL="):
                url = line.split("=", 1)[1].strip().strip("'\"").replace("postgresql+asyncpg://", "postgresql://")
                if "-dev." not in (urlsplit(url).hostname or ""):
                    sys.exit("dev DB가 아닌 주소라 중단합니다.")
                return url
    sys.exit(f"{ENV_FILE}에 POSTGRES_URL이 없습니다.")


def show(rows: list, limit: int = 100) -> None:
    for r in rows[:limit]:
        print(json.dumps(dict(r), ensure_ascii=False, default=str))
    print(f"({len(rows)}행{f', {limit}행까지만 표시' if len(rows) > limit else ''})")


def check_statements(statements: list[str]) -> None:
    for sql in statements:
        words = re.findall(r"[a-z]+", re.sub(r"--[^\n]*|/\*.*?\*/", " ", sql, flags=re.S).lower())
        if not words or words[0] not in WRITE_KEYWORDS:
            sys.exit("exec는 데이터 변경(insert·update·delete)만 실행합니다. 구조 변경과 테이블 비우기는 사용자 확인이 필요합니다.")


async def table_name(c: asyncpg.Connection, name: str) -> str:
    """스키마를 생략하면 crushpop으로 보고, 따옴표 처리된 실제 테이블 이름을 돌려준다."""
    schema, _, table = name.rpartition(".")
    found = await c.fetchval(
        """select format('%I.%I', n.nspname, r.relname) from pg_class r join pg_namespace n on n.oid=r.relnamespace
           where n.nspname=$1 and r.relname=$2 and r.relkind in ('r','p')""",
        schema or "crushpop", table,
    )
    return found or sys.exit(f"테이블을 찾지 못했습니다: {name}")


async def primary_key(c: asyncpg.Connection, table: str) -> list[str]:
    return [r["name"] for r in await c.fetch(
        """select quote_ident(a.attname) as name from pg_index i
           join pg_attribute a on a.attrelid=i.indrelid and a.attnum=any(i.indkey)
           where i.indrelid=$1::text::regclass and i.indisprimary""", table)]


async def cmd_tables(c: asyncpg.Connection, a: argparse.Namespace) -> None:
    show(await c.fetch(
        """select n.nspname || '.' || r.relname as table, r.reltuples::bigint as approx_rows
           from pg_class r join pg_namespace n on n.oid=r.relnamespace
           where r.relkind in ('r','p') and not r.relispartition
             and n.nspname not in ('pg_catalog','information_schema') and r.relname ilike '%' || $1 || '%'
           order by 1""", a.pattern), 500)


async def cmd_schema(c: asyncpg.Connection, a: argparse.Namespace) -> None:
    t = await table_name(c, a.table)
    print(f"== {t} 컬럼")
    show(await c.fetch(
        """select a.attname as column, format_type(a.atttypid, a.atttypmod) as type, a.attnotnull as not_null,
                  pg_get_expr(d.adbin, d.adrelid) as default, a.attgenerated <> '' as generated
           from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum
           where a.attrelid=$1::text::regclass and a.attnum>0 and not a.attisdropped order by a.attnum""", t), 500)
    print("== 제약 조건")
    show(await c.fetch("select conname, pg_get_constraintdef(oid) as def from pg_constraint where conrelid=$1::text::regclass", t))
    print("== 이 테이블을 참조하는 외래 키(CASCADE면 행 삭제 시 함께 삭제됨)")
    show(await c.fetch("""select conrelid::regclass::text as from_table, pg_get_constraintdef(oid) as def
                          from pg_constraint where confrelid=$1::text::regclass and contype='f'""", t))
    print("== 트리거")
    show(await c.fetch("select pg_get_triggerdef(oid) as def from pg_trigger where tgrelid=$1::text::regclass and not tgisinternal", t))


async def cmd_query(c: asyncpg.Connection, a: argparse.Namespace) -> None:
    async with c.transaction(readonly=True):
        show(await c.fetch(a.sql), a.limit)


async def cmd_exec(c: asyncpg.Connection, a: argparse.Namespace) -> None:
    check_statements(a.sql)
    tx = c.transaction()
    await tx.start()
    try:
        snapshots = []
        for spec in a.snapshot:
            name, sep, where = spec.partition(":")
            if not sep or not where.strip():
                sys.exit("--snapshot은 '테이블:조건' 형식입니다.")
            t = await table_name(c, name.strip())
            rows = await c.fetch(f"select to_jsonb(x)::text as j from {t} x where {where}")
            if len(rows) > a.max_rows:
                sys.exit(f"스냅샷 대상이 {len(rows)}행이라 중단합니다(--max-rows {a.max_rows}).")
            snapshots.append({"table": t, "where": where, "rows": [r["j"] for r in rows]})
            print(f"스냅샷 {t}: {len(rows)}행")
        for sql in a.sql:
            # prepare는 한 번에 한 문장만 허용한다. 여러 문장은 --sql을 반복한다.
            st = await c.prepare(sql)
            rows = await st.fetch()
            status = st.get_statusmsg()
            print(status)
            if rows:
                show(rows)
            count = status.split()[-1]
            if not status.startswith("SELECT") and count.isdigit() and int(count) > a.max_rows:
                sys.exit(f"{count}행이 바뀌어 전체를 취소했습니다. 조건을 확인하고 의도한 수면 --max-rows를 올리세요.")
        if a.dry_run:
            await tx.rollback()
            print("dry-run: 저장하지 않고 취소했습니다.")
            return
        if snapshots:
            os.makedirs(SNAPSHOT_DIR, mode=0o700, exist_ok=True)
            path = os.path.join(SNAPSHOT_DIR, datetime.now().strftime("%Y%m%d-%H%M%S-%f") + ".json")
            with open(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
                json.dump({"sql": a.sql, "snapshots": snapshots}, f, ensure_ascii=False, indent=2)
            print(f"복원 파일: {path}")
        await tx.commit()
        print("저장했습니다.")
    except BaseException:
        if c.is_in_transaction():
            await tx.rollback()
        raise


async def cmd_restore(c: asyncpg.Connection, a: argparse.Namespace) -> None:
    with open(os.path.expanduser(a.file)) as f:
        data = json.load(f)
    tx = c.transaction()
    await tx.start()
    try:
        for s in data["snapshots"]:
            t, pk = s["table"], await primary_key(c, s["table"])
            if not pk:
                sys.exit(f"{t}에 기본 키가 없어 자동 복원할 수 없습니다.")
            cols = [r["name"] for r in await c.fetch(
                """select quote_ident(attname) as name from pg_attribute
                   where attrelid=$1::text::regclass and attnum>0 and not attisdropped and attgenerated=''""", t)]
            others = [x for x in cols if x not in pk]
            source = f"jsonb_populate_record(null::{t}, $1::text::jsonb) s"
            match = " and ".join(f"t.{k}=s.{k}" for k in pk)
            for row in s["rows"]:
                if await c.fetchval(f"select exists(select 1 from {t} t, {source} where {match})", row):
                    if others:
                        sets = ", ".join(f"{x}=s.{x}" for x in others)
                        await c.execute(f"update {t} t set {sets} from {source} where {match}", row)
                else:
                    names = ", ".join(cols)
                    values = ", ".join(f"s.{x}" for x in cols)
                    await c.execute(f"insert into {t} ({names}) overriding system value select {values} from {source}", row)
            print(f"복원 {t}: {len(s['rows'])}행")
        if a.dry_run:
            await tx.rollback()
            print("dry-run: 저장하지 않고 취소했습니다.")
        else:
            await tx.commit()
            print("저장했습니다. 테스트 중 새로 넣은 행은 지우지 않으니 따로 확인하세요.")
    except BaseException:
        if c.is_in_transaction():
            await tx.rollback()
        raise


async def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("tables", help="테이블 이름 검색")
    p.add_argument("pattern", nargs="?", default="")
    p.set_defaults(run=cmd_tables)
    p = sub.add_parser("schema", help="컬럼·제약·외래 키·트리거 보기")
    p.add_argument("table")
    p.set_defaults(run=cmd_schema)
    p = sub.add_parser("query", help="읽기 전용 조회")
    p.add_argument("sql")
    p.add_argument("--limit", type=int, default=100)
    p.set_defaults(run=cmd_query)
    p = sub.add_parser("exec", help="데이터 변경(전체가 한 트랜잭션)")
    p.add_argument("--sql", action="append", required=True, help="한 문장씩, 여러 번 지정 가능")
    p.add_argument("--snapshot", action="append", default=[], help="바꾸기 전에 저장할 행 '테이블:조건', 여러 번 지정 가능")
    p.add_argument("--max-rows", type=int, default=100, help="한 문장이 이보다 많이 바꾸면 취소")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(run=cmd_exec)
    p = sub.add_parser("restore", help="스냅샷 파일로 되돌리기")
    p.add_argument("file")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(run=cmd_restore)
    a = ap.parse_args()

    try:
        c = await asyncpg.connect(db_url(), timeout=10, server_settings={
            "application_name": "dev-db-test-skill", "statement_timeout": "30000", "lock_timeout": "5000"})
    except (TimeoutError, OSError) as e:
        sys.exit(f"dev DB에 연결하지 못했습니다({type(e).__name__}). 해외 VPN이 켜져 있으면 끄고, 회사 네트워크인지 확인하세요(SKILL.md의 VPN 제어).")
    try:
        await a.run(c, a)
    except asyncpg.PostgresError as e:
        sys.exit(f"DB 오류: {type(e).__name__}: {e}")
    finally:
        await c.close()


if __name__ == "__main__":
    asyncio.run(main())
