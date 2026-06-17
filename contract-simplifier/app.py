import streamlit as st
import os
from main import ContractSimplifierApp
from datetime import datetime

# Set page config
st.set_page_config(
    page_title="AI Contract Simplifier + Watchdog",
    page_icon="📝",
    layout="wide"
)

# Initialize app
if 'app' not in st.session_state:
    st.session_state.app = ContractSimplifierApp()

# Header
st.title("AI Contract Simplifier + Watchdog")
st.markdown("Upload a contract to get a simplified version with explanations of legal terms")

# File upload
uploaded_file = st.file_uploader("Choose a contract file", type=['pdf', 'png', 'jpg', 'jpeg'])

if uploaded_file is not None:
    # Save uploaded file
    file_path = f"data/uploaded/{uploaded_file.name}"
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    # Process contract
    with st.spinner("Processing your contract..."):
        result = st.session_state.app.process_contract(file_path)
    
    if "error" in result:
        st.error(f"Error: {result['error']}")
    else:
        st.success("Contract processed successfully!")
        
        # Display results in tabs
        tab1, tab2, tab3, tab4 = st.tabs(["Summary", "Simplified Contract", "Key Terms", "Query Contract"])
        
        with tab1:
            st.subheader("Contract Summary")
            st.write(result["summary"])
        
        with tab2:
            st.subheader("Simplified Contract")
            st.download_button(
                label="Download Simplified Version",
                data=result["simplified_text"],
                file_name=f"simplified_contract_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
            st.text_area("Simplified Text", result["simplified_text"], height=400)
        
        with tab3:
            st.subheader("Key Terms and Phrases")
            for phrase in result["key_phrases"]:
                st.write(f"- {phrase}")
        
        with tab4:
            st.subheader("Ask Questions About Your Contract")
            question = st.text_input("Enter your question:")
            if question:
                with st.spinner("Finding answer..."):
                    answer = st.session_state.app.query_contract(result["session_id"], question)
                
                if "error" in answer:
                    st.error(answer["error"])
                else:
                    st.write("**Simplified Answer:**")
                    st.info(answer["simplified_answer"])
                    
                    with st.expander("See relevant contract section"):
                        st.write(answer["relevant_content"])

# Footer
st.markdown("---")
st.markdown("Built with ❤️ by Team T78 - GLA University")