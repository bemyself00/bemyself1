import streamlit as st
import re

st.set_page_config(page_title="국어 서논술형 자동 채점 시스템", layout="wide")
st.title("📝 2회고사 대비 서논술형 자동 채점 시스템")
st.subheader("1~3 세트 모의 문항 채점 로직 및 검증기")

# 세션 상태 초기화
if "score_report" not in st.session_state:
    st.session_state.score_report = {}

# 사이드바에서 세트 선택
set_choice = st.sidebar.selectbox("채점할 문항 세트를 선택하세요", ["1세트: 심리학 (사회적 촉진/억제)", "2세트: 과학 (정전기의 특징)", "3세트: 예술/기술 (인공지능 그림)"])

# 헬퍼 함수: 키워드 포함 여부 확인 (다중 키워드 중 하나 이상)
def contains_any(text, keywords):
    return any(kw in text for kw in keywords)

# 헬퍼 함수: 필수 키워드가 모두 포함되었는지 확인
def contains_all(text, keywords):
    return all(kw in text for kw in keywords)

# --- 1세트 채점 로직 ---
if set_choice == "1세트: 심리학 (사회적 촉진/억제)":
    st.header("📘 1세트: 사회적 촉진과 사회적 억제")
    
    with st.form("set1_form"):
        st.subheader("[서·논술형 1] 표 빈칸 채우기")
        q1_1 = st.text_input("(1) 빈칸 입력", placeholder="예: 비교적 쉬운 취미 생활이나 큰 노력을 들일 필요가 없는 과제")
        q1_2 = st.text_input("(2) 빈칸 입력", placeholder="예: 충분히 연습하며 익숙해질 때까지 차분하게 혼자 집중하는 시간을 가짐")
        q1_3 = st.text_input("(3) 빈칸 입력", placeholder="예: 사회적 억제")
        
        st.subheader("[서·논술형 2] 설명 방법 활용 문장 쓰기")
        q2_1_text = st.text_input("(1) 문장 입력")
        q2_1_method = st.selectbox("(1) 사용한 설명 방법", ["선택 안 함", "정의", "예시", "인과", "분석", "비교와 대조", "분류와 구분"], key="s1_q2_1")
        q2_2_text = st.text_input("(2) 문장 입력")
        q2_2_method = st.selectbox("(2) 사용한 설명 방법", ["선택 안 함", "정의", "예시", "인과", "분석", "비교와 대조", "분류와 구분"], key="s1_q2_2")
        
        st.subheader("[서·논술형 3] 영상 기획안 및 효과")
        q3_a_element = st.text_area("시각 요소(Ⓐ) 연출 계획")
        q3_a_effect = st.text_area("시각 요소(Ⓐ)의 효과 서술")
        q3_b_element = st.text_area("청각 요소(Ⓑ) 연출 계획")
        q3_b_effect = st.text_area("청각 요소(Ⓑ)의 효과 서술")
        
        submit = st.form_submit_button("1세트 채점하기")

    if submit:
        scores = {}
        feedbacks = {}
        
        # [서논술형 1 채점]
        # (1)번: 쉬운/간단한/친숙한 + 과제/취미/일
        cond1 = contains_any(q1_1, ["쉬운", "간단한", "친숙한", "부담 없는", "노력이 필요 없는"])
        cond2 = contains_any(q1_1, ["과제", "일", "취미", "과목"])
        scores["Q1_1"] = 1.0 if (cond1 and cond2) else 0.0
        
        # (2)번: 혼자 + 집중
        scores["Q1_2"] = 1.0 if (contains_any(q1_2, ["혼자", "독립된", "스스로"]) and contains_any(q1_2, ["집중", "연습", "몰입"])) else 0.0
        
        # (3)번: 학술 용어 엄격 매칭
        scores["Q1_3"] = 1.0 if q1_3.strip() == "사회적 억제" else 0.0
        
        # [서논술형 2 채점]
        s1_q2_score = 0.0
        q2_feedback = []
        
        if q2_1_method == q2_2_method and q2_1_method != "선택 안 함":
            q2_feedback.append("❌ 오류: (1)과 (2)에 동일한 설명 방법을 중복 사용했습니다. (자동 0점)")
        else:
            # 외부 지식 오개념 스크리닝
            external_kb = ["트리플렛", "도파민", "관중", "실험", "타인 존재"]
            for q_idx, (text, method) in enumerate([(q2_1_text, q2_1_method), (q2_2_text, q2_2_method)], 1):
                m_score = 0.0
                if method != "선택 안 함" and text:
                    if any(kb in text for kb in external_kb):
                        q2_feedback.append(f"❌ ({q_idx})번 문장: 지문에 없는 외부 배경지식이 포함되어 감점 처리됩니다.")
                    else:
                        # 방법별 결론 방향 및 텍스트 패턴 검증
                        if method == "정의" and contains_any(text, ["이란", "뜻", "말한다"]):
                            m_score = 2.0 if f"({method})" in text else 1.0
                        elif method == "예시" and contains_any(text, ["예를", "예로는", "도서관", "커피숍", "모임"]):
                            m_score = 2.0 if f"({method})" in text else 1.0
                        elif method == "대조" or method == "비교와 대조" and contains_any(text, ["반면", "달리", "반대", "차이"]):
                            m_score = 2.0 if contains_any(text, ["(대조)", "(비교와 대조)"]) else 1.0
                        elif method == "인과" and contains_any(text, ["때문에", "하므로", "효율"]):
                            m_score = 2.0 if f"({method})" in text else 1.0
                        else:
                            q2_feedback.append(f"⚠️ ({q_idx})번 문장: 선택한 방법의 서술 특성(키워드)이 문장에서 나타나지 않습니다.")
                s1_q2_score += m_score
        
        # [서논술형 3 채점]
        q3_score = 0.0
        q3_feedback = []
        
        # Ⓐ 시각 요소 (개념 특성 반영 여부)
        if contains_any(q3_a_element, ["혼자", "독립", "방", "독서실", "개별"]):
            q3_score += 1.5
        elif q3_a_element:
            q3_feedback.append("⚠️ Ⓐ 시각 요소: '혼자 차분히 집중하는 환경'의 특성이 누락되어 감점되었습니다.")
            q3_score += 0.5
            
        # Ⓐ 효과 서술 (본문 근거 매칭)
        if contains_any(q3_a_effect, ["타인", "시선", "방해", "억제"]) and contains_any(q3_a_effect, ["차단", "집중", "효율"]):
            q3_score += 1.5
        else:
            q3_feedback.append("❌ Ⓐ 효과: 주관적 기술이거나 본문 근거(사회적 억제 맥락) 부족으로 0점 처리됩니다.")
            
        # Ⓑ 청각 요소
        if contains_any(q3_b_element, ["무음", "정적", "고요", "잔잔", "소거"]):
            q3_score += 1.5
        elif q3_b_element:
            q3_feedback.append("⚠️ Ⓑ 청각 요소: 차분한 소음 통제 환경 묘사 부족으로 감점되었습니다.")
            q3_score += 0.5
            
        # Ⓑ 효과 서술
        if contains_any(q3_b_effect, ["자극", "몰입", "연습", "익숙"]):
            q3_score += 1.5
        else:
            q3_feedback.append("❌ Ⓑ 효과: 본문에 제시된 '익숙해질 때까지 집중하는' 결론 방향성 유실로 0점 처리됩니다.")

        # 결과 출력
        st.success("🎉 채점이 완료되었습니다!")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("총점", f"{scores['Q1_1'] + scores['Q1_2'] + scores['Q1_3'] + s1_q2_score + q3_score} / 13.0 점")
            st.write(f"- 표 빈칸 (1): {scores['Q1_1']} 점")
            st.write(f"- 표 빈칸 (2): {scores['Q1_2']} 점")
            st.write(f"- 표 빈칸 (3): {scores['Q1_3']} 점")
            st.write(f"- 설명문 작성: {s1_q2_score} / 4.0 점")
            st.write(f"- 영상 기획안: {q3_score} / 6.0 점")
        with col2:
            st.write("### 📢 세부 피드백")
            for fb in q2_feedback + q3_feedback:
                st.write(fb)

