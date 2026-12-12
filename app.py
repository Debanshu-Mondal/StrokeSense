
import streamlit as st
import tempfile
import os

from src.verification import SignatureVerifier


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="StrokeSense — Signature Intelligence",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ---------------- PROFESSIONAL STYLING ----------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

* {
    font-family: 'DM Sans', sans-serif;
}

#MainMenu, footer, header {
    visibility: hidden;
}

[data-testid="stSidebar"] {
    display: none;
}

[data-testid="collapsedControl"] {
    display: none;
}

.stApp {
    background: #090d18;
    color: #eef2ff;
}

.block-container {
    max-width: 1120px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

/* Top navigation */

.navbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 0 22px 0;
    border-bottom: 1px solid #202a40;
    margin-bottom: 42px;
}

.brand {
    color: #ffffff;
    font-size: 23px;
    font-weight: 800;
    letter-spacing: -0.8px;
}

.brand span {
    color: #9b8cff;
}

.nav-label {
    color: #8c9ab5;
    font-size: 13px;
}

/* Hero */

.hero {
    text-align: center;
    margin-bottom: 42px;
}

.eyebrow {
    display: inline-block;
    padding: 7px 13px;
    border: 1px solid #37305e;
    background: #17142d;
    border-radius: 30px;
    color: #b5a7ff;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.7px;
    margin-bottom: 18px;
}

.hero h1 {
    font-size: 43px;
    font-weight: 800;
    letter-spacing: -1.8px;
    color: #f8faff;
    margin-bottom: 12px;
}

.hero p {
    font-size: 15px;
    color: #929db5;
    max-width: 620px;
    margin: auto;
    line-height: 1.8;
}

/* Section headings */

.section-heading {
    font-size: 17px;
    color: #f1f4fc;
    font-weight: 700;
    margin-bottom: 7px;
}

.section-subtitle {
    color: #8793ab;
    font-size: 13px;
    margin-bottom: 20px;
}

/* Upload cards */

