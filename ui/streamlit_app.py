import streamlit as st
import requests
import json
import os

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Agentic Testcase Generator", layout="wide")

st.title("🤖 Agentic Testcase Generator")
st.markdown("An AI-native QA automation system.")

user_story = st.text_area("Enter User Story or Requirements:", height=150,
                         placeholder="As a user, I want to login with my email and password so that I can access my dashboard.")

if st.button("Generate & Execute Tests"):
    if not user_story.strip():
        st.error("Please enter a user story.")
    else:
        with st.spinner("Executing Agentic Workflow... This may take a minute."):
            try:
                response = requests.post(f"{API_URL}/generate-testcases", json={"user_story": user_story})

                if response.status_code == 200:
                    data = response.json()
                    st.success("Workflow completed successfully!")

                    tab1, tab2, tab3, tab4, tab5 = st.tabs([
                        "Requirements & Risk", "Test Scenarios", "Generated Code", "Execution Summary", "Failure Analysis"
                    ])

                    with tab1:
                        st.subheader("Parsed Requirements")
                        st.json(data.get("requirements", {}))

                        st.subheader("Risk Analysis")
                        st.json(data.get("risk_analysis", {}))

                    with tab2:
                        st.subheader("Generated & Deduplicated Scenarios")
                        st.json(data.get("generated_scenarios", []))

                        st.subheader("Retrieved Historical Context")
                        st.json(data.get("retrieved_context", []))

                    with tab3:
                        st.subheader("Generated PyTest Code")
                        files = data.get("generated_files", [])
                        if not files:
                            st.info("No code generated.")
                        for f in files:
                            with st.expander(f["filename"], expanded=True):
                                st.code(f["code"], language="python")

                    with tab4:
                        st.subheader("Execution Summary")
                        summary = data.get("execution_summary", {})
                        st.write(f"**Status:** {summary.get('status', 'N/A')}")
                        st.write("**Failed Tests:**")
                        st.write(summary.get("failed_tests", []))

                    with tab5:
                        st.subheader("Failure Analysis")
                        analysis = data.get("failure_analysis", {})
                        if analysis:
                            st.json(analysis)
                        else:
                            st.success("No failures analyzed or all tests passed.")

                else:
                    st.error(f"API Error ({response.status_code}): {response.text}")

            except requests.exceptions.ConnectionError:
                st.error("Could not connect to the backend API. Is it running?")
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")