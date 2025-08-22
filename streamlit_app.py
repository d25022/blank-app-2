import streamlit as st
import streamlit as st

st.title("🐷 아기돼지 키우기")
st.write("클릭해서 아기돼지를 늘리고, 얼마나 많이 키울 수 있는지 확인해 보세요!")

# 상태 초기화
if "piglets" not in st.session_state:
    st.session_state.piglets = 0

# 버튼 클릭 시 아기돼지 수 증가
if st.button("🐽 아기돼지 추가 (+1)"):
    st.session_state.piglets += 1

# 현재 보유 마릿수 표시
st.metric("현재 아기돼지 수", f"{st.session_state.piglets} 마리")
