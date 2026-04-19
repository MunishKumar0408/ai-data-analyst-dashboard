import streamlit as st
import pandas as pd
import requests
import time

# ---------------------------
# PAGE SETUP
# ---------------------------
st.set_page_config(page_title="AI Data Analyst", layout="wide")
st.title("📊 AI Data Analyst")

# ---------------------------
# API CONFIG
# ---------------------------
API_KEY = "YOUR_API_KEY"   # 🔥 PUT YOUR KEY HERE

url = "https://openrouter.ai/api/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# ---------------------------
# API FUNCTION
# ---------------------------
def call_api(prompt):
    try:
        response = requests.post(
            url,
            headers=headers,
            json={
                "model": "openai/gpt-oss-120b:free",
                "messages": [{"role": "user", "content": prompt}]
            },
            timeout=30
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"API Error: {e}"

# ---------------------------
# FILE UPLOAD
# ---------------------------
uploaded_file = st.file_uploader("amazon.csv", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)

    # CLEANING (same as your original)
    if "rating" in df.columns:
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
        df.dropna(subset=["rating"], inplace=True)

    if "discount_percentage" in df.columns:
        df["discount_percentage"] = df["discount_percentage"].astype(str).str.replace('%', '')
        df["discount_percentage"] = pd.to_numeric(df["discount_percentage"], errors="coerce")

    st.subheader("📄 Dataset Preview")
    st.dataframe(df.head())

    # ---------------------------
    # USER INPUT
    # ---------------------------
    question = st.text_input("Ask your question")

    if st.button("Run Analysis"):

        if not question:
            st.warning("Please enter a question")
            st.stop()

        # ---------------------------
        # STEP 1: CODE GENERATION
        # ---------------------------
        prompt = f"""
You are a Python data analyst.

DataFrame: df
Columns: {list(df.columns)}

STRICT RULES:
- Return ONLY ONE LINE pandas code
- Use ONLY df
- Do NOT create data
- Do NOT import anything
- Do NOT explain
- Do NOT print

Question:
{question}
"""

        with st.spinner("Generating code..."):
            time.sleep(1)
            output = call_api(prompt)

        if not output:
            st.error("Failed to generate code")
            st.stop()

        code = output.strip().replace("```python", "").replace("```", "").strip()

        st.subheader("🧠 Generated Code")
        st.code(code, language="python")

        # ---------------------------
        # STEP 2: SAFE EXECUTION
        # ---------------------------
        try:
            result = eval(code, {"__builtins__": {}}, {"df": df})
            st.subheader("✅ Result")
            st.write(result)

        except Exception as e:
            st.error(f"Execution Error: {e}")
            st.stop()

        # ---------------------------
        # STEP 3: EXPLANATION
        # ---------------------------
        explain_prompt = f"""
You are a data analyst.

Question: {question}
Result: {result}

Explain ONLY what the data directly shows.

STRICT RULES:
- Do NOT assume reasons
- Do NOT speculate
- Only factual explanation

Keep it short.
"""

        with st.spinner("Generating explanation..."):
            time.sleep(1)
            explanation = call_api(explain_prompt)

        st.subheader("📊 Explanation")
        st.write(explanation)