import streamlit as st
import plotly.graph_objects as go

st.set_page_config(
    page_title="MBTI Career Guide",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 다크 모드에 맞춘 미니멀 커스텀 CSS
st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        margin-bottom: 0.2rem;
        color: #f9fafb;
    }
    .sub-title {
        font-size: 1rem;
        color: #9ca3af;
        margin-bottom: 2rem;
    }
    .job-card {
        border: 1px solid #374151;
        border-radius: 10px;
        padding: 1.4rem;
        height: 100%;
        background-color: #1f2937;
    }
    .job-rank {
        font-size: 0.8rem;
        font-weight: 600;
        color: #38bdf8;
        letter-spacing: 0.05em;
        margin-bottom: 0.4rem;
    }
    .job-title {
        font-size: 1.25rem;
        font-weight: 700;
        color: #f9fafb;
        margin-bottom: 0.6rem;
    }
    .job-desc {
        font-size: 0.92rem;
        color: #d1d5db;
        line-height: 1.5;
        margin-bottom: 1rem;
    }
    .tag {
        display: inline-block;
        background-color: #374151;
        color: #e5e7eb;
        font-size: 0.78rem;
        padding: 0.2rem 0.6rem;
        border-radius: 4px;
        margin-right: 0.3rem;
        margin-bottom: 0.3rem;
    }
    .summary-box {
        background-color: #1f2937;
        border-left: 3px solid #38bdf8;
        padding: 1.2rem 1.4rem;
        margin-top: 1rem;
        font-size: 0.96rem;
        line-height: 1.6;
        color: #e5e7eb;
        border-radius: 0 6px 6px 0;
    }
