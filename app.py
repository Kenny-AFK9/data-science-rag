# Import Streamlit and regular expressions
import re
import streamlit as st
from rag_assistant import ask

# Configure the web page
st.set_page_config(page_title='Data Science RAG Assistant')

# Render text and images in their original order
def render_content(text, image_map):
    parts = re.split(r'(\[IMG-S\d+-\d+\])', text)
    displayed_images = set()

    for part in parts:
        if part in image_map:
            image_path = image_map[part]
            if image_path not in displayed_images:
                st.image(image_path)
                displayed_images.add(image_path)
        elif re.fullmatch(r'\[IMG-S\d+-\d+\]', part):
            continue
        elif part.strip():
            st.markdown(part)


# Display the page title and description
st.title('Data Science RAG Assistant')
st.caption('Ask questions about your knowledge base.')

# Create a text input field
question = st.text_area('Enter your question')

# Generate an answer when the button is clicked
if st.button('Ask'):
    if not question.strip():
        st.warning('Please enter a question.')
    else:
        try:
            # Run the RAG pipeline
            with st.spinner('Searching and generating an answer...'):
                answer, sources = ask(question)

            # Map image identifiers to local files
            image_map = {
                f'[{image["id"]}]': image['path']
                for source in sources
                for image in source['images']
            }

            # Display the generated answer
            st.subheader('Answer')
            render_content(answer, image_map)

            # Display formatted source content with inline images
            st.subheader('Retrieved sources')
            for i, source in enumerate(sources, start=1):
                with st.expander(f'[S{i}] {source["title"]}'):
                    st.write(f'Similarity: {source["score"]:.4f}')
                    st.write(source['path'])
                    render_content(source['display_text'], image_map)

        # Display errors without crashing the interface
        except Exception as error:
            st.error(str(error))