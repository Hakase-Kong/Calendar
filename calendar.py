import streamlit as st
import pandas as pd
from datetime import date, datetime
import calendar

# =========================================================
# AI 운용 리스크 캘린더 - Streamlit MVP
# ---------------------------------------------------------
# 실행 방법:
# 1) pip install streamlit pandas
# 2) streamlit run app.py
# =========================================================

st.set_page_config(
    page_title="AI 운용 리스크 캘린더",
    page_icon="📅",
    layout="wide",
)

# -----------------------------
# 1. 샘플 이벤트 데이터
# -----------------------------
# 실제 구현 시에는 경제지표 API, 뉴스 API, RSS, 크롤링 데이터 등으로 대체 가능

SAMPLE_EVENTS = [
    {
        "date": "2026-06-03",
        "category": "물가",
        "title": "한국 CPI 발표",
        "detail": "국내 소비자물가지수 발표. 예상보다 높은 물가 흐름 확인.",
        "impact": "medium",
    },
    {
        "date": "2026-06-03",
        "category": "금리",
        "title": "미국채 10년물 금리 상승",
        "detail": "미국 경기지표 호조와 연준 인사 발언 영향으로 장기금리 상승.",
        "impact": "high",
    },
    {
        "date": "2026-06-05",
        "category": "고용",
        "title": "미국 고용보고서 발표",
        "detail": "비농업 고용 증가폭이 시장 예상치를 상회. 임금 상승률도 견조.",
        "impact": "high",
    },
    {
        "date": "2026-06-05",
        "category": "환율",
        "title": "원/달러 환율 상승",
        "detail": "달러 강세와 위험자산 선호 약화로 원/달러 환율 상승.",
        "impact": "high",
    },
    {
        "date": "2026-06-10",
        "category": "정책",
        "title": "한국은행 금통위 의사록 공개",
        "detail": "일부 위원이 물가 경계와 금융안정 리스크를 언급.",
        "impact": "medium",
    },
    {
        "date": "2026-06-12",
        "category": "물가",
        "title": "미국 CPI 예상치 상회",
        "detail": "미국 CPI가 컨센서스를 상회하며 금리 인하 기대가 약화.",
        "impact": "high",
    },
    {
        "date": "2026-06-12",
        "category": "금리",
        "title": "미국채 금리 급등",
        "detail": "CPI 서프라이즈 이후 미국채 10년물 금리 상승.",
        "impact": "high",
    },
    {
        "date": "2026-06-12",
        "category": "주식",
        "title": "국내 성장주 약세",
        "detail": "금리 상승 부담으로 반도체·2차전지 등 성장주 중심 약세.",
        "impact": "medium",
    },
    {
        "date": "2026-06-18",
        "category": "정책",
        "title": "FOMC 결과 발표",
        "detail": "연준은 기준금리를 동결했으나 점도표상 인하 횟수 전망이 축소.",
        "impact": "high",
    },
    {
        "date": "2026-06-18",
        "category": "환율",
        "title": "달러 강세 확대",
        "detail": "매파적 FOMC 해석으로 달러 인덱스 상승.",
        "impact": "high",
    },
    {
        "date": "2026-06-24",
        "category": "유가",
        "title": "국제유가 상승",
        "detail": "중동 지정학 리스크와 감산 연장 기대감으로 WTI 상승.",
        "impact": "medium",
    },
    {
        "date": "2026-06-24",
        "category": "신용",
        "title": "회사채 스프레드 확대",
        "detail": "금리 변동성 확대와 위험회피 심리로 크레딧 스프레드 확대.",
        "impact": "high",
    },
]

CATEGORY_TO_RISK = {
    "물가": ["금리 리스크", "채권 평가손익", "실질금리", "대체투자 할인율"],
    "금리": ["듀레이션", "채권 평가손익", "재투자수익률", "할인율"],
    "고용": ["통화정책", "달러", "장기금리", "위험자산"],
    "환율": ["외화자산 환산효과", "환헤지 비용", "환율 변동성"],
    "정책": ["중앙은행 정책", "금리 경로", "시장 변동성"],
    "주식": ["위험자산", "고PER 업종", "변동성"],
    "유가": ["인플레이션", "기업 마진", "산업별 손익"],
    "신용": ["크레딧 스프레드", "회사채 평가", "손상위험", "유동성"],
}

CATEGORY_BADGE = {
    "물가": "🟠 물가",
    "금리": "🔵 금리",
    "고용": "🟣 고용",
    "환율": "🟢 환율",
    "정책": "⚫ 정책",
    "주식": "🔴 주식",
    "유가": "🟤 유가",
    "신용": "🟡 신용",
}

