import streamlit as st
import re

st.set_page_config(page_title="서·논술형 자동 채점 시스템", layout="wide")
st.title("📝 2회 시험 대비 서·논술형 자동 채점 시스템")
st.subheader("제1~3세트 실전 적용 문항 채점 로직 검증 웹앱")
st.markdown("---")

# ==========================================
# 헬퍼 함수: 오개념 및 키워드 검증 로직
# ==========================================
def verify_keywords(text, include_any, exclude_all=[]):
    """
    include_any: 리스트 내 그룹 중 하나라도 만족해야 함 (각 그룹은 AND 조건)
    exclude_all: 포함되면 절대 안 되는 오개념 단어 목록 (OR 조건)
    """
    # 오개념 필터링
    for bad_word in exclude_all:
        if bad_word in text:
            return False, f"오개념 감지 ('{bad_word}'는 타 개념의 속성입니다.)"
    
    # 필수 키워드 조합 확인
    for group in include_any:
        if all(word in text for word in group):
            return True, "통과"
            
    return False, "필수 핵심 구절 또는 결론의 방향성이 미흡합니다."

def extract_method(text):
    """문장 끝 괄호 안의 설명 방법 추출"""
    match = re.search(r'\(([^)]+)\)\s*$', text)
    if match:
        method = match.group(1).strip()
        # 동의어 허용 범위 처리
        if method in ["비교", "대조", "비교와 대조"]:
            return "비교와 대조"
        return method
    return None

# ==========================================
# 사이드바: 세트 선택
# ==========================================
set_choice = st.sidebar.selectbox("채점할 문항 세트를 선택하세요", ["1세트 (사회적 촉진/억제)", "2세트 (정전기)", "3세트 (삶과 음식)"])

if set_choice == "1세트 (사회적 촉진/억제)":
    st.header("🍏 1세트: 사회적 촉진과 사회적 억제")
    
    # 문항 1
    st.subheader("[서·논술형 1] 표 빈칸 채우기")
    col1, col2, col3 = st.columns(3)
    with col1: q1_1 = st.text_input("(1) 과제의 특성 빈칸", placeholder="예: 비교적 쉬운 취미 생활")
    with col2: q1_2 = st.text_input("(2) 환경 및 방법 빈칸", placeholder="예: 차분하게 혼자 집중하는 시간")
    with col3: q1_3 = st.text_input("(3) 심리 현상 빈칸", placeholder="예: 사회적 억제")
    
    # 문항 2
    st.subheader("[서·논술형 2] 설명문 작성")
    st.caption("주어진 문장: 과제의 특성과 난이도에 따라 우리의 학습 효율을 높이는 방법은 다르게 적용되어야 한다.")
    q2_1 = st.text_area("(1) 문장 입력 (설명 방법 포함)", placeholder="예: 쉬운 과제는 도서관에서 다른 사람과 함께하는 것이 효율적이다. (예시)")
    q2_2 = st.text_area("(2) 문장 입력 (설명 방법 포함)", placeholder="예: 반면 어려운 과제는 충분히 익숙해질 때까지 혼자 집중해야 한다. (대조)")
    
    # 문항 3
    st.subheader("[서·논술형 3] 영상 기획안 효과 서술")
    q3_1_ans = st.text_area("(1) 시각 요소(A)의 효과 서술", placeholder="본문의 내용을 근거로 시각 효과를 쓰세요.")
    q3_2_ans = st.text_area("(2) 청각 요소(B)의 효과 서술", placeholder="본문의 내용을 근거로 청각 효과를 쓰세요.")
    
    if st.button("1세트 채점하기"):
        st.markdown("### 📊 채점 결과 보고서")
        
        # [서논1 채점]
        score1 = 0
        # (1)번 검증
        if any(w in q1_1 for w in ["쉬운", "노력", "친숙", "좋아"]): score1 += 1
        # (2)번 검증
        if "혼자" in q1_2 and "집중" in q1_2: score1 += 1
        # (3)번 검증
        if q1_3.strip() == "사회적 억제": score1 += 1
        st.write(f"**[서·논술형 1]** 결과: {score1}/3점")
        
        # [서논2 채점]
        score2 = 0
        m1 = extract_method(q2_1)
        m2 = extract_method(q2_2)
        
        if m1 and m2 and m1 != m2:
            # (1)번 문장 검증 (쉬운 과제 특성)
            v1, msg1 = verify_keywords(q2_1, [["쉬운"], ["노력"], ["친숙"]], ["어렵", "도전", "혼자"])
            # (2)번 문장 검증 (어려운 과제 특성)
            v2, msg2 = verify_keywords(q2_2, [["어렵"], ["도전"], ["혼자"]], ["쉬운", "커피숍", "도서관", "모임"])
            
            if v1: score2 += 1
            else: st.error(f"(1)번 문장 오류: {msg1}")
            if v2: score2 += 1
            else: st.error(f"(2)번 문장 오류: {msg2}")
        else:
            st.error("[서·논술형 2] 조건 위반: 서로 다른 2가지의 설명 방법을 명시해야 합니다. (괄호 표기 필수)")
        st.write(f"**[서·논술형 2]** 결과: {score2}/2점")
        
        # [서논3 채점]
        score3 = 0
        v3_1, m3_1 = verify_keywords(q3_1_ans, [["혼자", "집중"], ["타인", "차단"]], ["백색소음", "도서관", "함께"])
        v3_2, m3_2 = verify_keywords(q3_2_ans, [["어렵", "집중"], ["정적", "조용"], ["대비"]], ["경쾌", "발소리"])
        
        # 결론 방향 확인 (효과성 어미가 담겼는지 검증)
        eff_words = ["전달", "강조", "부각", "체감", "돕는다"]
        if v3_1 and any(w in q3_1_ans for w in eff_words): score3 += 3
        else: st.error(f"(1) 시각 효과 오류: {m3_1} (결론 방향성 필수)")
            
        if v3_2 and any(w in q3_2_ans for w in eff_words): score3 += 3
        else: st.error(f"(2) 청각 효과 오류: {m3_2} (결론 방향성 필수)")
        st.write(f"**[서·논술형 3]** 결과: {score3}/6점")

