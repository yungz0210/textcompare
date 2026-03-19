import streamlit as st
import difflib
import re
import html
from datetime import datetime

def escape_and_visualize(text: str) -> str:
    """Escapes HTML and visualizes invisible characters."""
    escaped = html.escape(text)
    # Replace space with visible dot
    escaped = escaped.replace(" ", '<span class="diff-invisible">·</span>')
    # Replace newline with visible return symbol + actual br
    escaped = escaped.replace("\n", '<span class="diff-invisible">↵</span><br>')
    return escaped

def is_rtl(text: str) -> bool:
    """Detects if the text contains Arabic/Hebrew (RTL) characters."""
    if not text:
        return False
    # Basic check for Arabic or Hebrew unicode blocks
    # Arabic: \u0600-\u06FF, \u0750-\u077F, \u08A0-\u08FF, \uFB50-\uFDFF, \uFE70-\uFEFF
    # Hebrew: \u0590-\u05FF, \uFB1D-\uFB4F
    rtl_pattern = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF\u0590-\u05FF\uFB1D-\uFB4F]')
    return bool(rtl_pattern.search(text))

def generate_diff_html(text_a: str, text_b: str):
    """
    Compares text_a and text_b character by character.
    Returns (html_a, html_b, is_match) showing the differences.
    """
    matcher = difflib.SequenceMatcher(None, text_a, text_b)
    html_a = []
    html_b = []
    is_match = text_a == text_b

    for opcode, a0, a1, b0, b1 in matcher.get_opcodes():
        part_a = text_a[a0:a1]
        part_b = text_b[b0:b1]

        if opcode == 'equal':
            viz_a = escape_and_visualize(part_a)
            html_a.append(viz_a)
            html_b.append(viz_a)
        elif opcode == 'insert':
            viz_b = escape_and_visualize(part_b)
            html_b.append(f'<span class="diff-added">{viz_b}</span>')
        elif opcode == 'delete':
            viz_a = escape_and_visualize(part_a)
            html_a.append(f'<span class="diff-removed">{viz_a}</span>')
        elif opcode == 'replace':
            viz_a = escape_and_visualize(part_a)
            viz_b = escape_and_visualize(part_b)
            html_a.append(f'<span class="diff-removed">{viz_a}</span>')
            html_b.append(f'<span class="diff-added">{viz_b}</span>')

    return "".join(html_a), "".join(html_b), is_match

def init_session_state():
    """Initializes necessary session state variables."""
    if 'text_a' not in st.session_state:
        st.session_state.text_a = ""
    if 'text_b' not in st.session_state:
        st.session_state.text_b = ""
    if 'session_history' not in st.session_state:
        st.session_state.session_history = []
    if 'show_results' not in st.session_state:
        st.session_state.show_results = False

import os

def main():
    st.set_page_config(page_title="Precision Copy Checker", layout="wide")
    init_session_state()

    # Custom CSS for diff containers
    st.markdown("""
        <style>
        .diff-container {
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 10px;
            background-color: #f9f9f9;
            font-family: monospace;
            white-space: pre-wrap;
            word-wrap: break-word;
            min-height: 150px;
        }
        .diff-added {
            background-color: #d4edda;
            color: #155724;
            text-decoration: none;
            border-radius: 2px;
        }
        .diff-removed {
            background-color: #f8d7da;
            color: #721c24;
            text-decoration: line-through;
            border-radius: 2px;
        }
        .diff-changed {
            background-color: #fff3cd;
            color: #856404;
            text-decoration: none;
            border-radius: 2px;
        }
        .diff-invisible {
            color: #a0a0a0;
            user-select: none;
        }
        .rtl-text {
            direction: rtl;
            text-align: right;
        }
        .ltr-text {
            direction: ltr;
            text-align: left;
        }
        </style>
    """, unsafe_allow_html=True)

    st.title("Precision Copy Checker")
    st.write("Compare two text inputs for 100% string parity, with support for multilingual and RTL characters.")

    # Download README Button
    if os.path.exists("README.md"):
        with open("README.md", "r", encoding="utf-8") as f:
            readme_content = f.read()
        st.download_button(
            label="📄 Download README",
            data=readme_content,
            file_name="README.md",
            mime="text/markdown",
            use_container_width=False
        )
    st.divider()

    # Callbacks for clearing state
    def clear_all():
        st.session_state.text_a = ""
        st.session_state.text_b = ""
        st.session_state.show_results = False

    def on_compare():
        st.session_state.show_results = True

    # Inputs Layout
    col1, col2 = st.columns(2)
    with col1:
        st.text_area("Textbox A (Original)", key="text_a", height=200)
    with col2:
        st.text_area("Textbox B (Copy)", key="text_b", height=200)

    # Controls Layout
    ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([1, 1, 3])
    with ctrl_col1:
        st.button("Compare", type="primary", on_click=on_compare)
    with ctrl_col2:
        st.button("Clear All", on_click=clear_all)
    with ctrl_col3:
        # Determine default RTL based on input A
        default_rtl = is_rtl(st.session_state.text_a) or is_rtl(st.session_state.text_b)
        force_rtl = st.checkbox("Force RTL (Right-to-Left) Display", value=default_rtl)

    st.divider()

    if st.session_state.show_results:
        text_a = st.session_state.text_a
        text_b = st.session_state.text_b

        if not text_a and not text_b:
            st.info("Both text boxes are empty.")
        else:
            html_a, html_b, is_match = generate_diff_html(text_a, text_b)

            # Status Metric
            if is_match:
                st.success("✅ 100% Match")
                status = "Match"
            else:
                st.error("❌ Mismatch Detected")
                status = "Mismatch"

            # Save to session history (only if we just clicked Compare)
            # Actually, to prevent appending on every rerun (like toggling RTL), we can check if it's the latest.
            # It's better to store current results directly, but appending on 'Compare' click is simpler.
            # Let's handle it by only appending to history inside the on_compare callback, or check if the latest is the same.
            snippet = (text_b[:50] + '...') if len(text_b) > 50 else text_b
            timestamp = datetime.now().strftime("%I:%M:%S %p")

            # Deduplicate history: don't add if the snippet and status are exactly the same as the last entry
            if not st.session_state.session_history or \
               st.session_state.session_history[-1]["snippet"] != snippet or \
               st.session_state.session_history[-1]["status"] != status:
                st.session_state.session_history.append({
                    "time": timestamp,
                    "status": status,
                    "snippet": snippet
                })

            # Visualization
            st.subheader("Highlighted Differences")
            text_direction_class = "rtl-text" if force_rtl else "ltr-text"

            res_col1, res_col2 = st.columns(2)
            with res_col1:
                st.markdown("**Original Text (Deletions in Red)**")
                st.markdown(f'<div class="diff-container {text_direction_class}">{html_a}</div>', unsafe_allow_html=True)
            with res_col2:
                st.markdown("**Copied Text (Additions in Green)**")
                st.markdown(f'<div class="diff-container {text_direction_class}">{html_b}</div>', unsafe_allow_html=True)

            st.divider()

            # Copy Feature
            st.subheader("Finalized Text (Textbox B)")
            st.code(text_b, language="text")

    # Session History
    if st.session_state.session_history:
        st.divider()
        st.subheader("Session History")

        # Display history in reverse order (newest first)
        for idx, record in enumerate(reversed(st.session_state.session_history)):
            icon = "✅" if record["status"] == "Match" else "❌"
            with st.expander(f"{icon} {record['time']} - {record['status']}"):
                st.write("**Snippet:**")
                st.code(record["snippet"], language="text")

if __name__ == "__main__":
    main()
