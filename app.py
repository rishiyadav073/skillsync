import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import time
from fpdf import FPDF
import base64
import os

# --- PAGE CONFIG ---
st.set_page_config(page_title="SkillSync Professional", page_icon="📈", layout="wide")

# --- CUSTOM CSS ---
def apply_custom_css():
    st.markdown("""
        <style>
            /* Clean Tech Aesthetic Colors */
            :root {
                --deep-navy: #0E1117;
                --accent-blue: #007BFF;
                --success-green: #28A745;
                --text-light: #E0E0E0;
            }
            
            /* Global Background */
            .stApp {
                background-color: var(--deep-navy);
                color: var(--text-light);
            }

            /* Glassmorphism Card Style (for HTML elements) */
            .glass-card {
                background: rgba(255, 255, 255, 0.05);
                border-radius: 15px;
                padding: 20px;
                backdrop-filter: blur(10px);
                -webkit-backdrop-filter: blur(10px);
                border: 1px solid rgba(255, 255, 255, 0.1);
                margin-bottom: 20px;
                box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
            }
            
            /* Typography Improvements */
            h1, h2, h3, h4, h5, h6 {
                color: var(--accent-blue) !important;
                font-family: 'Inter', 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            }
            
            .metric-title {
                font-size: 1.2rem;
                font-weight: 500;
                color: var(--text-light);
                margin-bottom: 10px;
            }

            .metric-value {
                font-size: 2.8rem;
                font-weight: 700;
                color: var(--success-green);
                text-shadow: 0 0 10px rgba(40, 167, 69, 0.3);
            }
            
            /* Customizing Streamlit components */
            div[data-testid="stSidebar"] {
                background-color: rgba(14, 17, 23, 0.8) !important;
                border-right: 1px solid rgba(255, 255, 255, 0.1);
            }
            
            .stButton>button {
                background: linear-gradient(135deg, var(--accent-blue), #0056b3);
                color: white;
                border-radius: 8px;
                border: none;
                transition: all 0.3s ease;
                font-weight: 600;
                padding: 10px 24px;
            }
            .stButton>button:hover {
                transform: translateY(-2px);
                box-shadow: 0 6px 12px rgba(0, 123, 255, 0.4);
            }
        </style>
    """, unsafe_allow_html=True)