# --- 2세트 채점 로직 ---
elif set_choice == "2세트: 과학 (정전기의 특징)":
    st.header("⚡ 2세트: 과학 (정전기의 특징)")
    
    with st.form("set2_form"):
        st.subheader("[서·논술형 1] 표 빈칸 채우기")
        q1_1 = st.text_input("(1) 물의 상태 비유 빈칸", placeholder="예: 높은 곳에 고여 있는 물")
        q1_2 = st.text_input("(2) 전하의 상태 빈칸", placeholder="예: 전하가 이동하지 않고 머물러 있음")
        q1_3 = st.text_input("(3) 위험성 빈칸", placeholder="예: 위험하지 않음")
        
        st.subheader("[서·논술형 2] 설명 방법 활용 문장 쓰기")
        q2_1_text = st.text_input("(1) 문장 입력")
        q2_1_method = st.selectbox("(1) 사용한 설명 방법", ["선택 안 함", "정의", "예시", "인과", "비교와 대조"], key="s2_q2_1")
        q2_2_text = st.text_input("(2) 문장 입력")
        q2_2_method = st.selectbox("(2) 사용한 설명 방법", ["선택 안 함", "정의", "예시", "인과", "비교와 대조"], key="s2_q2_2")
        
        st.subheader("[서·논술형 3] 영상 기획안 및 효과")
        q3_a_element = st.text_area("시각 요소(Ⓐ) 연출 계획")
        q3_a_effect = st.text_area("시각 요소(Ⓐ)의 효과 서술")
        q3_b_element = st.text_area("청각 요소(Ⓑ) 연출 계획")
        q3_b_effect = st.text_area("청각 요소(Ⓑ)의 효과 서술")
        
        submit = st.form_submit_button("2세트 채점하기")

    if submit:
        scores = {}
        q2_feedback = []
        q3_feedback = []
        
        # [서논술형 1 채점]
        # (1)번: 높은 곳 + 고인/멈춘 + 물
        if contains_all(q1_1, ["물"]) and contains_any(q1_1, ["고여", "멈춘", "흐르지 않는"]):
            scores["Q1_1"] = 1.0 if contains_any(q1_1, ["높은", "상부", "절벽"]) else 0.5
        else:
            scores["Q1_1"] = 0.0
            
        scores["Q1_2"] = 1.0 if contains_any(q1_2, ["이동하지", "머물러", "정지", "움직이지"]) else 0.0
        scores["Q1_3"] = 1.0 if contains_any(q1_3, ["위험하지", "안전", "피해가 없는"]) else 0.0
        
        # [서논술형 2 채점]
        s2_q2_score = 0.0
        if q2_1_method == q2_2_method and q2_1_method != "선택 안 함":
            q2_feedback.append("❌ 오류: 설명 방법을 중복 사용했습니다. (자동 0점)")
        else:
            # 과학 오개념 방지: '흐르는 전기', '감전' 같은 성격을 정전기 자체 특징으로 결론내면 오답
            for q_idx, (text, method) in enumerate([(q2_1_text, q2_1_method), (q2_2_text, q2_2_method)], 1):
                m_score = 0.0
                if method != "선택 안 함" and text:
                    if "마찰" in text or "습도" in text:
                        q2_feedback.append(f"❌ ({q_idx})번 문장: 지문에 제시되지 않은 과학 지식 사용으로 감점.")
                    elif "흐르는" in text and "정전기란" in text:
                        q2_feedback.append(f"❌ ({q_idx})번 문장 오개념: 실생활 전기의 성격을 정전기에 적용했습니다.")
                    else:
                        if method == "정의" and contains_any(text, ["이란", "말한다"]):
                            m_score = 2.0 if f"({method})" in text else 1.0
                        elif method == "비교와 대조" and contains_any(text, ["달리", "반면", "실생활"]):
                            m_score = 2.0 if contains_any(text, ["(대조)", "(비교와 대조)"]) else 1.0
                        elif method == "인과" and contains_any(text, ["때문에", "하므로", "위험하지"]):
                            m_score = 2.0 if f"({method})" in text else 1.0
                s2_q2_score += m_score

        # [서논술형 3 채점]
        q3_score = 0.0
        # 시각 요소 댐/절벽 + 고인 물 검증
        if contains_any(q3_a_element, ["높은", "절벽", "댐"]) and contains_any(q3_a_element, ["고인", "갇힌", "움직이지"]):
            q3_score += 1.5
        elif q3_a_element:
            q3_feedback.append("⚠️ Ⓐ 시각 요소: '높은 곳' 혹은 '고여 있음'의 조건 중 하나가 유실되었습니다.")
            q3_score += 0.5
            
        # 시각 효과: 전압은 높으나 위험하지 않음 인과 검증
        if contains_any(q3_a_effect, ["전압", "높으나"]) and contains_any(q3_a_effect, ["이동하지", "위험하지"]):
            q3_score += 1.5
        else:
            q3_feedback.append("❌ Ⓐ 효과: 주관적 연출 해설이며 본문 근거가 불충분합니다.")
            
        # 청각 요소: 정적
        if contains_any(q3_b_element, ["정적", "고요", "무음", "사라진"]):
            q3_score += 1.5
        else:
            q3_feedback.append("⚠️ Ⓑ 청각 요소: 장면1의 폭포수와 대조되는 정적인 성격 부족.")
            q3_score += 0.5
            
        # 청각 효과
        if contains_any(q3_b_effect, ["대조", "피해가 없", "위험하지"]):
            q3_score += 1.5
        else:
            q3_feedback.append("❌ Ⓑ 효과: 본문 기반 인과 조건 미달로 0점 처리됩니다.")

        # 결과 출력
        st.success("🎉 채점이 완료되었습니다!")
        st.metric("총점", f"{sum(scores.values()) + s2_q2_score + q3_score} / 13.0 점")
        for fb in q2_feedback + q3_feedback:
            st.write(fb)