IMPACT_LABEL = {
    "high": "높음",
    "medium": "보통",
    "low": "낮음",
}

# -----------------------------
# 2. 데이터 처리 함수
# -----------------------------

def load_events() -> pd.DataFrame:
    df = pd.DataFrame(SAMPLE_EVENTS)
    df["date"] = pd.to_datetime(df["date"]).dt.date
    return df


def get_events_by_date(df: pd.DataFrame, selected_date: date) -> pd.DataFrame:
    return df[df["date"] == selected_date].copy()


def get_month_events(df: pd.DataFrame, year: int, month: int) -> pd.DataFrame:
    return df[(pd.to_datetime(df["date"]).dt.year == year) & (pd.to_datetime(df["date"]).dt.month == month)].copy()


def collect_risk_keywords(events: pd.DataFrame) -> list[str]:
    keywords = []
    for category in events["category"].unique():
        keywords.extend(CATEGORY_TO_RISK.get(category, []))
    return sorted(set(keywords))


def infer_core_risk(events: pd.DataFrame) -> str:
    categories = set(events["category"].tolist())
    if {"물가", "금리", "환율"}.issubset(categories):
        return "금리·환율 리스크가 동시에 확대된 하루로 해석됩니다."
    if "금리" in categories and "신용" in categories:
        return "금리 변동성과 크레딧 스프레드 리스크가 함께 부각된 하루입니다."
    if "물가" in categories or "고용" in categories:
        return "통화정책 경로와 장기금리 방향성에 대한 민감도가 높아진 하루입니다."
    if "환율" in categories:
        return "외화자산 환산효과와 환헤지 비용 점검이 필요한 하루입니다."
    if "유가" in categories:
        return "물가 재상승과 산업별 마진 압박 가능성을 점검해야 하는 하루입니다."
    if "정책" in categories:
        return "중앙은행 정책 변화와 시장금리 경로를 점검해야 하는 하루입니다."
    return "시장 변동성 확대 가능성을 점검할 필요가 있는 하루입니다."


def generate_insurance_risk_report(selected_date: date, events: pd.DataFrame) -> str:
    if events.empty:
        return "해당 날짜에는 등록된 경제지표나 주요 이슈가 없습니다."

    date_text = selected_date.strftime("%Y년 %m월 %d일")
    event_lines = []
    for _, row in events.iterrows():
        event_lines.append(f"- [{row['category']}] {row['title']}: {row['detail']}")

    risk_keywords = collect_risk_keywords(events)
    core_risk = infer_core_risk(events)

    categories = set(events["category"].tolist())

    bond_comment = "장기금리 상승 또는 금리 변동성 확대는 기존 보유채권 평가손익에 부담으로 작용할 수 있습니다. 다만 신규 매수 관점에서는 금리 매력도가 개선될 수 있습니다."
    credit_comment = "금리 변동성이 확대되거나 위험회피 심리가 강화될 경우 회사채 스프레드 확대 가능성을 점검해야 합니다. 저신용 등급과 장기 크레딧물의 민감도가 커질 수 있습니다."
    equity_comment = "금리 상승과 할인율 부담은 성장주와 고PER 업종에 부정적으로 작용할 수 있습니다. 위험자산 선호가 약화되는지 확인이 필요합니다."
    fx_comment = "원/달러 환율 상승은 외화자산 환산가치에는 우호적일 수 있으나, 환헤지 비용과 환율 변동성 확대 가능성을 함께 점검해야 합니다."
    alt_comment = "금리와 할인율 상승은 부동산·인프라 등 장기 현금흐름 자산의 평가가치에 부담으로 작용할 수 있습니다."
    liquidity_comment = "시장 변동성이 확대될 경우 단기 유동성 확보 필요성과 매도 가능 자산의 유동성을 점검해야 합니다."

    if "유가" in categories:
        equity_comment += " 유가 상승은 항공·화학 등 원가 민감 업종에는 부담이고, 에너지 관련 업종에는 차별적 영향을 줄 수 있습니다."

    if "신용" in categories:
        credit_comment += " 특히 스프레드 확대가 신규 발행시장 위축으로 이어지는지 확인할 필요가 있습니다."

    questions = [
        "금리 상승을 보유채권 평가손 부담으로 볼 것인지, 신규 매수 기회로 볼 것인지?",
        "환율 변화에 따른 외화자산 환산효과와 환헤지 비용을 함께 점검했는지?",
        "장기 현금흐름 자산의 할인율 민감도 점검이 필요한지?",
        "크레딧 스프레드 확대 가능성에 대비해 저신용 자산 점검이 필요한지?",
    ]

    if "정책" in categories or "고용" in categories or "물가" in categories:
        questions.insert(0, "이번 이벤트가 기준금리 경로와 장기금리 방향성에 주는 의미는 무엇인지?")
    if "유가" in categories:
        questions.append("유가 상승이 물가와 산업별 이익 전망에 미치는 영향을 반영해야 하는지?")

    risk_keyword_text = ", ".join(risk_keywords) if risk_keywords else "시장 변동성"

    report = f"""
# {date_text} 운용 리스크 해석

## 1. 오늘의 주요 이벤트
{chr(10).join(event_lines)}

## 2. 핵심 리스크 요약
오늘의 이벤트는 **{risk_keyword_text}** 와 관련이 큽니다.  
{core_risk}

## 3. 보험사 운용 관점 해석

### 채권
{bond_comment}

### 크레딧
{credit_comment}

### 주식
{equity_comment}

### 외화자산
{fx_comment}

### 대체투자
{alt_comment}

### 유동성
{liquidity_comment}

## 4. 확인이 필요한 질문
{chr(10).join([f"- {q}" for q in questions])}

## 5. 한 줄 결론
오늘은 **{risk_keyword_text}** 관점의 점검이 필요합니다. 특히 채권 평가손익, 환헤지 비용, 크레딧 스프레드, 장기자산 할인율 민감도를 함께 확인하는 것이 좋습니다.
"""
    return report.strip()


