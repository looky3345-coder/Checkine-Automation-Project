"""
휴가 비즈니스 로직 단위 테스트 (DB/HTTP 불필요).

검증 대상:
  - calc_business_days: 주말·공휴일 제외 영업일 계산
  - calc_entitlement: 근로기준법 제60조 연차 일수 계산
"""
import datetime
import pytest

from services.leave_service import calc_business_days, calc_entitlement


class TestCalcBusinessDays:
    def test_single_weekday(self):
        # 화요일 하루
        d = datetime.date(2026, 7, 14)
        assert calc_business_days(d, d) == 1.0

    def test_single_saturday(self):
        # 토요일은 영업일 아님
        sat = datetime.date(2026, 7, 11)
        assert calc_business_days(sat, sat) == 0.0

    def test_single_sunday(self):
        sun = datetime.date(2026, 7, 12)
        assert calc_business_days(sun, sun) == 0.0

    def test_full_work_week(self):
        # 월~금 = 5영업일
        mon = datetime.date(2026, 7, 6)
        fri = datetime.date(2026, 7, 10)
        assert calc_business_days(mon, fri) == 5.0

    def test_week_including_weekend(self):
        # 금~다음주 월 → 금1 + 월1 = 2영업일
        fri = datetime.date(2026, 7, 10)
        mon = datetime.date(2026, 7, 13)
        assert calc_business_days(fri, mon) == 2.0

    def test_korean_public_holiday_excluded(self):
        # 2026-08-15 광복절 (토요일이 아닌 연도: 2025-08-15 금요일)
        d = datetime.date(2025, 8, 15)
        assert calc_business_days(d, d) == 0.0

    def test_chuseok_holiday(self):
        # 2025 추석: 10-05(일)~10-07(화), 대체공휴일 10-08(수)
        # 10-06(월)~10-08(수) 3일 모두 공휴일 → 영업일 0
        start = datetime.date(2025, 10, 6)
        end = datetime.date(2025, 10, 8)
        assert calc_business_days(start, end) == 0.0

    def test_new_year(self):
        # 2026-01-01 신정 (목요일)
        d = datetime.date(2026, 1, 1)
        assert calc_business_days(d, d) == 0.0

    def test_range_crosses_month(self):
        # 2026-07-30(목)~2026-08-03(월) → 목금월 = 3영업일
        start = datetime.date(2026, 7, 30)
        end = datetime.date(2026, 8, 3)
        assert calc_business_days(start, end) == 3.0


class TestCalcEntitlement:
    def _hire(self, years_ago: float) -> datetime.date:
        today = datetime.date(2026, 7, 15)
        days = int(years_ago * 365.25)
        return today - datetime.timedelta(days=days)

    def test_less_than_1_month(self):
        # 입사 0개월 → 0일
        hire = datetime.date(2026, 7, 14)
        ref = datetime.date(2026, 7, 15)
        assert calc_entitlement(hire, ref) == 0.0

    def test_exactly_1_month(self):
        hire = datetime.date(2026, 6, 15)
        ref = datetime.date(2026, 7, 15)
        assert calc_entitlement(hire, ref) == 1.0

    def test_6_months(self):
        hire = datetime.date(2026, 1, 15)
        ref = datetime.date(2026, 7, 15)
        assert calc_entitlement(hire, ref) == 6.0

    def test_11_months_capped_at_11(self):
        # 11개월 → 11일 (1년 미만 최대)
        hire = datetime.date(2025, 8, 15)
        ref = datetime.date(2026, 7, 15)
        assert calc_entitlement(hire, ref) == 11.0

    def test_1_year(self):
        # 입사 후 366일(윤년 없는 1년+1일) → 1년 이상 → 15일
        # 365.25로 나누면 365일=0.999로 1년 미만 판정되므로 하루 더 추가
        hire = datetime.date(2025, 7, 14)
        ref = datetime.date(2026, 7, 15)
        assert calc_entitlement(hire, ref) == 15.0

    def test_2_years(self):
        # 2년 이상 3년 미만 → 15일
        hire = datetime.date(2024, 7, 15)
        ref = datetime.date(2026, 7, 15)
        assert calc_entitlement(hire, ref) == 15.0

    def test_3_years(self):
        # 3년 차 → 15 + floor((3-1)/2) = 16일
        hire = datetime.date(2023, 7, 15)
        ref = datetime.date(2026, 7, 15)
        assert calc_entitlement(hire, ref) == 16.0

    def test_5_years(self):
        # 5년 이상 → 15 + floor((5-1)/2) = 17일
        # 2021-07-14→2026-07-15: 1827일 / 365.25 ≈ 5.001 → 5년 이상
        hire = datetime.date(2021, 7, 14)
        ref = datetime.date(2026, 7, 15)
        assert calc_entitlement(hire, ref) == 17.0

    def test_25_years_capped(self):
        # 25년 → 최대 25일
        hire = datetime.date(2001, 7, 15)
        ref = datetime.date(2026, 7, 15)
        assert calc_entitlement(hire, ref) == 25.0

    def test_30_years_still_capped(self):
        # 30년도 25일 초과 불가
        hire = datetime.date(1996, 7, 15)
        ref = datetime.date(2026, 7, 15)
        assert calc_entitlement(hire, ref) == 25.0