# --- 3세트 채점 로직 ---
elif set_choice == "3세트: 예술/기술 (인공지능 그림)":
    st.header("🤖 3세트: 예술/기술 (인공지능과 인간의 예술)")
    
    with st.form("set3_form"):
        st.subheader("[서·논술형 1] 표 빈칸 채우기")
        q1_1 = st.text_input("(1) 올림픽 경기 비유 빈칸", placeholder="예: 로봇이 실수 없이 완벽하게 해내는 피겨 스케이팅")
        q1_2 = st.text_input("(2) AI 예술로 볼 수 있는가 근거 빈칸", placeholder="예: 감정이 없고 독자적인 철학이 없어서 예술이 아님")
        q1_3 = st.text_input("(3) 예술로서의 가치 빈칸", placeholder="예: 미술계에 변화를 주고 범주를 확장하는 상징적 가치")
        
        st.subheader("[서·논술형 2] 설명 방법 활용 문장 쓰기")
        q2_1_text = st.text_input("(1) 문장 입력")
        q2_1_method = st.selectbox("(1) 사용한 설명 방법", ["선택 안 함", "분석", "비교와 대조", "예시", "인과"], key="s3_q2_1")
        q2_2_text = st.text_input("(2) 문장 입력")
        q2_2_method = st.selectbox("(2) 사용한 설명 방법", ["선택 안 함", "분석", "비교와 대조", "예시", "인과"], key="s3_q2_2")
        
        st.subheader("[서·논술형 3] 영상 기획안 및 효과")
        q3_a_element = st.text_area("시각 요소(Ⓐ) 연출 계획")
        q3_a_effect = st.text_area("시각 요소(Ⓐ)의 효과 서술")
        q3_b_element = st.text_area("청각 요소(Ⓑ) 연출 계획")
        q3_b_effect = st.text_area("청각 요소(Ⓑ)의 효과 서술")
        
        submit = st.form_submit_button("3세트 채점하기")

    if submit:
        scores = {}
        q2_feedback = []
        q3_feedback = []
        
        # [서논술형 1 채점]
        if contains_all(q1_1, ["로봇", "피겨"]):
            scores["Q1_1"] = 1.0
        else:
            scores["Q1_1"] = 0.5 if "로봇" in q1_1 else 0.0
            
        # 감정X, 철학X 동시 만족 검사
        cond_emotion = contains_any(q1_2, ["감정", "마음"]) and "없" in q1_2
        cond_philosophy = contains_any(q1_2, ["철학", "이야기"]) and "없" in q1_2
        if cond_emotion and cond_philosophy:
            scores["Q1_2"] = 1.0
        elif cond_emotion or cond_philosophy:
            scores["Q1_2"] = 0.5
            q3_feedback.append("⚠️ Q1_2: 감정과 철학/이야기 중 하나의 조건이 누락되어 부분 점수만 부여됩니다.")
        else:
            scores["Q1_2"] = 0.0
            
        scores["Q1_3"] = 1.0 if contains_any(q1_3, ["변화", "확장", "상징"]) else 0.0
        
        # [서논술형 2 채점]
        s3_q2_score = 0.0
        if q2_1_method == q2_2_method and q2_1_method != "선택 안 함":
            q2_feedback.append("❌ 오류: 설명 방법을 중복 사용했습니다. (자동 0점)")
        else:
            for q_idx, (text, method) in enumerate([(q2_1_text, q2_1_method), (q2_2_text, q2_2_method)], 1):
                m_score = 0.0
                if method != "선택 안 함" and text:
                    if "저작권" in text or "딥러닝" in text:
                        q2_feedback.append(f"❌ ({q_idx})번 문장: 지문에 없는 내용 포함.")
                    else:
                        if method == "분석" and contains_any(text, ["요소", "경험", "관점", "철학"]):
                            m_score = 2.0 if f"({method})" in text else 1.0
                        elif method == "비교와 대조" and contains_any(text, ["달리", "반면", "인간"]):
                            m_score = 2.0 if contains_any(text, ["(대조)", "(비교와 대조)"]) else 1.0
                        elif method == "인과" and contains_any(text, ["때문에", "기 때문에", "하므로"]):
                            m_score = 2.0 if f"({method})" in text else 1.0
                        elif method == "예시" and contains_any(text, ["벨라미", "예를"]):
                            m_score = 2.0 if f"({method})" in text else 1.0
                s3_q2_score += m_score

        # [서논술형 3 채점]
        q3_score = 0.0
        # 시각 요소: 인간 선수의 노력/열정/눈물
        if contains_any(q3_a_element, ["인간", "선수"]) and contains_any(q3_a_element, ["땀", "노력", "열정", "눈물"]):
            q3_score += 1.5
        else:
            q3_feedback.append("⚠️ Ⓐ 시각 요소: 올림픽 비유를 통한 인간의 열정/노력 묘사 부족.")
            q3_score += 0.5
            
        # 시각 효과: 감정/철학 전달
        if contains_any(q3_a_effect, ["감정", "철학", "경험", "내외부"]):
            q3_score += 1.5
        else:
            q3_feedback.append("❌ Ⓐ 효과: 진정한 예술의 가치 성립 요건(본문 근거) 미비.")
            
        # 청각 요소: 기계음과 대조되는 숨소리/오케스트라/함성
        if contains_any(q3_b_element, ["숨소리", "심장", "함성", "오케스트라", "따뜻한"]):
            q3_score += 1.5
        else:
            q3_feedback.append("⚠️ Ⓑ 청각 요소: 인간적인 감정을 고조시키는 소리 기획 부족.")
            q3_score += 0.5
            
        # 청각 효과
        if contains_any(q3_b_effect, ["대조", "울림", "감동"]):
            q3_score += 1.5
        else:
            q3_feedback.append("❌ Ⓑ 효과: 마음을 울린다는 결론 방향성 누락.")

        # 결과 출력
        st.success("🎉 채점이 완료되었습니다!")
        st.metric("총점", f"{sum(scores.values()) + s3_q2_score + q3_score} / 13.0 점")
        for fb in q2_feedback + q3_feedback:
            st.write(fb)