# --- MOCK DATA ---
INDUSTRY_DATA = {
    "Data Scientist": {
        "Core Fundamentals": [
            {"name": "Python", "industry_level": 5, "priority": "High", "time": "4 weeks", "resource": "https://www.coursera.org/specializations/python"},
            {"name": "Statistics", "industry_level": 4, "priority": "High", "time": "6 weeks", "resource": "https://www.khanacademy.org/math/statistics-probability"},
            {"name": "SQL", "industry_level": 4, "priority": "Medium", "time": "3 weeks", "resource": "https://mode.com/sql-tutorial/"}
        ],
        "Professional Tools": [
            {"name": "Pandas/NumPy", "industry_level": 4, "priority": "High", "time": "3 weeks", "resource": "https://pandas.pydata.org/docs/"},
            {"name": "Git/GitHub", "industry_level": 3, "priority": "Medium", "time": "1 week", "resource": "https://docs.github.com/en/get-started"}
        ],
        "Advanced Frameworks": [
            {"name": "Scikit-Learn", "industry_level": 4, "priority": "High", "time": "4 weeks", "resource": "https://scikit-learn.org/stable/tutorial/"},
            {"name": "TensorFlow/PyTorch", "industry_level": 3, "priority": "Low", "time": "8 weeks", "resource": "https://pytorch.org/tutorials/"}
        ]
    },
    "Full-Stack Developer": {
        "Core Fundamentals": [
            {"name": "JavaScript/TypeScript", "industry_level": 5, "priority": "High", "time": "6 weeks", "resource": "https://javascript.info/"},
            {"name": "HTML/CSS", "industry_level": 4, "priority": "High", "time": "2 weeks", "resource": "https://web.dev/learn/css/"},
            {"name": "Data Structures", "industry_level": 3, "priority": "Medium", "time": "4 weeks", "resource": "https://leetcode.com/explore/learn/"}
        ],
        "Professional Tools": [
            {"name": "Git/GitHub", "industry_level": 4, "priority": "High", "time": "1 week", "resource": "https://docs.github.com/en/get-started"},
            {"name": "Docker", "industry_level": 3, "priority": "Medium", "time": "2 weeks", "resource": "https://docs.docker.com/get-started/"}
        ],
        "Advanced Frameworks": [
            {"name": "React/Next.js", "industry_level": 5, "priority": "High", "time": "6 weeks", "resource": "https://react.dev/learn"},
            {"name": "Node.js/Express", "industry_level": 4, "priority": "High", "time": "4 weeks", "resource": "https://nodejs.org/en/learn"}
        ]
    },
    "Software Engineer": {
        "Core Fundamentals": [
            {"name": "Java/C++", "industry_level": 5, "priority": "High", "time": "6 weeks", "resource": "https://www.codecademy.com/"},
            {"name": "System Design", "industry_level": 4, "priority": "High", "time": "4 weeks", "resource": "https://github.com/donnemartin/system-design-primer"},
            {"name": "Data Structures & Algos", "industry_level": 5, "priority": "High", "time": "8 weeks", "resource": "https://leetcode.com/"}
        ],
        "Professional Tools": [
            {"name": "Git/GitHub", "industry_level": 4, "priority": "High", "time": "1 week", "resource": "https://docs.github.com/en"},
            {"name": "Linux/Bash", "industry_level": 4, "priority": "Medium", "time": "3 weeks", "resource": "https://linuxjourney.com/"}
        ],
        "Advanced Frameworks": [
            {"name": "Spring Boot / .NET", "industry_level": 4, "priority": "High", "time": "6 weeks", "resource": "https://spring.io/guides"},
            {"name": "Microservices", "industry_level": 3, "priority": "Low", "time": "4 weeks", "resource": "https://microservices.io/"}
        ]
    },
    "Cloud/DevOps Engineer": {
        "Core Fundamentals": [
            {"name": "Linux Administration", "industry_level": 5, "priority": "High", "time": "4 weeks", "resource": "https://linuxjourney.com/"},
            {"name": "Networking (TCP/IP)", "industry_level": 4, "priority": "High", "time": "3 weeks", "resource": "https://www.cisco.com/"},
            {"name": "Python/Bash Scripting", "industry_level": 4, "priority": "Medium", "time": "4 weeks", "resource": "https://www.learnpython.org/"}
        ],
        "Professional Tools": [
            {"name": "Docker/Kubernetes", "industry_level": 5, "priority": "High", "time": "8 weeks", "resource": "https://kubernetes.io/docs/tutorials/"},
            {"name": "CI/CD (Jenkins/GitLab)", "industry_level": 4, "priority": "High", "time": "3 weeks", "resource": "https://www.jenkins.io/doc/"}
        ],
        "Advanced Frameworks": [
            {"name": "AWS/Azure/GCP", "industry_level": 5, "priority": "High", "time": "8 weeks", "resource": "https://aws.amazon.com/training/"},
            {"name": "Terraform", "industry_level": 4, "priority": "Medium", "time": "4 weeks", "resource": "https://learn.hashicorp.com/terraform"}
        ]
    },
    "Machine Learning Engineer": {
        "Core Fundamentals": [
            {"name": "Python", "industry_level": 5, "priority": "High", "time": "4 weeks", "resource": "https://www.coursera.org/specializations/python"},
            {"name": "Linear Algebra/Calculus", "industry_level": 4, "priority": "Medium", "time": "6 weeks", "resource": "https://www.khanacademy.org/math/linear-algebra"},
            {"name": "Data Structures", "industry_level": 4, "priority": "Medium", "time": "4 weeks", "resource": "https://leetcode.com/"}
        ],
        "Professional Tools": [
            {"name": "Pandas/NumPy", "industry_level": 5, "priority": "High", "time": "3 weeks", "resource": "https://pandas.pydata.org/docs/"},
            {"name": "Git/GitHub", "industry_level": 4, "priority": "High", "time": "1 week", "resource": "https://docs.github.com/en"}
        ],
        "Advanced Frameworks": [
            {"name": "PyTorch/TensorFlow", "industry_level": 5, "priority": "High", "time": "8 weeks", "resource": "https://pytorch.org/tutorials/"},
            {"name": "MLOps (MLflow/Kubeflow)", "industry_level": 3, "priority": "Low", "time": "4 weeks", "resource": "https://mlflow.org/docs/latest/index.html"}
        ]
    },
    "Embedded Systems Engineer": {
        "Core Fundamentals": [
            {"name": "C/C++ Programming", "industry_level": 5, "priority": "High", "time": "6 weeks", "resource": "https://www.learn-c.org/"},
            {"name": "Microcontrollers (ESP32/ARM)", "industry_level": 5, "priority": "High", "time": "8 weeks", "resource": "https://randomnerdtutorials.com/projects-esp32/"},
            {"name": "Electronics & Circuit Design", "industry_level": 4, "priority": "Medium", "time": "4 weeks", "resource": "https://www.sparkfun.com/engineering_basics"}
        ],
        "Professional Tools": [
            {"name": "Hardware Protocols (I2C/SPI/UART)", "industry_level": 4, "priority": "High", "time": "3 weeks", "resource": "https://learn.sparkfun.com/tutorials/i2c/all"},
            {"name": "FreeRTOS / RTOS Concepts", "industry_level": 4, "priority": "High", "time": "5 weeks", "resource": "https://www.freertos.org/"}
        ],
        "Advanced Frameworks": [
            {"name": "Embedded Linux / Yocto", "industry_level": 4, "priority": "Medium", "time": "8 weeks", "resource": "https://bootlin.com/training/embedded-linux/"},
            {"name": "micro-ROS / ROS 2", "industry_level": 3, "priority": "Low", "time": "6 weeks", "resource": "https://micro.ros.org/"}
        ]
    }
}

