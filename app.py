import streamlit as st
import pandas as pd
from PIL import Image
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import datetime, timezone
from io import BytesIO
import hashlib

st.set_page_config(page_title='StrokeSense | Signature verification', page_icon='SS', layout='wide')
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
:root{--strokesense-font:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}
html,body,.stApp,[data-testid="stSidebar"],h1,h2,h3,h4,h5,h6,p,label,button,input,textarea,select,[data-testid="stMarkdownContainer"],[data-testid="stMetricValue"],[data-testid="stMetricLabel"]{font-family:var(--strokesense-font)}
h1,h2,h3,h4{font-weight:600;letter-spacing:-0.035em}
p,label,button{letter-spacing:-0.01em}

.block-container{max-width:1180px;padding-top:3rem;padding-bottom:2rem}
[data-testid="stSidebar"]{border-right:1px solid #e1e5eb;background:#f4f6f9}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2{font-size:23px;letter-spacing:-1px}
[data-testid="stMetric"]{background:white;border:1px solid #e1e5eb;padding:16px;border-radius:8px}
[data-testid="stMetricValue"]{font-size:25px}
div[data-testid="stVerticalBlockBorderWrapper"]{border-radius:10px;border-color:#dce2e9;background:white}
[data-testid="stFileUploaderDropzone"]{background:#f7f9fc;border:1px dashed #b8c3d2;border-radius:7px}
.pagehead{border-bottom:1px solid #e0e5ec;padding-bottom:20px;margin-bottom:22px}
.pagehead h1{font-size:30px;letter-spacing:-0.9px;font-weight:600;margin:6px 0;color:#17283e;padding:0}
.pagehead p{color:#59677a;font-size:14px;margin:0}
.crumb{font-size:12px;color:#65758b;font-weight:500}
.brand{font-size:22px;font-weight:600;letter-spacing:-0.7px;color:#17283e;margin-bottom:4px}
.brand span{display:inline-block;background:#233e62;color:white;font-size:13px;letter-spacing:0;padding:8px;border-radius:7px;margin-right:9px}
.stButton button[kind="primary"]{min-height:44px;font-weight:600;border-radius:7px}
[data-testid="stImage"] img{max-height:250px;object-fit:contain;background:white}
.empty-preview{height:140px;display:flex;align-items:center;justify-content:center;flex-direction:column;border:1px solid #e6eaf0;border-radius:6px;background:repeating-linear-gradient(0deg,#fff,#fff 27px,#edf0f4 28px,#fff 29px);color:#65758b;font-size:13px;margin:8px 0}
.empty-preview span{font-size:11px;color:#8793a3;margin-top:5px}
</style>""",unsafe_allow_html=True)
@st.cache_resource
def load_verifier():
    from src.verification import SignatureVerifier
    return SignatureVerifier()

def decode(upload):
    if upload.size > 10*1024*1024: raise ValueError('Image exceeds 10 MB.')
    with Image.open(BytesIO(upload.getvalue())) as im:
        if im.width*im.height > 20_000_000: raise ValueError('Image dimensions are too large.')
        im.load()
        rgba=im.convert('RGBA'); bg=Image.new('RGBA',rgba.size,'white'); bg.alpha_composite(rgba)
        return bg.convert('RGB')

for k,v in [('history',[]),('result',None),('upload_version',0)]:
    if k not in st.session_state: st.session_state[k]=v
with st.sidebar:
    st.markdown('<div class="brand"><span>SS</span>StrokeSense</div>',unsafe_allow_html=True)
    st.caption('Signature verification workspace')
    st.divider()
    page=st.radio('Workspace',['Verification','History','Model analytics','About'],label_visibility='collapsed')
    st.divider()
    try:
        verifier=load_verifier(); st.success('Model ready'); st.caption(f'Device: {verifier.device}')
    except Exception as exc:
        verifier=None; st.warning('Model unavailable'); st.caption(str(exc))
    st.caption(f'{len(st.session_state.history)} comparisons in this session')
    st.caption('Research prototype · Human review required')

if page=='Verification':
    st.markdown('<div class="pagehead"><div class="crumb">Workspace / Verification</div><h1>Signature verification</h1><p>Compare a reference signature with a questioned signature.</p></div>',unsafe_allow_html=True)
    st.markdown('#### New comparison')
    st.caption('Upload two clear images of handwritten signatures. Use a known reference sample for comparison.')
    files=[]; images=[]
    for col,label,key in zip(st.columns(2),['Reference signature','Questioned signature'],['ref','query']):
        with col:
            with st.container(border=True):
                st.markdown('**'+label+'**'); st.caption('PNG or JPEG · up to 10 MB')
                f=st.file_uploader(label,type=['png','jpg','jpeg'],key=f'{key}_{st.session_state.upload_version}',label_visibility='collapsed'); files.append(f)
                im=None
                if f:
                    try: im=decode(f); st.image(im,use_container_width=True)
                    except Exception as exc: st.error(str(exc))
                else: st.markdown('<div class="empty-preview">No signature uploaded<span>Image preview</span></div>',unsafe_allow_html=True)
                images.append(im)
    ready=all(im is not None for im in images)
    fingerprint=tuple(hashlib.sha256(f.getvalue()).hexdigest() for f in files) if ready else None
    if st.session_state.result and st.session_state.result['fingerprint']!=fingerprint: st.session_state.result=None
    preview=st.checkbox('Show model preprocessing preview',value=False)
    run,reset=st.columns([4,1])
    if reset.button('Reset',use_container_width=True):
        st.session_state.upload_version+=1; st.session_state.result=None; st.rerun()
    if run.button('Compare signatures',type='primary',use_container_width=True,disabled=not ready or verifier is None):
        st.session_state.result=None
        try:
            with st.spinner('Extracting signature embeddings…'), TemporaryDirectory() as tmp:
                paths=[str(Path(tmp)/f'{i}.png') for i in range(2)]
                for im,p in zip(images,paths): im.save(p)
                result=verifier.verify(*paths)
                row={'Time (UTC)':datetime.now(timezone.utc).isoformat(timespec='seconds'),'Reference':files[0].name,'Questioned':files[1].name,'Distance':float(result['distance']),'Threshold':float(result['threshold']),'Assessment':'Match' if result['is_match'] else 'Non-match'}
                st.session_state.history.append(row)
                st.session_state.result={'fingerprint':fingerprint,'row':row,'match':bool(result['is_match'])}
        except Exception as exc: st.error(f'Analysis failed: {exc}')
    if preview and ready:
        with st.expander('Preprocessed model inputs'):
            try:
                from src.preprocessing import preprocess_signature
                with TemporaryDirectory() as tmp:
                    for i,col in enumerate(st.columns(2)):
                        p=str(Path(tmp)/f'{i}.png'); images[i].save(p)
                        arr=preprocess_signature(p).detach().cpu().squeeze().numpy(); col.image(arr,clamp=True,caption=['Reference','Questioned'][i],use_container_width=True)
            except Exception as exc: st.warning(f'Preview unavailable: {exc}')
    st.markdown('#### Verification result')
    result=st.session_state.result
    if result:
        row=result['row']; (st.success if result['match'] else st.warning)('Model assessment: '+row['Assessment'])
        a,b,c=st.columns(3); a.metric('Euclidean distance',f"{row['Distance']:.4f}"); b.metric('Decision threshold',f"{row['Threshold']:.4f}"); c.metric('Threshold − distance',f"{row['Threshold']-row['Distance']:.4f}")
        st.caption('Lower distance indicates greater embedding similarity. This is not an authenticity probability.')
        st.download_button('Export comparison (CSV)',pd.DataFrame([row]).to_csv(index=False),'comparison.csv','text/csv')
    else:
        with st.container(border=True):
            st.markdown('**No comparison yet**')
            st.caption('Upload both signatures and select Compare signatures to view the model assessment and distance.')
elif page=='History':
    st.title('Verification history'); st.caption('Session-only records. Signature images are not included in history.')
    if st.session_state.history:
        df=pd.DataFrame(st.session_state.history[::-1]); st.dataframe(df,use_container_width=True,hide_index=True)
        st.download_button('Export history',df.to_csv(index=False),'history.csv','text/csv')
        if st.button('Clear session history'): st.session_state.history=[]; st.rerun()
    else: st.info('No comparisons yet.')
elif page=='Model analytics':
    st.title('Model analytics'); st.caption('Published original benchmark — not live accuracy or V2 results.')
    for col,(name,value) in zip(st.columns(4),[('Accuracy','89.81%'),('Precision','87.89%'),('Recall','92.36%'),('ROC-AUC','0.9655')]): col.metric(name,value)
    st.subheader('Confusion matrix · original benchmark'); st.dataframe(pd.DataFrame([[377,55],[33,399]],index=['Actual non-match','Actual match'],columns=['Predicted non-match','Predicted match']),use_container_width=True)
    st.warning('Original benchmark FAR: 12.73%; FRR: 7.64%. 864 generated pairs from 9 held-out writers; pairs are not independent.')
    st.subheader('V2 published test benchmark'); st.write('Accuracy 87.48% · ROC-AUC 94.26% · FAR 19.90% · FRR 5.13%')
    st.caption('These benchmarks use different evaluation protocols. The loaded checkpoint version is not independently identified by this UI.')
else:
    st.title('About StrokeSense'); st.write('Two signature images → shared CNN encoder → normalized embeddings → Euclidean distance → threshold-based assessment.')
    st.markdown('[Project repository](https://github.com/Debanshu-Mondal/StrokeSense)')
st.divider(); st.caption('StrokeSense · Experimental research software. Never use as the sole basis for legal, financial or identity decisions.')