.upload-card {
    background: linear-gradient(145deg, #141d30, #101729);
    border: 1px solid #293751;
    border-radius: 16px;
    padding: 20px;
    min-height: 118px;
    margin-bottom: 12px;
}

.upload-title {
    color: #f3f5fc;
    font-size: 16px;
    font-weight: 700;
    margin-bottom: 7px;
}

.upload-description {
    color: #8c9ab5;
    font-size: 12px;
}

/* File uploader */

[data-testid="stFileUploader"] {
    background: #101729;
    border: 1px dashed #384968;
    border-radius: 13px;
    padding: 10px;
}

[data-testid="stFileUploader"]:hover {
    border-color: #8b78f5;
}

[data-testid="stFileUploaderDropzone"] {
    background: transparent;
}

/* Image preview */

[data-testid="stImage"] {
    border-radius: 13px;
    overflow: hidden;
}

/* Verify button */

div.stButton > button {
    background: linear-gradient(100deg, #7857ed, #625cf2);
    color: #ffffff;
    border: 1px solid transparent;
    border-radius: 11px;
    height: 53px;
    font-size: 15px;
    font-weight: 700;
    transition: 0.2s ease;
}

div.stButton > button:hover {
    background: linear-gradient(100deg, #8c70ff, #7770ff);
    border: 1px solid #a89aff;
    color: white;
}

/* Result card */

.result-card {
    background: linear-gradient(145deg, #151e32, #101729);
    border: 1px solid #34415d;
    border-radius: 18px;
    padding: 32px 20px;
    text-align: center;
    margin-top: 16px;
}

.result-match {
    color: #48dfaa;
    font-size: 32px;
    font-weight: 800;
    letter-spacing: -0.5px;
}

.result-nonmatch {
    color: #ff7c91;
    font-size: 32px;
    font-weight: 800;
    letter-spacing: -0.5px;
}

.result-description {
    color: #a6b1c8;
    font-size: 13px;
    margin-top: 9px;
}

/* Metrics */

[data-testid="stMetric"] {
    background: #121b2d;
    border: 1px solid #293751;
    border-radius: 13px;
    padding: 17px;
}

[data-testid="stMetricLabel"] {
    color: #94a3bd;
}

[data-testid="stMetricValue"] {
    color: #f4f6ff;
}

/* Information */

.note {
    background: #111c30;
    border: 1px solid #263c5c;
    border-radius: 11px;
    padding: 15px;
    color: #a9bad8;
    font-size: 12px;
    line-height: 1.7;
    margin-top: 18px;
}

/* Footer */

.footer {
    text-align: center;
    color: #68758f;
    font-size: 12px;
    padding-top: 25px;
    margin-top: 50px;
    border-top: 1px solid #202a40;
}

.footer strong {
    color: #a5b0c8;
}

hr {
    border-color: #202a40;
}

</style>
""", unsafe_allow_html=True)


# ---------------- LOAD MODEL ----------------

@st.cache_resource
def load_verifier():
    return SignatureVerifier()


try:
    verifier = load_verifier()
except Exception as error:
    st.error(f"Unable to initialize verification service: {error}")
    st.stop()


# ---------------- TOP NAVIGATION ----------------

st.markdown("""
<div class="navbar">
    <div class="brand">Stroke<span>Sense.</span></div>
    <div class="nav-label">AI-Powered Signature Verification</div>
</div>
""", unsafe_allow_html=True)


# ---------------- HERO ----------------


# ---------------- HERO ----------------

st.html("""
<div class="hero">
    <div class="eyebrow">✦ INTELLIGENT DOCUMENT SECURITY</div>
    <h1>Signature Verification,<br>Reimagined.</h1>
    <p>
        Compare handwritten signatures with intelligent
        pattern analysis. Upload two signatures and let
        our AI-powered engine evaluate their similarity.
    </p>
</div>
""")



# ---------------- UPLOAD SECTION ----------------

st.markdown("""
<div class="section-heading">Compare signatures</div>
<div class="section-subtitle">
    Upload a reference signature and the signature you want to verify.
</div>
""", unsafe_allow_html=True)


col1, col2 = st.columns(2, gap="large")

with col1:

    st.markdown("""
    <div class="upload-card">
        <div class="upload-title">01 &nbsp; Reference signature</div>
        <div class="upload-description">
            Select the original signature for comparison.
        </div>
    </div>
    """, unsafe_allow_html=True)

    reference_file = st.file_uploader(
        "Reference signature",
        type=["png", "jpg", "jpeg"],
        key="reference",
        label_visibility="collapsed"
    )


with col2:

    st.markdown("""
    <div class="upload-card">
        <div class="upload-title">02 &nbsp; Signature to verify</div>
        <div class="upload-description">
            Select the signature submitted for verification.
        </div>
    </div>
    """, unsafe_allow_html=True)

    submitted_file = st.file_uploader(
        "Signature to verify",
        type=["png", "jpg", "jpeg"],
        key="submitted",
        label_visibility="collapsed"
    )


# ---------------- PREVIEW ----------------

if reference_file or submitted_file:

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="section-heading">Uploaded images</div>
    <div class="section-subtitle">
        Review both images before starting the comparison.
    </div>
    """, unsafe_allow_html=True)

    preview1, preview2 = st.columns(2, gap="large")

    with preview1:
        if reference_file:
            st.image(
                reference_file,
                caption="Reference signature",
                use_container_width=True
            )

    with preview2:
        if submitted_file:
            st.image(
                submitted_file,
                caption="Submitted signature",
                use_container_width=True
            )


# ---------------- VERIFICATION ----------------

st.markdown("<br>", unsafe_allow_html=True)

if st.button(
    "✦   Analyze signature similarity",
    use_container_width=True
):

    if not reference_file or not submitted_file:

        st.warning("Please upload both signature images to continue.")

    else:

        reference_path = None
        submitted_path = None

        try:

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".png"
            ) as temp:

                temp.write(reference_file.getvalue())
                reference_path = temp.name

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".png"
            ) as temp:

                temp.write(submitted_file.getvalue())
                submitted_path = temp.name

            with st.spinner("Analyzing signature patterns..."):

                result = verifier.verify(
                    reference_path,
                    submitted_path
                )

            st.markdown("<br>", unsafe_allow_html=True)

            st.markdown("""
            <div class="section-heading">Analysis result</div>
            <div class="section-subtitle">
                Signature similarity assessment completed.
            </div>
            """, unsafe_allow_html=True)

            if result["is_match"]:

                st.markdown("""
                <div class="result-card">
                    <div class="result-match">✓ &nbsp; MATCH</div>
                    <div class="result-description">
                        The submitted signature is sufficiently similar
                        to the reference signature.
                    </div>
                </div>
                """, unsafe_allow_html=True)

            else:

                st.markdown("""
                <div class="result-card">
                    <div class="result-nonmatch">✕ &nbsp; NON-MATCH</div>
                    <div class="result-description">
                        The submitted signature is not sufficiently similar
                        to the reference signature.
                    </div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            metric1, metric2, metric3 = st.columns(3)

            metric1.metric(
                "Similarity distance",
                f"{result['distance']:.4f}"
            )

            metric2.metric(
                "Decision threshold",
                f"{result['threshold']:.4f}"
            )

            metric3.metric(
                "Assessment",
                result["result"]
            )

            st.markdown("""
            <div class="note">
                <strong>How to interpret this result</strong><br>
                A lower Euclidean distance indicates more similar
                signature embeddings. A distance at or below the
                configured threshold is classified as a match.
                This automated assessment does not independently
                establish signature authenticity.
            </div>
            """, unsafe_allow_html=True)

        except Exception as error:

            st.error(f"Analysis failed: {error}")

        finally:

            for path in [reference_path, submitted_path]:

                if path and os.path.exists(path):
                    os.remove(path)


# ---------------- FOOTER ----------------

st.markdown("""
<div class="footer">
    <strong>StrokeSense.</strong><br>
    Intelligent Signature Analysis
</div>
""", unsafe_allow_html=True)
