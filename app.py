import streamlit as st
import datetime
import json
import os

# 페이지 기본 설정 (모바일 브라우저 탭 대응)
st.set_page_config(
    page_title="나만의 경제 신문 대시보드", 
    page_icon="📰", 
    layout="wide",
    initial_sidebar_state="collapsed"  # 모바일에서 사이드바가 기본으로 접히도록 설정
)

# 데이터 저장 디렉토리 설정
DATA_DIR = "economic_data"
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

# --- 1. 패스워드 보안 인증 로직 ---
def check_password():
    """비밀번호 확인 함수. 맞으면 True, 틀리면 패스워드 입력창 표시"""
    def password_entered():
        # Streamlit Secrets 또는 로컬 기본 비밀번호('1234') 비교
        correct_password = st.secrets.get("PASSWORD", "1234")
        if st.session_state["password_input"] == correct_password:
            st.session_state["password_correct"] = True
            del st.session_state["password_input"]  # 보안을 위해 세션에서 즉시 삭제
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        # 첫 접속 시 로그인 화면 출력
        st.subheader("🔒 보안 접속")
        st.text_input(
            "대시보드 비밀번호를 입력하세요.", 
            type="password", 
            on_change=password_entered, 
            key="password_input"
        )
        st.info("💡 초기 비밀번호는 '1234'입니다. (배포 시 변경 가능)")
        return False
    elif not st.session_state["password_correct"]:
        # 비밀번호 오류 시
        st.subheader("🔒 보안 접속")
        st.text_input(
            "대시보드 비밀번호를 입력하세요.", 
            type="password", 
            on_change=password_entered, 
            key="password_input"
        )
        st.error("❌ 비밀번호가 올바르지 않습니다. 다시 입력해주세요.")
        return False
    else:
        # 인증 통과
        return True

# --- 2. 데이터 저장 및 로드 로직 (JSON 파일 기반 데이터베이스) ---
def get_file_path(date_str):
    return os.path.join(DATA_DIR, f"{date_str}.json")

def load_report(date_str):
    path = get_file_path(date_str)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None

def save_report(date_str, data):
    path = get_file_path(date_str)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# 샘플 데이터 생성 (데이터가 없을 때 대시보드가 정상 작동하는지 확인용)
def create_sample_data_if_empty(date_str):
    if load_report(date_str) is None:
        sample = {
            "kospi": "2,650.12 (▲ 1.2%)",
            "usd_krw": "1,342.50 (▼ 0.3%)",
            "nasdaq": "16,274.94 (▲ 0.8%)",
            "summary": """### 🚀 1. 반도체 전성시대 재진입
* AI 반도체 수요 폭발로 인해 관련 기업들의 실적이 예상치를 크게 웃돌고 있습니다.
* 외국인 투자자들의 순매수세가 집중되고 있는 양상입니다.

### 💵 2. 환율 안정을 향한 숨고르기
* 미 연준의 금리 인하 기대감이 반영되며 달러 인덱스가 소폭 하락했습니다.
* 원/달러 환율은 당분간 1,340원대에서 박스권을 형성할 것으로 보입니다.

### 🏠 3. 부동산 시장 양극화 심화
* 수도권 중심의 급매물 소진 이후 거래량이 소폭 회복세이나, 지방은 여전히 미분양 리스크가 지속되고 있습니다."""
        }
        save_report(date_str, sample)

# --- 3. 메인 애플리케이션 실행 ---
if check_password():
    
    # 오늘 날짜 기준 샘플 생성
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    create_sample_data_if_empty(today_str)
    
    # 상단 타이틀 (모바일 가독성을 위해 간결하게)
    st.title("📰 Daily Economic Insight")
    st.caption(f"🔄 동기화 시간: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    st.markdown("---")
    
    # 사이드바 설정 (과거 데이터 조회용)
    st.sidebar.header("🗓️ 리포트 아카이브")
    selected_date = st.sidebar.date_input("조회할 날짜 선택", datetime.date.today())
    date_str = selected_date.strftime("%Y-%m-%d")
    
    # 선택된 날짜의 데이터 로드
    report_data = load_report(date_str)
    
    if report_data:
        # 주요 경제 지표 (모바일에서는 화면 폭에 맞춰 자동으로 세로 배열 또는 가로 최적화됨)
        st.subheader("📊 주요 시장 지표")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(label="코스피 지수", value=report_data.get("kospi", "데이터 없음"))
        with col2:
            st.metric(label="원/달러 환율", value=report_data.get("usd_krw", "데이터 없음"))
        with col3:
            st.metric(label="나스닥 지수", value=report_data.get("nasdaq", "데이터 없음"))
            
        st.markdown("---")
        
        # AI 요약 리포트 본문
        st.subheader(f"🤖 {date_str} AI 종합 리포트")
        st.markdown(report_data.get("summary", "요약된 본문 내용이 없습니다."))
        
    else:
        st.warning(f"⚠️ {date_str} 날짜의 경제 리포트 데이터가 존재하지 않습니다.")
        st.info("💡 크롤러 프로그램이 해당 날짜에 데이터를 수집하여 JSON 파일로 저장해야 대시보드에 나타납니다.")