
import streamlit as st
from openai import OpenAI
import base64

st.set_page_config(
    page_title="English Question Maker",
    page_icon="📚"
)

st.title("📚 English Question Maker")
st.write("영어 본문 사진으로 학습 문제를 만들어 보세요.")

api_key = st.sidebar.text_input(
    "OpenAI API Key",
    type="password"
)

uploaded_file = st.file_uploader(
    "영어 본문 사진 업로드",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file:
    st.image(uploaded_file, width=350)

level = st.selectbox(
    "학습자 수준",
    ["초등학생", "중학생", "고등학생", "성인"]
)

question_types = st.multiselect(
    "문제 유형",
    [
        "영작 문제",
        "5지선다형 문법 문제",
        "독해 문제",
        "어휘 문제",
        "빈칸 추론 문제",
        "문장 배열 문제"
    ],
    default=["영작 문제", "5지선다형 문법 문제"]
)

count = st.slider("유형별 문항 수", 1, 10, 3)

if st.button("문제 생성하기"):

    if not api_key:
        st.warning("API 키를 입력하세요.")

    elif not uploaded_file:
        st.warning("사진을 업로드하세요.")

    elif not question_types:
        st.warning("문제 유형을 선택하세요.")

    else:
        client = OpenAI(api_key=api_key)

        image_data = base64.b64encode(
            uploaded_file.getvalue()
        ).decode("utf-8")

        image_url = (
            f"data:{uploaded_file.type};"
            f"base64,{image_data}"
        )

        prompt = f"""
        당신은 전문 영어교육 교사입니다.

        사진에서 영어 본문을 정확하게 추출하세요.
        해당 본문을 바탕으로 학습 문제를 만드세요.

        학습자 수준: {level}
        문제 유형: {', '.join(question_types)}
        유형별 문항 수: {count}

        다음 조건을 지켜주세요.

        1. 영어 본문을 먼저 출력하세요.
        2. 영작 문제는 한국어 문장으로 제시하세요.
        3. 문법 문제는 반드시 5지선다형으로
           만들고 정답은 하나만 있도록 하세요.
        4. 모든 문제는 본문을 기반으로 만드세요.
        5. 문제와 정답을 분리하세요.
        6. 정답과 한국어 해설을 마지막에 제시하세요.
        7. 본문을 읽을 수 없다면 알려주세요.
        """

        try:
            with st.spinner("AI가 문제를 생성하고 있습니다..."):

                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": prompt
                                },
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": image_url
                                    }
                                }
                            ]
                        }
                    ]
                )

                st.session_state["result"] = (
                    response.choices[0].message.content
                )

        except Exception as e:
            st.error(f"오류가 발생했습니다: {e}")

if "result" in st.session_state:

    st.subheader("📝 생성된 학습 문제")

    st.markdown(st.session_state["result"])

    st.download_button(
        label="학습지 다운로드",
        data=st.session_state["result"],
        file_name="english_questions.txt",
        mime="text/plain"
    )