def generate_weekly_summary(df: pd.DataFrame, start_date: date, end_date: date) -> str:
    period_df = df[(df["date"] >= start_date) & (df["date"] <= end_date)].copy()
    if period_df.empty:
        return "선택한 기간에 등록된 이벤트가 없습니다."

    category_counts = period_df["category"].value_counts().to_dict()
    high_events = period_df[period_df["impact"] == "high"]
    risk_keywords = collect_risk_keywords(period_df)

    category_text = "\n".join([f"- {cat}: {cnt}건" for cat, cnt in category_counts.items()])
    high_text = "\n".join([
        f"- {row['date'].strftime('%m/%d')} [{row['category']}] {row['title']}"
        for _, row in high_events.iterrows()
    ]) or "- 고중요도 이벤트 없음"

    return f"""
# 주간 운용 리스크 리뷰

## 기간
{start_date.strftime('%Y.%m.%d')} ~ {end_date.strftime('%Y.%m.%d')}

## 이벤트 분포
{category_text}

## 고중요도 이벤트
{high_text}

## 이번 주 핵심 리스크 키워드
{', '.join(risk_keywords)}

## 보험사 운용 관점 요약
이번 주는 {', '.join(risk_keywords[:5])} 관련 이슈가 집중되었습니다. 금리·환율·크레딧·대체투자 할인율 등 보험사 자산운용의 주요 리스크 요인과 연결해 점검할 필요가 있습니다.

## 다음 회의 체크포인트
- 금리 변동이 보유채권 평가손익과 신규 매수 수익률에 미친 영향을 구분해서 볼 필요가 있습니다.
- 환율 변화에 따른 외화자산 환산효과와 헤지 비용을 함께 점검해야 합니다.
- 크레딧 스프레드 확대 가능성이 회사채 포트폴리오에 주는 영향을 확인해야 합니다.
- 장기 현금흐름 자산의 할인율 민감도를 점검해야 합니다.
""".strip()

# -----------------------------
# 3. UI 렌더링 함수
# -----------------------------

def render_calendar(df: pd.DataFrame, year: int, month: int):
    month_cal = calendar.monthcalendar(year, month)
    month_events = get_month_events(df, year, month)

    st.subheader(f"{year}년 {month}월 리스크 캘린더")

    week_cols = st.columns(7)
    weekdays = ["월", "화", "수", "목", "금", "토", "일"]
    for col, wd in zip(week_cols, weekdays):
        col.markdown(f"**{wd}**")

    selected = None

    for week in month_cal:
        cols = st.columns(7)
        for col, day in zip(cols, week):
            if day == 0:
                col.write("")
                continue

            current_date = date(year, month, day)
            day_events = get_events_by_date(df, current_date)
            event_count = len(day_events)
            high_count = len(day_events[day_events["impact"] == "high"])

            label = f"{day}"
            if event_count > 0:
                label += f"\n이벤트 {event_count}건"
                if high_count > 0:
                    label += f" / 중요 {high_count}건"

            if col.button(label, key=f"day-{current_date}", use_container_width=True):
                selected = current_date

            if event_count > 0:
                preview = ", ".join(day_events["category"].unique().tolist())
                col.caption(preview)

    return selected


