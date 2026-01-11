import streamlit as st
import requests
import base64
import urllib.parse
from datetime import datetime

# --- CONFIGURATION & ASSETS ---
st.set_page_config(
    page_title="Simple Social",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Modern Dark/Glass UI
def load_css():
    st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

        /* Global Reset & Typography */
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
            color: #E0E0E0;
        }
        
        /* Dark Theme Background */
        .stApp {
            background-color: #0E1117;
            background-image: radial-gradient(at 0% 0%, rgba(76, 29, 149, 0.15) 0px, transparent 50%),
                              radial-gradient(at 100% 100%, rgba(236, 72, 153, 0.15) 0px, transparent 50%);
            background-attachment: fixed;
        }

        /* Inputs & Widgets */
        .stTextInput > div > div > input, .stTextArea > div > div > textarea {
            background-color: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            color: white;
            padding: 12px 15px;
            transition: all 0.3s ease;
        }
        .stTextInput > div > div > input:focus, .stTextArea > div > div > textarea:focus {
            border-color: #8B5CF6;
            box-shadow: 0 0 0 2px rgba(139, 92, 246, 0.2);
            background-color: rgba(255, 255, 255, 0.08);
        }

        /* Buttons */
        .stButton > button {
            border-radius: 12px;
            padding: 0.5rem 1rem;
            font-weight: 600;
            border: none;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.3);
        }
        
        /* Primary Button (Gradient) */
        div[data-testid="stVerticalBlock"] .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #8B5CF6 0%, #EC4899 100%);
            color: white;
            border: 1px solid rgba(255,255,255,0.1);
        }

        /* Secondary Button */
        div[data-testid="stVerticalBlock"] .stButton > button[kind="secondary"] {
            background: rgba(255, 255, 255, 0.05);
            color: #E0E0E0;
            border: 1px solid rgba(255,255,255,0.1);
        }

        /* Card Container Styles */
        .social-card {
            background: rgba(30, 30, 30, 0.6);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 16px;
            padding: 24px;
            margin-bottom: 24px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        }

        /* Headers */
        h1, h2, h3 {
            font-weight: 700 !important;
            letter-spacing: -0.02em;
            background: linear-gradient(90deg, #FFFFFF, #A5B4FC);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        /* Sidebar */
        section[data-testid="stSidebar"] {
            background-color: rgba(17, 24, 39, 0.7);
            border-right: 1px solid rgba(255, 255, 255, 0.05);
        }
        
        /* Custom "Hr" */
        .divider {
            height: 1px;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
            margin: 20px 0;
        }
        
        /* Alerts */
        .stSuccess, .stError, .stInfo {
            border-radius: 12px;
            border: none;
            background-color: rgba(30,30,30,0.8);
            backdrop-filter: blur(5px);
        }

    </style>
    """, unsafe_allow_html=True)

load_css()

# --- STATE MANAGEMENT ---
if 'token' not in st.session_state:
    st.session_state.token = None
if 'user' not in st.session_state:
    st.session_state.user = None


def get_headers():
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}

# --- HELPER FUNCTIONS ---
def encode_text_for_overlay(text):
    if not text: return ""
    base64_text = base64.b64encode(text.encode('utf-8')).decode('utf-8')
    return urllib.parse.quote(base64_text)

def create_transformed_url(original_url, transformation_params, caption=None):
    if caption:
        encoded_caption = encode_text_for_overlay(caption)
        # Gradient text overlay at bottom
        text_overlay = f"l-text,ie-{encoded_caption},ly-N30,lx-30,fs-40,co-white,ff-Inter,bg-00000090,pa-20,r-10,l-end"
        transformation_params = f"{transformation_params},{text_overlay}" if transformation_params else text_overlay

    if not transformation_params:
        return original_url

    parts = original_url.split("/")
    # Naive URL parsing - assumes ImageKit structure
    try:
        imagekit_id = parts[3]
        file_path = "/".join(parts[4:])
        base_url = "/".join(parts[:4])
        return f"{base_url}/tr:{transformation_params}/{file_path}"
    except IndexError:
        return original_url

# --- PAGES ---

def login_page():
    # Centered layout using columns
    col1, col2, col3 = st.columns([1, 1.2, 1])
    
    with col2:
        st.markdown("<br>" * 4, unsafe_allow_html=True) # Spacer
        
        with st.container():
            st.markdown("""
                <div style="text-align: center; margin-bottom: 2rem;">
                    <h1 style="font-size: 3rem; margin-bottom: 0.5rem;">✨</h1>
                    <h1>Simple Social</h1>
                    <p style="color: #9CA3AF;">Join the community today.</p>
                </div>
            """, unsafe_allow_html=True)
            
            # Use tabs for a cleaner switch
            tab1, tab2 = st.tabs(["Login", "Sign Up"])
            
            with tab1:
                with st.form("login_form"):
                    email = st.text_input("Email", placeholder="name@example.com")
                    password = st.text_input("Password", type="password", placeholder="••••••••")
                    
                    submitted = st.form_submit_button("Sign In", type="primary", use_container_width=True)
                    if submitted:
                        if not email or not password:
                            st.warning("Please fill in all fields")
                        else:
                            try:
                                login_data = {"username": email, "password": password}
                                response = requests.post("http://localhost:8000/auth/jwt/login", data=login_data)
                                
                                if response.status_code == 200:
                                    token_data = response.json()
                                    st.session_state.token = token_data["access_token"]
                                    user_response = requests.get("http://localhost:8000/users/me", headers=get_headers())
                                    if user_response.status_code == 200:
                                        st.session_state.user = user_response.json()
                                        st.toast("Welcome back!", icon="👋")
                                        st.rerun()
                                else:
                                    st.error("Invalid credentials")
                            except Exception as e:
                                st.error(f"Connection error: {e}")

            with tab2:
                with st.form("signup_form"):
                    new_email = st.text_input("Email", placeholder="name@example.com", key="up_email")
                    new_password = st.text_input("Password", type="password", placeholder="••••••••", key="up_pass")
                    
                    submitted = st.form_submit_button("Create Account", type="primary", use_container_width=True)
                    if submitted:
                        if not new_email or not new_password:
                            st.warning("Please fill in all fields")
                        else:
                            try:
                                signup_data = {"email": new_email, "password": new_password}
                                response = requests.post("http://localhost:8000/auth/register", json=signup_data)
                                if response.status_code == 201:
                                    st.success("Account created! Please log in.")
                                else:
                                    st.error("Registration failed. Email might be taken.")
                            except Exception as e:
                                st.error(f"Connection error: {e}")

def upload_page():
    st.markdown("<h1>📸 Create Post</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #9CA3AF; margin-bottom: 2rem;'>Share your moments with the world.</p>", unsafe_allow_html=True)

    col1, col2 = st.columns([1.5, 1])
    
    with col1:
        st.markdown('<div class="social-card">', unsafe_allow_html=True)
        uploaded_file = st.file_uploader("Choose media", type=['png', 'jpg', 'jpeg', 'mp4', 'mov'])
        
        if uploaded_file:
            st.info(f"Selected: {uploaded_file.name}")
            # Preview
            if uploaded_file.type.startswith('image'):
                st.image(uploaded_file, caption="Preview", use_container_width=True)
            elif uploaded_file.type.startswith('video'):
                st.video(uploaded_file)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="social-card">', unsafe_allow_html=True)
        with st.form("upload_form"):
            caption = st.text_area("Caption", placeholder="Write a caption...", height=150)
            st.markdown("<br>", unsafe_allow_html=True)
            submitted = st.form_submit_button("Share Post", type="primary", use_container_width=True)
            
            if submitted:
                if not uploaded_file:
                    st.warning("Please select a file first.")
                else:
                    with st.spinner("Uploading to cloud..."):
                        try:
                            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                            data = {"caption": caption}
                            response = requests.post("http://localhost:8000/upload", files=files, data=data, headers=get_headers())
                            
                            if response.status_code == 200:
                                st.balloons()
                                st.toast("Posted successfully!", icon="✅")
                            else:
                                st.error("Upload failed. Please try again.")
                        except Exception as e:
                            st.error(f"Error: {e}")
        st.markdown('</div>', unsafe_allow_html=True)

def feed_page():
    st.markdown("""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
            <h1>🏠 Your Feed</h1>
            <button style="background: none; border: 1px solid rgba(255,255,255,0.2); padding: 5px 10px; border-radius: 8px; color: white;">Latest</button>
        </div>
    """, unsafe_allow_html=True)

    try:
        response = requests.get("http://localhost:8000/feed", headers=get_headers())
        if response.status_code == 200:
            posts = response.json()["posts"]
            
            if not posts:
                st.markdown("""
                    <div style="text-align: center; padding: 4rem; color: #6B7280;">
                        <h3>It's quiet here... 🦗</h3>
                        <p>Be the first to post something!</p>
                    </div>
                """, unsafe_allow_html=True)
                return

            # Masonry-like grid using columns for larger screens? 
            # For simplicity and vertical feed feel, we'll use a centered column
            left_spacer, main_feed, right_spacer = st.columns([1, 2, 1])
            
            with main_feed:
                for post in posts:
                    # Card Container
                    with st.container():
                        st.markdown('<div class="social-card">', unsafe_allow_html=True)
                        
                        # Header
                        col_av, col_name, col_act = st.columns([0.5, 3, 0.5])
                        with col_av:
                            st.markdown("👤") # Placeholder avatar
                        with col_name:
                            st.markdown(f"**{post['email'].split('@')[0]}**")
                            st.caption(f"{post['created_at'][:10]}")
                        with col_act:
                            if post.get('is_owner', False):
                                if st.button("🗑️", key=f"del_{post['id']}", help="Delete"):
                                    requests.delete(f"http://localhost:8000/posts/{post['id']}", headers=get_headers())
                                    st.rerun()

                        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

                        # Content
                        # We use the generic transformation I fixed earlier for rounded corners and shadow
                        media_style = "w-600,ar-4-3,cm-pad_resize,bg-1E1E1E,r-12" 
                        caption = post.get('caption', '')
                        
                        if post['file_type'] == 'image':
                            # removed caption from create_transformed_url to avoid overlay issues
                            final_url = create_transformed_url(post['url'], media_style, None)
                            st.image(final_url, use_container_width=True)
                        else:
                            st.video(post['url'])
                            
                        if caption:
                            st.markdown(f"<p style='margin-top: 10px; color: #E0E0E0;'>{caption}</p>", unsafe_allow_html=True)
                        
                        # Footer Actions (Fake)
                        st.markdown("""
                            <div style="display: flex; gap: 1rem; margin-top: 1rem; color: #9CA3AF;">
                                <span>❤️ Like</span>
                                <span>💬 Comment</span>
                                <span>🚀 Share</span>
                            </div>
                        """, unsafe_allow_html=True)
                        
                        st.markdown('</div>', unsafe_allow_html=True)
                        
        else:
            st.error("Could not fetch feed. Is the backend running?")
    except Exception as e:
        st.error(f"Connection error: {e}")

# --- MAIN NAV ---
if st.session_state.user is None:
    login_page()
else:
    with st.sidebar:
        st.markdown(f"""
            <div style="padding: 1rem 0;">
                <div style="width: 50px; height: 50px; background: linear-gradient(135deg, #8B5CF6, #EC4899); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 1.5rem; margin-bottom: 1rem;">
                    {st.session_state.user['email'][0].upper()}
                </div>
                <h3>{st.session_state.user['email'].split('@')[0]}</h3>
                <p style="color: #9CA3AF; font-size: 0.8rem;">{st.session_state.user['email']}</p>
            </div>
            <div class="divider"></div>
        """, unsafe_allow_html=True)
        
        page = st.radio("Navigation", ["🏠 Feed", "📸 Create"], label_visibility="collapsed")
        
        st.markdown("<br>" * 10, unsafe_allow_html=True)
        if st.button("Log Out", type="secondary", use_container_width=True):
            st.session_state.user = None
            st.session_state.token = None
            st.rerun()

    if page == "🏠 Feed":
        feed_page()
    else:
        upload_page()