elif set_choice == "2세트 (정전기)":
    st.header("⚡ 2세트: 겨울철 불청객 '정전기'")
    
    # 문항 1
    st.subheader("[서·논술형 1] 표 빈칸 채우기")
    col1, col2, col3 = st.columns(3)
    with col1: q1_1 = st.text_input("(1) 물의 상태 비유 빈칸", placeholder="예: 높은 곳에 고여 있는 물")
    with col2: q1_2 = st.text_input("(2) 전하의 상태 빈칸", placeholder="예: 전하가 이동하지 않고 머물러 있음")
    with col3: q1_3 = st.text_input("(3) 위험성 빈칸", placeholder="예: 위험하지 않음")
        
    # 문항 2
    st.subheader("[서·논술형 2] 설명문 작성")
    st.caption("주어진 문장: 겨울철에 흔히 겪는 정전기는 우리가 평소 집에서 사용하는 전기와는 다른 뚜렷한 특징이 있다.")
    q2_1 = st.text_area("(1) 문장 입력 (설명 방법 포함)", placeholder="예: 정전기란 전하가 정지 상태로 있어 그 분포가 변화하지 않는 전기다. (정의)")
    q2_2 = st.text_area("(2) 문장 입력 (설명 방법 포함)", placeholder="예: 실생활 전기가 흐르는 물이라면 정전기는 고여 있는 물이다. (비교와 대조)")

    # 문항 3
    st.subheader("[서·논술형 3] 영상 기획안 효과 서술")
    q3_1_ans = st.text_area("(1) 시각 요소(A)의 효과 서술")
    q3_2_ans = st.text_area("(2) 청각 요소(B)의 효과 서술")

    if st.button("2세트 채점하기"):
        st.markdown("### 📊 채점 결과 보고서")
        score1 = 0
        if "고여" in q1_1 and "물" in q1_1: score1 += 1
        if "이동" in q1_2 or "머물" in q1_2: score1 += 1
        if "위험하지" in q1_3 or "피해" in q1_3: score1 += 1
        st.write(f"**[서·논술형 1]** 결과: {score1}/3점")
        
        score2 = 0
        m1 = extract_method(q2_1)
        m2 = extract_method(q2_2)
        if m1 and m2 and m1 != m2:
            v1, msg1 = verify_keywords(q2_1, [["정지"], ["변화하지"], ["뜻"]], ["흐르는", "이동"])
            v2, msg2 = verify_keywords(q2_2, [["물", "고여"], ["대조"], ["다르게"]], ["폭포수", "위험"])
            if v1: score2 += 1
            else: st.error(f"(1)번 문장 오류: {msg1}")
            if v2: score2 += 1
            else: st.error(f"(2)번 문장 오류: {msg2}")
        else:
            st.error("[서·논술형 2] 조건 위반: 설명 방법 명시 및 중복 불가 조건 확인")
        st.write(f"**[서·논술형 2]** 결과: {score2}/2점")

        score3 = 0
        v3_1, m3_1 = verify_keywords(q3_1_ans, [["이동하지"], ["머물러"]], ["쏟아지", "폭포", "돌리는"])
        v3_2, m3_2 = verify_keywords(q3_2_ans, [["위험하지"], ["피해"]], ["웅장", "거세"])
        
        eff_words = ["전달", "강조", "부각", "이해", "체감"]
        if v3_1 and any(w in q3_1_ans for w in eff_words): score3 += 3
        else: st.error(f"(1) 시각 효과 오류: {m3_1}")
        if v3_2 and any(w in q3_2_ans for w in eff_words): score3 += 3
        else: st.error(f"(2) 청각 효과 오류: {m3_2}")
        st.write(f"**[서·논술형 3]** 결과: {score3}/6점")

