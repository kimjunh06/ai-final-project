# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv
import sys

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            원값 = 원값.strip()
            if 원값.endswith("시간"):      # "1.7시간" → 102분
                값 = round(float(원값[:-2]) * 60)
            elif 원값.endswith("분"):      # "55분" → 55분
                값 = int(원값[:-1])
            else:
                값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류마다 [합계, 건수, 최댓값] 을 한 번 돌면서 구한다."""
    묶음 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 묶음:
            묶음[분류] = [0, 0, 값]
        묶음[분류][0] = 묶음[분류][0] + 값
        묶음[분류][1] = 묶음[분류][1] + 1
        if 값 > 묶음[분류][2]:
            묶음[분류][2] = 값
    return 묶음


def 표_찍기(제목, 표, 단위):
    """{분류: 숫자} 표를 큰 값부터 한 줄씩 찍는다."""
    print()
    print("[%s]" % 제목)
    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    묶음 = 묶기(남김)

    표_찍기("분류별 합계", {분류: 셋[0] for 분류, 셋 in 묶음.items()}, 단위)
    표_찍기("분류별 건수", {분류: 셋[1] for 분류, 셋 in 묶음.items()}, "건")
    표_찍기("분류별 최댓값", {분류: 셋[2] for 분류, 셋 in 묶음.items()}, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def 종목_찾기(남김, 종목, 설정):
    묶음 = 묶기(남김)
    단위 = 설정["단위"]

    if 종목 not in 묶음:
        print()
        print("'%s' 종목은 기록에 없습니다." % 종목)
        print("있는 종목: " + ", ".join(sorted(묶음)))
        return False

    합계, 건수, 최댓값 = 묶음[종목]
    평균 = 합계 / 건수  # 묶음에 있으면 건수는 1 이상이다

    print()
    print("[%s]" % 종목)
    print("  합계   %10s %s" % (format(합계, ","), 단위))
    print("  건수   %10s 건" % 건수)
    print("  최댓값 %10s %s" % (format(최댓값, ","), 단위))
    print("  평균   %10.1f %s" % (평균, 단위))
    return True


def main():
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)

    # 종목을 함께 주면(python main.py 운동기록 수영) 그 종목만 추가로 찍는다
    if len(sys.argv) >= 3:
        if not 종목_찾기(남김, sys.argv[2], 설정):
            sys.exit(1)


if __name__ == "__main__":
    main()