# --- STATE MANAGEMENT ---
def init_state():
    if "current_step" not in st.session_state:
        st.session_state.current_step = "Setup"
    if "user_skills" not in st.session_state:
        st.session_state.user_skills = {}
    if "selected_role" not in st.session_state:
        st.session_state.selected_role = "Data Scientist"
    if "resume_parsed" not in st.session_state:
        st.session_state.resume_parsed = False

# --- UTILITY FUNCTIONS ---
def generate_pdf_report(role, user_skills, missing_skills):
    pdf = FPDF()
    pdf.add_page()
    
    # Colors
    pdf.set_text_color(14, 17, 23) # Deep Navy
    
    # Title
    pdf.set_font("Arial", 'B', 20)
    pdf.cell(0, 15, txt="SkillSync Personalized Roadmap", ln=True, align='C')
    
    # Subtitle
    pdf.set_font("Arial", 'I', 14)
    pdf.set_text_color(0, 123, 255) # Accent Blue
    pdf.cell(0, 10, txt=f"Target Role: {role}", ln=True, align='C')
    pdf.ln(10)
    
    # Path
    pdf.set_font("Arial", 'B', 16)
    pdf.set_text_color(14, 17, 23)
    pdf.cell(0, 10, txt="Phased Learning Path", ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)
    
    phases = [
        ("Phase 1: Foundation (High Priority)", "High"),
        ("Phase 2: Mastery (Medium Priority)", "Medium"),
        ("Phase 3: Market Ready (Low Priority)", "Low")
    ]
    
    for phase_name, priority in phases:
        phase_skills = []
        for category, skills in INDUSTRY_DATA[role].items():
            for skill in skills:
                if skill['name'] in missing_skills and skill['priority'] == priority:
                    phase_skills.append(skill)
                    
        if phase_skills:
            pdf.set_font("Arial", 'B', 14)
            pdf.set_text_color(40, 167, 69) # Success Green
            pdf.cell(0, 10, txt=phase_name, ln=True)
            
            pdf.set_font("Arial", '', 11)
            pdf.set_text_color(50, 50, 50)
            for s in phase_skills:
                name = s['name'].encode('ascii', 'ignore').decode()
                time_est = s['time'].encode('ascii', 'ignore').decode()
                pdf.cell(0, 8, txt=f"- {name} (Est: {time_est})", ln=True)
                pdf.set_text_color(0, 123, 255)
                pdf.cell(0, 6, txt=f"  Link: {s['resource']}", ln=True)
                pdf.set_text_color(50, 50, 50)
            pdf.ln(5)
            
    pdf_output = "roadmap_export.pdf"
    pdf.output(pdf_output)
    return pdf_output

# --- UI COMPONENTS ---
def render_sidebar():
    with st.sidebar:
        st.markdown("<h1 style='text-align: center; color: #007BFF;'>⚡ SkillSync</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #E0E0E0;'>Professional Career Diagnostic</p>", unsafe_allow_html=True)
        st.markdown("---")
        
        steps = ["Setup", "Skill Assessment", "Dashboard & Roadmap"]
        for step in steps:
            if st.button(step, use_container_width=True, type="primary" if st.session_state.current_step == step else "secondary"):
                st.session_state.current_step = step
                st.rerun()

