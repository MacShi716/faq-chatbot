# -*- coding: utf-8 -*-
"""캠퍼스맵 위치 FAQ(지도 번호 1~44)의 답변 문구·링크·출처를 한곳에서 만든다.

faq.csv 의 지도 행은 지도 번호(map_no)와 장소 이름(place_ko, place_zh)만 적고 answer·answer_zh·source 는 비워 둔다.
문구나 링크를 고칠 때는 이 파일만 고치면 44행에 똑같이 반영된다.
"""

from __future__ import annotations

import re

MAP_URL = "https://inews.kyungnam.ac.kr/bbs/view.html?idxno=39517"
MAP_SOURCE = f"경남대 2026 캠퍼스맵(월영소식 2026-04-02) {MAP_URL}"

# 지도에는 층·호실이 없다. 지어내지 않도록 답변마다 같은 안내를 붙인다.
ANSWER_KO = (
    "{place}{particle} 경남대 캠퍼스맵 {no}번에 있습니다. "
    "(지도에는 건물 내 층·호실 정보가 없으니 구체적인 호실은 학과/건물 안내에서 확인하세요.) 캠퍼스맵: {url}"
)
ANSWER_ZH = "{place}在庆南大学校园地图 {no} 号（地图上没有楼内楼层和房间号，具体位置请向系办公室或楼内指引确认）。校园地图：{url}"

MAP_COLUMNS = ("map_no", "place_ko", "place_zh")
_GENERATED_COLUMNS = ("answer", "answer_zh", "source")

_TRAILING_PAREN = re.compile(r"\([^()]*\)$")
_NAME_SPLIT = re.compile(r"[()（），,]")
# 한글이 아닌 끝 글자 중 받침 소리로 끝나는 것: L·M·N·R(엘·엠·엔·알), 0·1·3·6·7·8(영·일·삼·육·칠·팔)
_CONSONANT_ENDINGS = frozenset("LMNRlmnr013678")


def topic_particle(name: str) -> str:
    """이름 뒤에 붙일 보조사 '은'/'는'. 끝의 괄호 설명은 빼고 본다('서문(IC)' → '문' → '은')."""
    last = _TRAILING_PAREN.sub("", name.strip())[-1:]
    if "가" <= last <= "힣":
        return "은" if (ord(last) - ord("가")) % 28 else "는"
    return "은" if last in _CONSONANT_ENDINGS else "는"


def answer_ko(no: int, place: str) -> str:
    return ANSWER_KO.format(place=place, particle=topic_particle(place), no=no, url=MAP_URL)


def answer_zh(no: int, place: str) -> str:
    return ANSWER_ZH.format(place=place, no=no, url=MAP_URL)


def place_names(row: dict) -> tuple[str, ...]:
    """지도 행의 공식 이름들: place_ko·place_zh 를 괄호·쉼표에서 나눈 것.

    예: "성훈관(제3공학관)" + "成训馆（第三工学馆，성훈관）" → ("성훈관", "제3공학관", "成训馆", "第三工学馆").
    """
    names: list[str] = []
    for col in ("place_ko", "place_zh"):
        for name in _NAME_SPLIT.split(row.get(col) or ""):
            name = name.strip()
            if name and name not in names:
                names.append(name)
    return tuple(names)


def expand_row(row: dict) -> dict:
    """faq.csv 한 행(dict)의 지도 답변을 채운다. map_no 가 없는 행은 그대로 돌려준다.

    지도 행에 손으로 쓴 answer·answer_zh·source 가 남아 있으면 ValueError(문구가 두 곳에 생기지 않게 한다).
    """
    raw_no = (row.get("map_no") or "").strip()
    if not raw_no:
        return row
    if not raw_no.isdigit() or int(raw_no) < 1:
        raise ValueError(f"map_no 는 1 이상의 숫자여야 합니다: {raw_no!r}")
    place_ko = (row.get("place_ko") or "").strip()
    place_zh = (row.get("place_zh") or "").strip()
    if not place_ko or not place_zh:
        raise ValueError("지도 행은 place_ko 와 place_zh 가 필요합니다.")
    written = [col for col in _GENERATED_COLUMNS if (row.get(col) or "").strip()]
    if written:
        raise ValueError(f"지도 행은 {'·'.join(written)} 을(를) 비워 둡니다(문구는 campus_map.py 가 만듭니다).")
    no = int(raw_no)
    return {**row, "answer": answer_ko(no, place_ko), "answer_zh": answer_zh(no, place_zh), "source": MAP_SOURCE}