</style>
""", unsafe_allow_html=True)

# 데이터 (6각형 스탯: 분석력, 창의력, 협업력, 실행력, 소통력, 집중력)
MBTI_DATA = {
    "INTJ": {
        "summary": "복잡한 시스템을 구조화하고 장기적인 전략을 설계하는 데 강점이 있는 유형입니다.",
        "partner": "ENFP, ENTP",
        "stats": {"분석력": 95, "창의력": 80, "협업력": 60, "실행력": 85, "소통력": 65, "집중력": 95},
        "jobs": [
            ("반도체 설계 엔지니어", "복잡한 회로를 구조적으로 분석하고 전력·성능을 최적화합니다.", ["시스템설계", "논리분석", "최적화"]),
            ("데이터 사이언티스트", "방대한 데이터에서 패턴을 추출해 예측 모델을 구축합니다.", ["통계", "알고리즘", "인사이트"]),
            ("전략 기획자", "장기적인 비전을 세우고 효율적인 문제 해결 구조를 만듭니다.", ["기획", "로드맵", "리서치"]),
        ]
    },
    "INTP": {
        "summary": "추상적인 이론과 원리를 깊이 탐구하고 독창적인 해법을 찾는 유형입니다.",
        "partner": "ENTJ, ENFJ",
        "stats": {"분석력": 95, "창의력": 90, "협업력": 55, "실행력": 70, "소통력": 60, "집중력": 95},
        "jobs": [
            ("인공지능(AI) 연구원", "새로운 모델과 알고리즘을 탐구하고 실험을 통해 성능을 높입니다.", ["딥러닝", "논문리서치", "실험"]),
            ("소프트웨어 아키텍트", "확장 가능하고 논리적인 소프트웨어 전체 구조를 설계합니다.", ["구조설계", "문제해결", "코드품질"]),
            ("양자컴퓨팅 연구원", "차세대 하드웨어와 물리·정보 이론의 경계를 탐구합니다.", ["기초과학", "하드웨어", "이론탐구"]),
        ]
    },
    "ENTJ": {
        "summary": "명확한 목표 설정과 강한 추진력으로 조직과 프로젝트를 이끄는 유형입니다.",
        "partner": "INTP, INFP",
        "stats": {"분석력": 85, "창의력": 75, "협업력": 75, "실행력": 95, "소통력": 85, "집중력": 85},
        "jobs": [
            ("IT 프로덕트 매니저(PM)", "제품의 방향을 정의하고 개발·디자인 팀을 조율해 출시를 이끕니다.", ["리더십", "우선순위", "의사결정"]),
            ("기술 창업가(CEO)", "비전을 현실화하기 위해 자원과 인력을 효율적으로 조직합니다.", ["추진력", "비즈니스", "전략"]),
            ("경영 컨설턴트", "기업의 핵심 문제를 진단하고 과감한 개선 방안을 제시합니다.", ["진단", "설득", "효율화"]),
        ]
    },
    "ENTP": {
        "summary": "틀을 깨는 아이디어와 논리적 설득력으로 새로운 기회를 만드는 유형입니다.",
        "partner": "INFJ, INTJ",
        "stats": {"분석력": 80, "창의력": 95, "협업력": 75, "실행력": 70, "소통력": 90, "집중력": 65},
        "jobs": [
            ("신사업 개발자", "기존 시장의 빈틈을 찾아 새로운 서비스와 모델을 발굴합니다.", ["아이디어", "시장탐색", "유연성"]),
            ("UX/UI 기획자", "창의적인 발상으로 사용자 경험의 흐름을 혁신합니다.", ["사용자경험", "프로토타이핑", "트렌드"]),
            ("변리사", "기술적 이해도와 논리력을 결합해 지식재산권을 보호합니다.", ["기술이해", "법률", "논리"]),
        ]
    },
    "INFJ": {
        "summary": "깊은 통찰력과 공감 능력으로 사람과 시스템의 본질을 이해하는 유형입니다.",
        "partner": "ENTP, ENFP",
        "stats": {"분석력": 80, "창의력": 85, "협업력": 85, "실행력": 75, "소통력": 80, "집중력": 90},
        "jobs": [
            ("UX 리서처", "사용자의 숨은 니즈와 행동 원리를 파악해 제품 방향을 제안합니다.", ["인터뷰", "통찰", "정성분석"]),
            ("심리 상담사", "세심한 경청과 공감으로 타인의 내면적 성장을 돕습니다.", ["공감", "상담", "윤리"]),
            ("영화 감독 / 작가", "인간과 사회에 대한 시선을 완성도 높은 서사로 구현합니다.", ["스토리텔링", "연출", "관찰"]),
        ]
    },
    "INFP": {
        "summary": "풍부한 감수성과 진정성을 바탕으로 자신만의 가치와 세계관을 표현하는 유형입니다.",
        "partner": "ENFJ, ENTJ",
        "stats": {"분석력": 65, "창의력": 95, "협업력": 75, "실행력": 65, "소통력": 75, "집중력": 85},
        "jobs": [
            ("사운드 디자이너", "섬세한 청각적 감각으로 영상·게임에 감정을 입힙니다.", ["음향", "감각", "창작"]),
            ("소설가 / 에세이스트", "고유한 문체와 상상력으로 독자의 공감을 이끌어냅니다.", ["글쓰기", "상상력", "표현"]),
            ("아트 테라피스트", "예술 매체를 활용해 정서적 회복과 자기 표현을 지원합니다.", ["예술", "치유", "배려"]),
        ]
    },
    "ENFJ": {
        "summary": "타인의 가능성을 발견하고 긍정적인 방향으로 이끄는 소통형 리더 유형입니다.",
        "partner": "INFP, ISFP",
        "stats": {"분석력": 70, "창의력": 80, "협업력": 95, "실행력": 85, "소통력": 95, "집중력": 75},
        "jobs": [
            ("교육 기획자 / 강사", "학습자의 성장을 이끌어내는 커리큘럼과 환경을 설계합니다.", ["멘토링", "전달력", "기획"]),
            ("조직문화 매니저", "구성원 간의 신뢰를 높이고 건강한 협업 문화를 만듭니다.", ["소통", "조율", "피플"]),
            ("PR / 홍보 전문가", "진정성 있는 메시지로 브랜드의 가치를 대중에 전달합니다.", ["메시징", "네트워킹", "설득"]),
        ]
    },
    "ENFP": {
        "summary": "넘치는 호기심과 에너지로 사람과 아이디어를 연결하는 유형입니다.",
        "partner": "INTJ, INFJ",
        "stats": {"분석력": 65, "창의력": 95, "협업력": 90, "실행력": 70, "소통력": 95, "집중력": 60},
        "jobs": [
            ("크리에이티브 디렉터", "새로운 콘셉트로 캠페인과 콘텐츠의 전체 방향을 총괄합니다.", ["콘셉트", "트렌드", "발산"]),
            ("미디어 PD", "대중이 반응할 이야기를 빠르게 포착해 콘텐츠로 완성합니다.", ["기획", "제작", "소통"]),
            ("브랜드 마케터", "스토리텔링으로 브랜드만의 정체성을 시장에 각인시킵니다.", ["스토리", "캠페인", "공감"]),
        ]
    },
    "ISTJ": {
        "summary": "원칙과 정확성을 중시하며 맡은 일을 끝까지 완수하는 신뢰형 유형입니다.",
        "partner": "ESFP, ESTP",
        "stats": {"분석력": 85, "창의력": 60, "협업력": 70, "실행력": 95, "소통력": 65, "집중력": 95},
        "jobs": [
            ("정보보안 전문가", "철저한 기준과 꼼꼼함으로 시스템의 취약점을 방어합니다.", ["보안", "원칙", "점검"]),
            ("회계사 / 세무사", "정확한 수치 검증과 규정 준수를 바탕으로 재무를 관리합니다.", ["정확성", "수치분석", "신뢰"]),
            ("QA 엔지니어", "세부 오류까지 놓치지 않고 제품의 완성도를 보증합니다.", ["테스트", "품질관리", "꼼꼼함"]),
        ]
    },
    "ISFJ": {
        "summary": "세심한 관찰력과 책임감으로 주변과 조직을 안정적으로 뒷받침하는 유형입니다.",
        "partner": "ESTP, ESFP",
        "stats": {"분석력": 70, "창의력": 65, "협업력": 90, "실행력": 90, "소통력": 80, "집중력": 85},
        "jobs": [
            ("HR 운영 담당자", "구성원의 필요를 세심히 챙기며 안정적인 업무 환경을 유지합니다.", ["지원", "관리", "배려"]),
            ("간호사 / 물리치료사", "현장에서 환자의 상태를 꼼꼼히 살피며 회복을 돕습니다.", ["책임감", "실무", "돌봄"]),
            ("아키비스트 / 사서", "정보와 자료를 체계적으로 분류하고 오래도록 보존합니다.", ["정리", "체계", "집중"]),
        ]
    },
    "ESTJ": {
        "summary": "체계적인 계획과 명확한 기준으로 결과를 만들어내는 실행가 유형입니다.",
        "partner": "ISFP, ISTP",
        "stats": {"분석력": 80, "창의력": 60, "협업력": 75, "실행력": 95, "소통력": 80, "집중력": 85},
        "jobs": [
            ("프로젝트 매니저", "일정·예산·리소스를 철저히 관리해 목표를 기한 내 달성합니다.", ["일정관리", "통제", "실행"]),
            ("공정 관리 엔지니어", "생산 흐름을 최적화하고 안정적인 품질과 수율을 유지합니다.", ["공정", "효율", "운영"]),
            ("법무 / 감사 전문가", "명확한 규정과 절차에 따라 조직의 리스크를 관리합니다.", ["컴플라이언스", "원칙", "검토"]),
        ]
    },
    "ESFJ": {
        "summary": "따뜻한 친화력과 협력적인 태도로 팀의 조화를 이끌어내는 유형입니다.",
        "partner": "ISFP, ISTP",
        "stats": {"분석력": 65, "창의력": 70, "협업력": 95, "실행력": 85, "소통력": 95, "집중력": 75},
        "jobs": [
            ("고객 성공 매니저(CSM)", "고객의 만족도를 세심히 관리하며 장기적인 신뢰를 쌓습니다.", ["관계관리", "응대", "유지"]),
            ("이벤트 / 행사 기획자", "원활한 소통으로 이해관계자를 조율해 행사를 완성합니다.", ["운영", "네트워킹", "조율"]),
            ("교사 / 강사", "안정적인 리더십으로 학습자의 참여와 협력을 이끌어냅니다.", ["지도", "공감", "소통"]),
        ]
    },
    "ISTP": {
        "summary": "도구와 시스템을 직접 다루며 현장의 문제를 냉철하게 해결하는 유형입니다.",
        "partner": "ESFJ, ESTJ",
        "stats": {"분석력": 90, "창의력": 75, "협업력": 60, "실행력": 85, "소통력": 55, "집중력": 95},
        "jobs": [
            ("임베디드 개발자", "하드웨어와 소프트웨어를 결합해 실물 기기를 제어합니다.", ["하드웨어", "제어", "디버깅"]),
            ("음향 엔지니어", "장비 운용과 신호 처리를 통해 최적의 사운드를 구현합니다.", ["신호처리", "장비", "실무"]),
            ("디지털 포렌식 분석관", "데이터 흔적을 추적하고 분석해 객관적 단서를 확보합니다.", ["분석", "추적", "집중력"]),
        ]
    },
    "ISFP": {
        "summary": "뛰어난 미적 감각과 유연함으로 자신만의 결과물을 빚어내는 유형입니다.",
        "partner": "ENFJ, ESFJ",
        "stats": {"분석력": 65, "창의력": 90, "협업력": 75, "실행력": 70, "소통력": 70, "집중력": 85},
        "jobs": [
            ("작곡가 / 프로듀서", "순간의 감정과 영감을 자유롭게 사운드와 멜로디로 풀어냅니다.", ["음악", "편곡", "감성"]),
            ("공간 / 인테리어 디자이너", "조화로운 색감과 배치를 통해 편안한 공간을 연출합니다.", ["미감", "공간", "디테일"]),
            ("영상 편집자", "섬세한 리듬감과 시각적 완성도로 콘텐츠의 밀도를 높입니다.", ["편집", "색보정", "리듬"]),
        ]
    },
    "ESTP": {
        "summary": "빠른 상황 판단력과 현장 적응력으로 즉각적인 성과를 내는 유형입니다.",
        "partner": "ISFJ, ISTJ",
        "stats": {"분석력": 75, "창의력": 75, "협업력": 80, "실행력": 95, "소통력": 85, "집중력": 70},
        "jobs": [
            ("기술 영업(Sales Engineer)", "현장의 요구를 빠르게 파악해 기술 솔루션을 설득력 있게 제안합니다.", ["협상", "기술", "대응력"]),
            ("스포츠 에이전트", "치열한 협상과 빠른 판단으로 선수의 가치를 극대화합니다.", ["네트워킹", "추진력", "현장"]),
            ("응급구조사 / 소방관", "위기 상황에서도 침착하고 신속하게 행동해 문제를 해결합니다.", ["순발력", "판단", "현장대응"]),
        ]
    },
    "ESFP": {
        "summary": "현장의 분위기를 읽고 에너지와 즐거움을 전파하는 실천형 유형입니다.",
        "partner": "ISFJ, ISTJ",
        "stats": {"분석력": 60, "창의력": 85, "협업력": 95, "실행력": 80, "소통력": 95, "집중력": 65},
        "jobs": [
            ("공연 기획자", "관객과 아티스트가 호흡하는 역동적인 무대를 설계합니다.", ["현장감각", "기획", "소통"]),
            ("크리에이터 / 방송인", "자연스러운 표현력과 순발력으로 대중과 활발히 소통합니다.", ["표현력", "트렌드", "매력"]),
            ("패션 / 비주얼 스타일리스트", "감각적인 트렌드 이해도로 개성과 콘셉트를 극대화합니다.", ["스타일", "트렌드", "시각"]),
        ]
    },
}

def make_radar_chart(stats_dict):
    categories = list(stats_dict.keys())
    values = list(stats_dict.values())
    categories_closed = categories + [categories[0]]
    values_closed = values + [values[0]]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values_closed,
        theta=categories_closed,
        fill='toself',
        fillcolor='rgba(56, 189, 248, 0.25)',
        line=dict(color='#38bdf8', width=2.5),
        marker=dict(size=7, color='#38bdf8'),
        hovertemplate='%{theta}: %{r}%<extra></extra>'
    ))

    fig.update_layout(
        polar=dict(
            gridshape='linear',
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                showticklabels=False,
                gridcolor='rgba(255, 255, 255, 0.15)',
                linecolor='rgba(0,0,0,0)'
            ),
            angularaxis=dict(
                tickfont=dict(size=14, color='#f3f4f6'),
                gridcolor='rgba(255, 255, 255, 0.15)',
                linecolor='rgba(255, 255, 255, 0.25)'
            ),
            bgcolor='rgba(0,0,0,0)'
        ),
        showlegend=False,
        margin=dict(l=40, r=40, t=30, b=30),
        height=320,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    return fig

# --- 상단 헤더 ---
st.markdown('<div class="main-title">MBTI Career Guide</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">성향 유형에 맞는 추천 직업과 핵심 역량 밸런스를 확인하세요.</div>', unsafe_allow_html=True)

# --- 선택 영역 ---
col_select, col_btn, col_empty = st.columns([2, 1, 3])
with col_select:
    selected_mbti = st.selectbox(
        "MBTI 유형 선택",
        options=list(MBTI_DATA.keys()),
        index=1,
        label_visibility="collapsed"
    )
with col_btn:
    submit = st.button("결과 보기", type="primary", use_container_width=True)

st.divider()

# --- 결과 영역 ---
if submit or "last_mbti" in st.session_state:
    if submit:
        st.session_state["last_mbti"] = selected_mbti

    current_mbti = st.session_state["last_mbti"]
    data = MBTI_DATA[current_mbti]

    # 1. 프로필 요약 + 육각형 레이더 차트
    col_info, col_chart = st.columns([1.2, 1])

    with col_info:
        st.subheader(f"{current_mbti} Profile")
        st.markdown(
            f'<div class="summary-box">{data["summary"]}<br><br>'
            f'<b>시너지가 좋은 유형:</b> {data["partner"]}</div>',
            unsafe_allow_html=True
        )

    with col_chart:
        fig = make_radar_chart(data["stats"])
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    st.subheader("Recommended Careers")

    # 2. 추천 직업 카드 3열 배치
    job_cols = st.columns(3)
    for idx, (col, (title, desc, tags)) in enumerate(zip(job_cols, data["jobs"]), start=1):
        tags_html = "".join([f'<span class="tag">#{t}</span>' for t in tags])
        with col:
            st.markdown(f"""
            <div class="job-card">
                <div class="job-rank">OPTION 0{idx}</div>
                <div class="job-title">{title}</div>
                <div class="job-desc">{desc}</div>
                <div>{tags_html}</div>
            </div>
            """, unsafe_allow_html=True)
else:
    st.info("위에서 MBTI 유형을 선택하고 '결과 보기'를 눌러주세요.")
