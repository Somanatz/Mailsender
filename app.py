import streamlit as st
import pandas as pd
import smtplib
from email.message import EmailMessage
from email.utils import make_msgid
from streamlit_quill import st_quill
import base64
import time

st.set_page_config(page_title="Visoma Mass Mailer", page_icon="📧", layout="wide")

# Custom CSS to mimic Visoma brand aesthetics
st.markdown("""
<style>
    .main-header {
        font-size: 32px;
        font-weight: 800;
        color: #294b46;
        margin-bottom: 5px;
        letter-spacing: -0.5px;
    }
    .sub-header {
        font-size: 16px;
        color: #c29a54;
        margin-bottom: 24px;
        font-weight: 600;
    }
    .pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 6px 16px;
        background-color: #f6f3eb;
        border: 1px solid #d6b268;
        border-radius: 9999px;
        color: #294b46;
        font-weight: 600;
        font-size: 14px;
        box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
    }
</style>
""", unsafe_allow_html=True)

# Generate HTML Template
def generate_html_template(category, headline, message_body, include_button=True, button_text="Go to Dashboard", action_url="https://visoma.in", include_footer=True, footer_text="You are receiving this email because you are registered as a contributor on the Visoma platform."):
    # We use a CID for the logo if we attach it, else a fallback or no logo
    logo_src = "cid:visomalogo"

    button_html = ""
    if include_button:
        button_html = f"""
        <!-- Action Button -->
        <div style="margin: 40px 0 20px 0;">
            <a href="{action_url}" style="display: inline-block; padding: 12px 24px; background-color: #ffffff; color: #94a3b8; text-decoration: none; font-weight: 600; font-size: 14px; border-radius: 6px; border: 1px solid #e2e8f0;">
                {button_text}
            </a>
        </div>
        """
        
    footer_html = ""
    if include_footer:
        footer_html = f"""
        <!-- Custom Footer Text -->
        <div style="font-size: 12px; color: #64748b; line-height: 1.6; margin-bottom: 10px;">
            {footer_text}
        </div>
        """

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            @media only screen and (max-width: 600px) {{
                .email-container {{
                    width: 100% !important;
                    border-radius: 0 !important;
                    border: none !important;
                }}
                .content-padding {{
                    padding: 20px !important;
                }}
                .headline-text {{
                    font-size: 20px !important;
                }}
            }}
        </style>
    </head>
    <body style="margin: 0; padding: 20px; background-color: #f4f4f4; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
        <!--[if mso]>
        <table align="center" border="0" cellspacing="0" cellpadding="0" width="600">
        <tr>
        <td align="center" valign="top" width="600">
        <![endif]-->
        <table class="email-container" width="100%" border="0" cellspacing="0" cellpadding="0" style="max-width: 600px; margin: 0 auto; background-color: #ffffff; border: 1px solid #e5e5e5; border-radius: 12px; overflow: hidden;">
            <tr>
                <td class="content-padding" style="padding: 40px; text-align: center;">
                    <!-- Logo -->
                    <img src="{logo_src}" alt="Visoma" style="height: 40px; margin-bottom: 30px;" />
                    
                    <!-- Category Pill -->
                    <div style="margin-bottom: 24px;">
                        <span style="display: inline-block; padding: 6px 16px; border: 1px solid #e2e8f0; border-radius: 20px; font-size: 11px; font-weight: 700; letter-spacing: 1px; color: #475569; text-transform: uppercase;">
                            {category}
                        </span>
                    </div>

                    <!-- Headline -->
                    <h2 class="headline-text" style="color: #0f172a; margin: 0 0 24px 0; font-size: 24px; font-weight: bold; line-height: 1.3;">
                        {headline}
                    </h2>

                    <!-- Message Body -->
                    <div style="text-align: left; color: #334155; line-height: 1.6; font-size: 15px;">
                        {message_body}
                    </div>

                    <!-- Sign-off -->
                    <div style="text-align: left; color: #334155; line-height: 1.6; font-size: 15px; margin-top: 30px;">
                        Best regards,<br/>
                        Visoma Team
                    </div>

                    {button_html}
                </td>
            </tr>
            <tr>
                <td class="content-padding" style="background-color: #ffffff; padding: 30px 40px; text-align: center; border-top: 1px solid #f1f5f9;">
                    {footer_html}
                    <div style="font-size: 12px; color: #64748b; line-height: 1.6;">
                        &copy; 2026 Visoma AI Solutions. All rights reserved.<br/>
                        <a href="https://visoma.in" style="color: #64748b; text-decoration: underline;">visoma.in</a>
                    </div>
                </td>
            </tr>
        </table>
        <!--[if mso]>
        </td>
        </tr>
        </table>
        <![endif]-->
    </body>
    </html>
    """

def send_email(sender_email, sender_password, smtp_server, smtp_port, recipients, subject, html_content, logo_bytes, logo_ext):
    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        
        for recipient in recipients:
            msg = EmailMessage()
            msg['Subject'] = subject
            msg['From'] = f"Visoma Portal <{sender_email}>"
            msg['To'] = recipient

            msg.add_alternative(html_content, subtype='html')
            
            # Attach Logo inline
            if logo_bytes:
                # We need to extract the CID we put in the HTML
                # email.message allows adding related resources
                # The html uses <img src="cid:visomalogo">
                msg.get_payload()[0].add_related(logo_bytes, 'image', logo_ext, cid='<visomalogo>')

            server.send_message(msg)
            
        server.quit()
        return True, "Emails sent successfully!"
    except Exception as e:
        return False, str(e)


# Sidebar for Configuration
with st.sidebar:
    st.header("⚙️ Email Configuration")
    smtp_server = st.text_input("SMTP Server", value="smtp.gmail.com")
    smtp_port = st.number_input("SMTP Port", value=587, step=1)
    sender_email = st.text_input("Sender Email (Visoma Portal)")
    sender_password = st.text_input("App Password", type="password")
    
    st.markdown("---")
    st.header("🖼️ Branding")
    use_gif_logo = st.toggle("Use Animated GIF Logo", value=False)
    if use_gif_logo:
        logo_file = st.file_uploader("Upload GIF Logo", type=['gif'])
    else:
        logo_file = st.file_uploader("Upload Company Logo (PNG/JPG)", type=['png', 'jpg', 'jpeg'])

# Main Content
st.markdown('<div class="main-header">Mass Mailer</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Send branded announcements to all registered contributors</div>', unsafe_allow_html=True)

tab1, tab2 = st.tabs(["Single Person Mail Sender", "Multiple Person Mail Sender"])

with tab1:
    single_email = st.text_input("Recipient Email")

with tab2:
    csv_file = st.file_uploader("Upload CSV File (Must contain 'email' column)", type=['csv'])
    multiple_emails = []
    if csv_file is not None:
        try:
            df = pd.read_csv(csv_file)
            if 'email' in df.columns:
                multiple_emails = df['email'].dropna().tolist()
                st.success(f"Loaded {len(multiple_emails)} emails from CSV.")
                with st.expander("View loaded emails"):
                    st.dataframe(df)
            else:
                st.error("CSV file must contain a column named 'email'.")
        except Exception as e:
            st.error(f"Error reading CSV: {e}")

# Form Layout
st.markdown("### 📝 Message Details")

col1, col2 = st.columns(2)
with col1:
    category_choice = st.selectbox("Announcement Category", [
        "Announcements", 
        "New Job Posts", 
        "New Assessment Category", 
        "System Update",
        "Custom..."
    ])
    if category_choice == "Custom...":
        category = st.text_input("Enter Custom Category", placeholder="e.g., Important Notice")
    else:
        category = category_choice
with col2:
    subject = st.text_input("Email Subject", placeholder="e.g., We've added new Audio Data roles!")

headline = st.text_input("Email Headline (Inside Template)", placeholder="e.g., Exciting New Opportunities Available")

st.markdown("**Message Content**")
# Rich text editor
message_content = st_quill(
    placeholder="Compose your announcement with rich formatting...",
    html=True,
    key="quill_editor"
)

st.markdown("---")
st.markdown("### 🖱️ Action Button Settings")
include_button = st.toggle("Include Action Button", value=True)
button_text = "Go to Dashboard"
action_url = "https://visoma.in"
if include_button:
    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        button_text = st.text_input("Button Text", value="Go to Dashboard", placeholder="e.g., Visit Visoma")
    with col_btn2:
        action_url = st.text_input("Button URL", value="https://visoma.in")

st.markdown("---")
st.markdown("### 📄 Footer Settings")
include_footer = st.toggle("Include Footer Note", value=True)
footer_text = ""
if include_footer:
    st.markdown("**Footer Text Editor**")
    footer_text = st_quill(
        value="You are receiving this email because you are registered as a contributor on the Visoma platform.",
        placeholder="Enter footer text here...",
        html=True,
        key="quill_footer"
    )

# Render Preview
with st.expander("👁️ Preview Email Template"):
    if subject or headline or message_content:
        preview_html = generate_html_template(
            category=category, 
            headline=headline if headline else "[Headline]", 
            message_body=message_content if message_content else "[Message Body]",
            include_button=include_button,
            button_text=button_text,
            action_url=action_url,
            include_footer=include_footer,
            footer_text=footer_text
        )
        st.components.v1.html(preview_html, height=600, scrolling=True)
    else:
        st.info("Fill out the details above to see a preview.")

# Send Action
if st.button("🚀 Send Email", type="primary", use_container_width=True):
    # Validate form
    if not sender_email or not sender_password:
        st.error("Please configure your SMTP credentials in the sidebar.")
    elif not subject or not headline or not message_content:
        st.error("Please fill out subject, headline, and message content.")
    else:
        recipients = []
        # Determine which tab is active / what to send based on inputs
        # Streamlit doesn't natively expose the active tab index easily in a button callback,
        # but we can infer: if single_email is filled and not csv, use single. 
        # Better approach: Have separate buttons per tab, OR gather all valid recipients.
        
        # Let's combine them or use logic
        # For simplicity, if they entered a single email, add it
        if single_email:
            recipients.append(single_email)
        # Add CSV emails
        if multiple_emails:
            recipients.extend(multiple_emails)
            
        # Deduplicate
        recipients = list(set(recipients))
        
        if not recipients:
            st.error("No recipients found. Please provide a single email or upload a CSV.")
        else:
            with st.spinner(f"Sending emails to {len(recipients)} recipients..."):
                # Handle Logo
                logo_bytes = None
                logo_ext = 'png'
                if logo_file is not None:
                    logo_bytes = logo_file.read()
                    logo_ext = logo_file.name.split('.')[-1].lower()
                    if logo_ext == 'jpg':
                        logo_ext = 'jpeg'
                
                html_content = generate_html_template(
                    category=category,
                    headline=headline,
                    message_body=message_content,
                    include_button=include_button,
                    button_text=button_text,
                    action_url=action_url,
                    include_footer=include_footer,
                    footer_text=footer_text
                )
                
                success, msg = send_email(
                    sender_email=sender_email,
                    sender_password=sender_password,
                    smtp_server=smtp_server,
                    smtp_port=smtp_port,
                    recipients=recipients,
                    subject=subject,
                    html_content=html_content,
                    logo_bytes=logo_bytes,
                    logo_ext=logo_ext
                )
                
                if success:
                    st.success(msg)
                else:
                    st.error(f"Failed to send emails: {msg}")