def render_setup():
    st.header("Step 1: Profile Setup")
    
    with st.container():
        st.subheader("🎯 Target Role")
        role = st.selectbox(
            "Select your desired career path:", 
            list(INDUSTRY_DATA.keys()), 
            index=list(INDUSTRY_DATA.keys()).index(st.session_state.selected_role)
        )
        
        # If user changes role, reset parsed state so they can re-parse or adjust
        if role != st.session_state.selected_role:
            st.session_state.selected_role = role
            st.session_state.resume_parsed = False
    
    st.markdown("---")
    
    with st.container():
        st.subheader("📄 AI Resume Parsing (Mock)")
        st.markdown("Upload your resume to automatically extract your current skills.")
        uploaded_file = st.file_uploader("Choose a PDF or DOCX file", type=['pdf', 'docx'])
        
        if uploaded_file is not None and not st.session_state.resume_parsed:
            with st.spinner("Scanning resume and extracting keywords..."):
                time.sleep(2) # Simulate processing
                
                # Mock extraction logic
                extracted = {}
                if role == "Data Scientist":
                    extracted = {"Python": 3, "SQL": 2, "Pandas/NumPy": 2}
                elif role == "Software Engineer":
                    extracted = {"Java/C++": 3, "Data Structures & Algos": 2, "Git/GitHub": 3}
                elif role == "Cloud/DevOps Engineer":
                    extracted = {"Linux Administration": 3, "Docker/Kubernetes": 2, "Python/Bash Scripting": 2}
                elif role == "Machine Learning Engineer":
                    extracted = {"Python": 4, "PyTorch/TensorFlow": 2, "Pandas/NumPy": 3}
                elif role == "Embedded Systems Engineer":
                    extracted = {"C/C++ Programming": 3, "Microcontrollers (ESP32/ARM)": 2, "Hardware Protocols (I2C/SPI/UART)": 3}
                else:
                    extracted = {"HTML/CSS": 3, "Git/GitHub": 2, "JavaScript/TypeScript": 2}
                    
                for k, v in extracted.items():
                    st.session_state.user_skills[k] = v
                    
                st.session_state.resume_parsed = True
                st.success("Resume parsed successfully! Skills pre-filled in the next step.")
                
    st.markdown("---")
    if st.button("Continue to Assessment ➡️"):
        st.session_state.current_step = "Skill Assessment"
        st.rerun()

def render_assessment():
    st.header("Step 2: Skill Self-Assessment")
    st.markdown("Rate your current proficiency in the following skills (1 = Beginner, 5 = Expert).")
    
    role = st.session_state.selected_role
    categories = INDUSTRY_DATA[role]
    
    for category, skills in categories.items():
        with st.container():
            st.subheader(f"🧩 {category}")
            cols = st.columns(2)
            
            for i, skill in enumerate(skills):
                skill_name = skill['name']
                default_val = st.session_state.user_skills.get(skill_name, 1)
                
                with cols[i % 2]:
                    val = st.select_slider(
                        skill_name,
                        options=[1, 2, 3, 4, 5],
                        value=default_val,
                        key=f"slider_{skill_name}",
                        help=f"Industry Benchmark: {skill['industry_level']} | Priority: {skill['priority']}"
                    )
                    st.session_state.user_skills[skill_name] = val
            st.markdown("---")
            
    if st.button("Generate Diagnostic Dashboard 🚀"):
        st.session_state.current_step = "Dashboard & Roadmap"
        st.rerun()