elif set_choice == "3세트 (삶과 음식)":
    st.header("🍽️ 3세트: 삶과 음식의 공통점 및 올바른 태도")
    
    # 문항 1
    st.subheader("[서·논술형 1] 표 빈칸 채우기")
    col1, col2, col3 = st.columns(3)
    with col1: q1_1 = st.text_input("(1) 개인적 차이 빈칸", placeholder="예: 사람마다 같은 경험을 해도 다르게 받아들임")
    with col2: q1_2 = st.text_input("(2) 필요한 태도 빈칸", placeholder="예: 모든 풍경과 아름다움을 천천히 음미해야 함")
    with col3: q1_3 = st.text_input("(3) 태도를 갖지 않았을 때의 결과 빈칸", placeholder="예: 음식을 마구 삼켜서는 맛을 제대로 느낄 수 없음")

    # 문항 2
    st.subheader("[서·논술형 2] 설명문 작성")
    st.caption("주어진 문장: 우리가 세상을 살아가는 데에는 다채로움을 온전히 느끼기 위한 올바른 태도가 필요하다.")
    q2_1 = st.text_area("(1) 문장 입력 (설명 방법 포함)")
    q2_2 = st.text_area("(2) 문장 입력 (설명 방법 포함)")

    # 문항 3
    st.subheader("[서·논술형 3] 영상 기획안 효과 서술")
    q3_1_ans = st.text_area("(1) 시각 요소(A)의 효과 서술")
    q3_2_ans = st.text_area("(2) 청각 요소(B)의 효과 서술")

    if st.button("3세트 채점하기"):
        st.markdown("### 📊 채점 결과 보고서")
        score1 = 0
        if "경험" in q1_1 and ("다른" in q1_1 or "다르게" in q1_1): score1 += 1
        if "천천히" in q1_2 and "음미" in q1_2: score1 += 1
        if "삼켜" in q1_3 and "느낄 수" in q1_3: score1 += 1
        st.write(f"**[서·논술형 1]** 결과: {score1}/3점")

        score2 = 0
        m1 = extract_method(q2_1)
        m2 = extract_method(q2_2)
        if m1 and m2 and m1 != m2:
            v1, msg1 = verify_keywords(q2_1, [["음식"], ["듯이", "럼"], ["음미"]], ["달리기만", "빠르게"])
            v2, msg2 = verify_keywords(q2_2, [["빠르게"], ["포착"], ["원인", "결과"], ["때문"]], ["개인적"])
            if v1: score2 += 1
            else: st.error(f"(1)번 문장 오류: {msg1}")
            if v2: score2 += 1
            else: st.error(f"(2)번 문장 오류: {msg2}")
        else:
            st.error("[서·논술형 2] 조건 위반: 설명 방법 명시 및 중복 여부를 확인하세요.")
        st.write(f"**[서·논술형 2]** 결과: {score2}/2점")

        score3 = 0
        v3_1, m3_1 = verify_keywords(q3_1_ans, [["아름다움"], ["풍경", "사람"], ["포착"]], ["바쁘게", "회색빛"])
        v3_2, m3_2 = verify_keywords(q3_2_ans, [["빠르게 달리기만"], ["느낄 수 없다"]], ["초침", "날카로운"])
        
        eff_words = ["전달", "강조", "부각", "체감", "효과"]
        if v3_1 and any(w in q3_1_ans for w in eff_words): score3 += 3
        else: st.error(f"(1) 시각 효과 오류: {m3_1}")
        if v3_2 and any(w in q3_2_ans for w in eff_words): score3 += 3
        else: st.error(f"(2) 청각 효과 오류: {m3_2}")
        st.write(f"**[서·논술형 3]** 결과: {score3}/6점")