def render_event_table(events: pd.DataFrame):
    if events.empty:
        st.info("선택한 날짜에 등록된 이벤트가 없습니다.")
        return

    display_df = events.copy()
    display_df["태그"] = display_df["category"].map(CATEGORY_BADGE)
    display_df["중요도"] = display_df["impact"].map(IMPACT_LABEL)
    display_df = display_df[["태그", "title", "detail", "중요도"]]
    display_df.columns = ["분류", "이벤트", "내용", "중요도"]
    st.dataframe(display_df, use_container_width=True, hide_index=True)

# -----------------------------
# 4. Streamlit 메인 앱
# -----------------------------

df = load_events()

st.title("📅 AI 운용 리스크 캘린더")
st.caption("공개 경제지표·뉴스 이벤트를 보험사 자산운용 리스크 언어로 변환하는 데모 앱")

with st.sidebar:
    st.header("설정")
    selected_year = st.selectbox("연도", [2026], index=0)
    selected_month = st.selectbox("월", list(range(1, 13)), index=5)

    st.divider()
    st.markdown("### 리스크 태그")
    for category, badge in CATEGORY_BADGE.items():
        st.markdown(f"- {badge}")

    st.divider()
    st.markdown("### 데모 설명")
    st.info(
        "캘린더에서 이벤트가 있는 날짜를 클릭하면, 해당 날짜의 경제지표와 뉴스를 보험사 운용 리스크 관점으로 해석합니다."
    )

# 날짜 선택 상태 관리
if "selected_date" not in st.session_state:
    st.session_state.selected_date = date(2026, 6, 12)

calendar_selected_date = render_calendar(df, selected_year, selected_month)
if calendar_selected_date:
    st.session_state.selected_date = calendar_selected_date

st.divider()

selected_date = st.session_state.selected_date
selected_events = get_events_by_date(df, selected_date)

left, right = st.columns([1, 1.15])

with left:
    st.subheader(f"선택 날짜: {selected_date.strftime('%Y-%m-%d')}")
    render_event_table(selected_events)

    st.markdown("### 이벤트 직접 추가")
    with st.form("add_event_form"):
        input_date = st.date_input("날짜", value=selected_date)
        input_category = st.selectbox("분류", list(CATEGORY_BADGE.keys()))
        input_title = st.text_input("이벤트명", placeholder="예: 미국 CPI 예상치 상회")
        input_detail = st.text_area("상세 내용", placeholder="예: CPI가 컨센서스를 상회하며 금리 인하 기대 약화")
        input_impact = st.selectbox("중요도", ["high", "medium", "low"], format_func=lambda x: IMPACT_LABEL[x])
        submitted = st.form_submit_button("해석 미리보기 생성")

    if submitted:
        temp_events = selected_events.copy()
        new_event = pd.DataFrame([
            {
                "date": input_date,
                "category": input_category,
                "title": input_title or "사용자 입력 이벤트",
                "detail": input_detail or "상세 내용 없음",
                "impact": input_impact,
            }
        ])
        temp_events = pd.concat([temp_events, new_event], ignore_index=True)
        st.session_state.preview_events = temp_events
        st.success("입력한 이벤트를 포함해 오른쪽 해석 템플릿을 갱신했습니다.")

with right:
    st.subheader("보험사 운용 리스크 해석 템플릿")

    report_events = st.session_state.get("preview_events", selected_events)
    report = generate_insurance_risk_report(selected_date, report_events)

    st.markdown(report)

    st.download_button(
        label="리포트 Markdown 다운로드",
        data=report,
        file_name=f"risk_report_{selected_date.strftime('%Y%m%d')}.md",
        mime="text/markdown",
        use_container_width=True,
    )

st.divider()

st.subheader("주간 리스크 리뷰")
week_start = st.date_input("시작일", value=date(2026, 6, 1), key="week_start")
week_end = st.date_input("종료일", value=date(2026, 6, 7), key="week_end")

if st.button("주간 리뷰 생성", use_container_width=True):
    weekly_report = generate_weekly_summary(df, week_start, week_end)
    st.markdown(weekly_report)
    st.download_button(
        label="주간 리뷰 Markdown 다운로드",
        data=weekly_report,
        file_name=f"weekly_risk_review_{week_start.strftime('%Y%m%d')}_{week_end.strftime('%Y%m%d')}.md",
        mime="text/markdown",
        use_container_width=True,
    )

st.divider()
st.caption("※ 본 앱은 내부 운용 데이터 없이 공개 이벤트를 보험사 운용 리스크 언어로 재가공하는 MVP 예시입니다. 실제 투자판단 또는 리스크관리 시스템을 대체하지 않습니다.")