def render_dashboard():
    st.header("Step 3: Diagnostic Dashboard & Roadmap")
    
    role = st.session_state.selected_role
    categories = INDUSTRY_DATA[role]
    
    # Calculate Scores
    total_weight = 0
    earned_score = 0
    missing_skills = []
    
    plot_skills = []
    plot_user = []
    plot_industry = []
    
    for category, skills in categories.items():
        # Weighting: Core = 3, Tools = 2, Advanced = 1
        weight = 3 if category == "Core Fundamentals" else (2 if category == "Professional Tools" else 1)
        
        for skill in skills:
            skill_name = skill['name']
            industry_lvl = skill['industry_level']
            user_lvl = st.session_state.user_skills.get(skill_name, 1)
            
            plot_skills.append(skill_name)
            plot_user.append(user_lvl)
            plot_industry.append(industry_lvl)
            
            total_weight += (industry_lvl * weight)
            earned_score += (min(user_lvl, industry_lvl) * weight)
            
            if user_lvl < industry_lvl:
                missing_skills.append(skill_name)
                
    readiness_score = int((earned_score / total_weight) * 100) if total_weight > 0 else 0
    
    # Render Top Metrics using Glassmorphism HTML
    target_color = "#28A745" if readiness_score >= 80 else ("#FFC107" if readiness_score >= 50 else "#DC3545")
    status = "Market Ready" if readiness_score >= 80 else ("Developing" if readiness_score >= 50 else "Beginner")
    
    st.markdown(f"""
        <div style="display: flex; gap: 20px; margin-bottom: 20px;">
            <div class="glass-card" style="flex: 1; text-align: center;">
                <div class="metric-title">Readiness Score</div>
                <div class="metric-value">{readiness_score}%</div>
            </div>
            <div class="glass-card" style="flex: 1; text-align: center;">
                <div class="metric-title">Identified Skill Gaps</div>
                <div class="metric-value" style="color: #FFC107;">{len(missing_skills)}</div>
            </div>
            <div class="glass-card" style="flex: 1; text-align: center;">
                <div class="metric-title">Current Status</div>
                <div class="metric-value" style="color: {target_color};">{status}</div>
            </div>
        </div>
    """, unsafe_allow_html=True)
        
    # Visual Data: Plotly Radar Chart
    st.subheader("📊 Skill Gap Fingerprint")
    with st.container():
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(
            r=plot_user,
            theta=plot_skills,
            fill='toself',
            name='Your Profile',
            line_color='#007BFF',
            fillcolor='rgba(0, 123, 255, 0.3)'
        ))
        fig.add_trace(go.Scatterpolar(
            r=plot_industry,
            theta=plot_skills,
            fill='toself',
            name='Industry Benchmark',
            line_color='#28A745',
            fillcolor='rgba(40, 167, 69, 0.1)'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 5], gridcolor='rgba(255,255,255,0.2)'),
                angularaxis=dict(gridcolor='rgba(255,255,255,0.2)')
            ),
            showlegend=True,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white', size=14),
            margin=dict(l=40, r=40, t=40, b=40)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Interactive Roadmap
    st.subheader("🛤️ Your Phased Learning Path")
    
    phases = [
        {"title": "Phase 1: Foundation", "priority": "High", "icon": "🚀"},
        {"title": "Phase 2: Mastery", "priority": "Medium", "icon": "🛠️"},
        {"title": "Phase 3: Market Ready", "priority": "Low", "icon": "🏆"}
    ]
    
    for phase in phases:
        with st.expander(f"{phase['icon']} {phase['title']} ({phase['priority']} Priority)", expanded=(phase['priority'] == 'High')):
            has_skills = False
            for category, skills in categories.items():
                for skill in skills:
                    if skill['name'] in missing_skills and skill['priority'] == phase['priority']:
                        has_skills = True
                        st.markdown(f"#### {skill['name']}")
                        st.markdown(f"**Category:** {category} | **Est. Time:** {skill['time']}")
                        st.markdown(f"👉 [Access Recommended Resource]({skill['resource']})")
                        st.markdown("<hr style='margin: 10px 0; border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
            if not has_skills:
                st.success("✨ You meet or exceed industry benchmarks for this phase!")
    
    st.markdown("---")
    
    # PDF Export
    st.subheader("📥 Export Your Plan")
    st.markdown("Download your personalized roadmap as a PDF to keep track of your progress.")
    
    pdf_path = generate_pdf_report(role, st.session_state.user_skills, missing_skills)
    with open(pdf_path, "rb") as pdf_file:
        PDFbyte = pdf_file.read()
        
    st.download_button(
        label="📄 Download Roadmap (PDF)",
        data=PDFbyte,
        file_name="SkillSync_Professional_Roadmap.pdf",
        mime='application/pdf'
    )

# --- MAIN APP ---
def main():
    apply_custom_css()
    init_state()
    render_sidebar()
    
    if st.session_state.current_step == "Setup":
        render_setup()
    elif st.session_state.current_step == "Skill Assessment":
        render_assessment()
    elif st.session_state.current_step == "Dashboard & Roadmap":
        render_dashboard()

if __name__ == "__main__":
    main()
