# -*- coding: utf-8 -*-
"""main.py 의 정제() 가 고친 것을 지키는 테스트."""
import csv

import pytest

import config
from main import 내보내기, 읽기, 정제

설정 = config.설정()


def 행(과목, 시간):
    """테스트용 행 하나를 만든다."""
    return {"날짜": "2026-03-03", "과목": 과목, "시간": 시간}


def test_정상_행은_남는다():
    남김, 버림 = 정제([행("수학", "67")], 설정)
    assert 남김 == [("2026-03-03", "수학", 67)]


def test_비어_있는_시간은_버린다():
    남김, 버림 = 정제([행("수학", "")], 설정)
    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1


@pytest.mark.parametrize("시간, 남는가", [
    ("0", True), ("1", True), ("599", True), ("600", True), ("601", False),
])
def test_경계값_600은_유효하다(시간, 남는가):
    남김, 버림 = 정제([행("수학", 시간)], 설정)
    assert (len(남김) == 1) == 남는가


def test_같은_과목은_하나로_센다():
    행들 = [행("수학", "60"), 행("수학 ", "30"), 행("수 학", "20"), 행("Math", "10")]
    남김, 버림 = 정제(행들, 설정)
    assert {분류 for _, 분류, _ in 남김} == {"수학"}
    assert sum(값 for _, _, 값 in 남김) == 120


def test_없는_파일은_오류를_낸다():
    with pytest.raises(FileNotFoundError):
        읽기("data/없는파일.csv")


def test_실제_데이터는_102행에서_98행이_남고_과목은_네_가지다():
    남김, 버림 = 정제(읽기(설정["파일"]), 설정)
    assert len(남김) == 98
    assert {분류 for _, 분류, _ in 남김} == {"영어", "수학", "프로그래밍", "물리"}


def test_내보낸_CSV는_제목줄과_분류별_한_줄을_가진다(tmp_path):
    경로 = tmp_path / "out.csv"
    내보내기({"수학": 90, "영어": 30}, {"수학": 2, "영어": 1}, {"수학": 60, "영어": 30}, 경로)
    with open(경로, encoding="utf-8-sig", newline="") as f:
        줄들 = list(csv.reader(f))
    assert 줄들[0] == ["분류", "합계", "건수", "최댓값"]
    assert 줄들[1] == ["수학", "90", "2", "60"]
    assert len(줄들) == 3