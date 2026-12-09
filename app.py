import streamlit as st
from openai import OpenAI
from concurrent.futures import ThreadPoolExecutor

st.set_page_config(page_title="Мой ИИ-Психолог", layout="wide")
st.title("🧠 Консилиум ИИ-психологов")

with st.sidebar:
    st.header("Настройки")
    api_key = st.text_input("VseGPT API Key:", type="password")
    
    st.divider()
    st.write("Модели для консилиума:")
    model_1 = st.text_input("Психолог 1 (Gemini)", value="google/gemini-2.5-flash")
    model_2 = st.text_input("Психолог 2 (GPT)", value="openai/gpt-4o-mini")
    model_3 = st.text_input("Психолог 3 (DeepSeek)", value="deepseek/deepseek-chat")

SYSTEM_PROMPT = (
    "Ты — опытный, бережный и эмпатичный психолог. "
    "Выслушай человека, поддержи его, помоги разобраться в чувствах и предложи конструктивный взгляд на ситуацию."
)

def ask_model(model_name, prompt, key):
    try:
        url = "https://" + "api.vsegpt.ru" + "/v1"
        client = OpenAI(
            base_url=url,
            api_key=key.strip(),
        )
        response = client.chat.completions.create(
            model=model_name.strip(),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ]
        )
        if isinstance(response, str):
            return f"Ответ сервера: {response}"
        return response.choices[0].message.content
    except Exception as e:
        return f"Ошибка: {str(e)}"

user_prompt = st.text_area("Опишите вашу ситуацию или вопрос:", height=120)

if st.button("Получить разбор", type="primary"):
    if not api_key:
        st.error("Вставьте API-ключ в меню слева (стрелочка >> в левом верхнем углу)!")
    elif not user_prompt:
        st.warning("Напишите ваш вопрос.")
    else:
        models = [model_1, model_2, model_3]
        cols = st.columns(3)
        
        with st.spinner("Психологи анализируют ситуацию..."):
            with ThreadPoolExecutor() as executor:
                futures = [executor.submit(ask_model, m, user_prompt, api_key) for m in models]
                results = [f.result() for f in futures]
        
        for col, model_name, answer in zip(cols, models, results):
            with col:
                st.subheader(model_name.split("/")[-1])
                st.info(answer)
