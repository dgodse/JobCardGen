import streamlit as st
import pandas as pd
from datetime import datetime, date
import sqlite3
from database import init_database, save_job_card, get_all_job_cards, get_job_card_by_wo, get_next_wo_number
from pdf_generator import generate_pdf
from models import JobCard, JobDetail
import io
import base64
import zipfile

# Initialize the database
init_database()

# Page configuration
st.set_page_config(
    page_title="Kashica Job Card Management",
    page_icon="📋",
    layout="wide"
)

# Title and header
st.title("📋 Kashica Job Card Management System")
st.markdown("---")

# Sidebar for navigation
with st.sidebar:
    st.header("Navigation")
    page = st.radio("Select Page", ["Create Job Card", "View Job Cards", "Edit Job Card", "Search Job Cards", "Dashboard"])

if page == "Create Job Card":
    st.header("Create New Job Card")
    
    # Create two columns for the form
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Basic Information")
        
        # Get next W.O. number
        next_wo = get_next_wo_number()
        wo_number = st.text_input("W.O. No.", value=str(next_wo), disabled=True)
        
        # Date input
        job_date = st.date_input("Date", value=date.today())
        
        # Customer information
        customer_name = st.text_input("Name*", placeholder="Customer Name")
        contact_person = st.text_input("Contact Person", placeholder="Contact Person Name")
        contact_no = st.text_input("Contact No.", placeholder="Phone Number")
        
        # Job information
        job_name = st.text_input("Job Name / File Name*", placeholder="Job or File Name")
        
    with col2:
        st.subheader("Paper & Job Specifications")
        
        # Paper specifications
        col2a, col2b = st.columns(2)
        with col2a:
            final_qty = st.number_input("Final Qty.", min_value=0, value=0)
            paper_size = st.text_input("Paper Size", placeholder="e.g., A4, A3")
            paper_required = st.number_input("Paper Required", min_value=0, value=0)
            no_of_colours = st.number_input("No. of Colours", min_value=0, value=0)
            
        with col2b:
            gsm = st.text_input("GSM", placeholder="Paper weight")
            paper_type = st.text_input("Paper Type", placeholder="e.g., Glossy, Matte")
            final_cut_size = st.text_input("Final Cut Size", placeholder="Final dimensions")
            westage = st.text_input("Westage", placeholder="Wastage amount")
            impression = st.text_input("Impression", placeholder="Number of impressions")
        
        # Additional options
        sample_given = st.selectbox("Sample Given", ["Not Given", "Given"])
        date_of_delivery = st.date_input("Date of Delivery", value=date.today())
        
    # Processing options
    st.subheader("Processing Options")
    col3, col4, col5, col6 = st.columns(4)
    
    with col3:
        punch = st.checkbox("Punch")
        punching = st.checkbox("Punching")
        
    with col4:
        positive_tracing = st.checkbox("Positive / Tracing")
        plate = st.text_input("Plate", placeholder="Plate details")
        
    with col5:
        lamination = st.checkbox("Lamination")
        binding = st.text_input("Binding", placeholder="Binding details")
        
    with col6:
        st.write("**Imposition:**")
        gripper_palti = st.checkbox("Gripper Palti")
        side_palti = st.checkbox("Side Palti")
        single_side = st.checkbox("Single Side")
        front_back = st.checkbox("Front Back")
    
    # Remarks
    remarks = st.text_area("Remarks", placeholder="Additional notes or instructions")
    
    # Job Details Table
    st.subheader("Job Details")
    
    # Initialize session state for job details
    if 'job_details' not in st.session_state:
        st.session_state.job_details = []
    
    # Add new job detail
    with st.expander("Add Job Detail", expanded=True):
        col_detail1, col_detail2, col_detail3, col_detail4 = st.columns(4)
        
        with col_detail1:
            detail_description = st.text_input("Job Description", key="new_detail_desc")
        with col_detail2:
            detail_qty = st.number_input("Quantity", min_value=0, value=0, key="new_detail_qty")
        with col_detail3:
            detail_rate = st.number_input("Rate", min_value=0.0, value=0.0, step=0.01, key="new_detail_rate")
        with col_detail4:
            if st.button("Add Detail"):
                if detail_description and detail_qty > 0 and detail_rate > 0:
                    payment = detail_qty * detail_rate
                    st.session_state.job_details.append({
                        'description': detail_description,
                        'qty': detail_qty,
                        'rate': detail_rate,
                        'payment': payment
                    })
                    st.rerun()
                else:
                    st.error("Please fill all fields with valid values")
    
    # Display job details table
    if st.session_state.job_details:
        df = pd.DataFrame(st.session_state.job_details)
        
        # Add index for deletion
        df_display = df.copy()
        df_display.index = range(1, len(df_display) + 1)
        df_display.columns = ['Job Description', 'Qty', 'Rate', 'Payment']
        
        st.dataframe(df_display, use_container_width=True)
        
        # Total calculation
        total_payment = sum([detail['payment'] for detail in st.session_state.job_details])
        st.metric("Total Payment", f"₹ {total_payment:.2f}")
        
        # Remove detail option
        if len(st.session_state.job_details) > 0:
            detail_to_remove = st.selectbox(
                "Select detail to remove",
                options=range(len(st.session_state.job_details)),
                format_func=lambda x: f"{x+1}. {st.session_state.job_details[x]['description']}"
            )
            if st.button("Remove Selected Detail"):
                st.session_state.job_details.pop(detail_to_remove)
                st.rerun()
    
    # Form submission
    st.markdown("---")
    col_submit1, col_submit2, col_submit3 = st.columns(3)
    
    with col_submit1:
        if st.button("Save Job Card", type="primary"):
            # Validation
            if not customer_name or not job_name:
                st.error("Please fill all required fields (marked with *)")
            else:
                try:
                    # Create job card object
                    job_card = JobCard(
                        wo_number=wo_number,
                        date=job_date,
                        customer_name=customer_name,
                        contact_person=contact_person,
                        contact_no=contact_no,
                        job_name=job_name,
                        final_qty=final_qty,
                        gsm=gsm,
                        paper_type=paper_type,
                        paper_size=paper_size,
                        final_cut_size=final_cut_size,
                        paper_required=paper_required,
                        westage=westage,
                        no_of_colours=no_of_colours,
                        impression=impression,
                        sample_given=sample_given,
                        date_of_delivery=date_of_delivery,
                        punch=punch,
                        punching=punching,
                        positive_tracing=positive_tracing,
                        plate=plate,
                        lamination=lamination,
                        binding=binding,
                        gripper_palti=gripper_palti,
                        side_palti=side_palti,
                        single_side=single_side,
                        front_back=front_back,
                        remarks=remarks,
                        job_details=st.session_state.job_details
                    )
                    
                    # Save to database
                    if save_job_card(job_card):
                        st.success(f"Job Card {wo_number} saved successfully!")
                        
                        # Clear form
                        st.session_state.job_details = []
                        st.rerun()
                    else:
                        st.error(f"Failed to save job card. W.O. number {wo_number} may already exist.")
                    
                except Exception as e:
                    st.error(f"Error saving job card: {str(e)}")
    
    with col_submit2:
        if st.button("Generate PDF"):
            if not customer_name or not job_name:
                st.error("Please fill all required fields to generate PDF")
            else:
                try:
                    # Create temporary job card object
                    job_card = JobCard(
                        wo_number=wo_number,
                        date=job_date,
                        customer_name=customer_name,
                        contact_person=contact_person,
                        contact_no=contact_no,
                        job_name=job_name,
                        final_qty=final_qty,
                        gsm=gsm,
                        paper_type=paper_type,
                        paper_size=paper_size,
                        final_cut_size=final_cut_size,
                        paper_required=paper_required,
                        westage=westage,
                        no_of_colours=no_of_colours,
                        impression=impression,
                        sample_given=sample_given,
                        date_of_delivery=date_of_delivery,
                        punch=punch,
                        punching=punching,
                        positive_tracing=positive_tracing,
                        plate=plate,
                        lamination=lamination,
                        binding=binding,
                        gripper_palti=gripper_palti,
                        side_palti=side_palti,
                        single_side=single_side,
                        front_back=front_back,
                        remarks=remarks,
                        job_details=st.session_state.job_details
                    )
                    
                    # Generate PDF
                    pdf_buffer = generate_pdf(job_card)
                    
                    # Create download button (sanitize filename)
                    safe_wo_number = wo_number.replace('/', '-')
                    st.download_button(
                        label="Download PDF",
                        data=pdf_buffer,
                        file_name=f"job_card_{safe_wo_number}.pdf",
                        mime="application/pdf"
                    )
                    
                except Exception as e:
                    st.error(f"Error generating PDF: {str(e)}")
    
    with col_submit3:
        if st.button("Clear Form"):
            st.session_state.job_details = []
            st.rerun()

elif page == "View Job Cards":
    st.header("All Job Cards")
    
    try:
        job_cards = get_all_job_cards()
        
        if job_cards:
            # Create a summary dataframe
            summary_data = []
            for card in job_cards:
                total_payment = sum([detail['payment'] for detail in card['job_details']]) if card['job_details'] else 0
                summary_data.append({
                    'W.O. No.': card['wo_number'],
                    'Date': card['date'],
                    'Customer': card['customer_name'],
                    'Job Name': card['job_name'],
                    'Total Payment': f"₹ {total_payment:.2f}",
                    'Delivery Date': card['date_of_delivery']
                })
            
            df = pd.DataFrame(summary_data)
            st.dataframe(df, use_container_width=True)
            
            # Select job card to view details
            selected_wo = st.selectbox(
                "Select W.O. Number for detailed view",
                options=[card['wo_number'] for card in job_cards],
                format_func=lambda x: f"W.O. {x}"
            )
            
            if selected_wo:
                selected_card = next(card for card in job_cards if card['wo_number'] == selected_wo)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader(f"Job Card Details - W.O. {selected_wo}")
                    st.write(f"**Date:** {selected_card['date']}")
                    st.write(f"**Customer:** {selected_card['customer_name']}")
                    st.write(f"**Contact Person:** {selected_card['contact_person']}")
                    st.write(f"**Contact No.:** {selected_card['contact_no']}")
                    st.write(f"**Job Name:** {selected_card['job_name']}")
                    st.write(f"**Paper Size:** {selected_card['paper_size']}")
                    st.write(f"**GSM:** {selected_card['gsm']}")
                    st.write(f"**Paper Type:** {selected_card['paper_type']}")
                
                with col2:
                    st.subheader("Job Specifications")
                    st.write(f"**Final Qty:** {selected_card['final_qty']}")
                    st.write(f"**Final Cut Size:** {selected_card['final_cut_size']}")
                    st.write(f"**No. of Colours:** {selected_card['no_of_colours']}")
                    st.write(f"**Delivery Date:** {selected_card['date_of_delivery']}")
                    st.write(f"**Sample Given:** {selected_card['sample_given']}")
                    if selected_card['remarks']:
                        st.write(f"**Remarks:** {selected_card['remarks']}")
                
                # Job details table
                if selected_card['job_details']:
                    st.subheader("Job Details")
                    job_details_df = pd.DataFrame(selected_card['job_details'])
                    job_details_df.columns = ['Description', 'Qty', 'Rate', 'Payment']
                    st.dataframe(job_details_df, use_container_width=True)
                    
                    total = sum([detail['payment'] for detail in selected_card['job_details']])
                    st.metric("Total Payment", f"₹ {total:.2f}")
                
                # Generate PDF for selected job card
                if st.button(f"Download PDF for W.O. {selected_wo}"):
                    try:
                        # Convert dict to JobCard object
                        job_card = JobCard(
                            wo_number=selected_card['wo_number'],
                            date=datetime.strptime(selected_card['date'], '%Y-%m-%d').date(),
                            customer_name=selected_card['customer_name'],
                            contact_person=selected_card['contact_person'],
                            contact_no=selected_card['contact_no'],
                            job_name=selected_card['job_name'],
                            final_qty=selected_card['final_qty'],
                            gsm=selected_card['gsm'],
                            paper_type=selected_card['paper_type'],
                            paper_size=selected_card['paper_size'],
                            final_cut_size=selected_card['final_cut_size'],
                            paper_required=selected_card['paper_required'],
                            westage=selected_card['westage'],
                            no_of_colours=selected_card['no_of_colours'],
                            impression=selected_card['impression'],
                            sample_given=selected_card['sample_given'],
                            date_of_delivery=datetime.strptime(selected_card['date_of_delivery'], '%Y-%m-%d').date(),
                            punch=selected_card['punch'],
                            punching=selected_card['punching'],
                            positive_tracing=selected_card['positive_tracing'],
                            plate=selected_card['plate'],
                            lamination=selected_card['lamination'],
                            binding=selected_card['binding'],
                            gripper_palti=selected_card['gripper_palti'],
                            side_palti=selected_card['side_palti'],
                            single_side=selected_card['single_side'],
                            front_back=selected_card['front_back'],
                            remarks=selected_card['remarks'],
                            job_details=selected_card['job_details']
                        )
                        
                        pdf_buffer = generate_pdf(job_card)
                        
                        safe_wo_number = str(selected_wo).replace('/', '-')
                        st.download_button(
                            label="Download PDF",
                            data=pdf_buffer,
                            file_name=f"job_card_{safe_wo_number}.pdf",
                            mime="application/pdf"
                        )
                        
                    except Exception as e:
                        st.error(f"Error generating PDF: {str(e)}")
                
                # Email PDF functionality
                st.markdown("---")
                st.subheader("📧 Email Job Card")
                
                from email_sender import is_email_configured, send_job_card_email
                
                if is_email_configured():
                    recipient_email = st.text_input(
                        "Recipient Email Address",
                        placeholder="customer@example.com",
                        key=f"email_recipient_{selected_wo}"
                    )
                    
                    if st.button(f"Send Email for W.O. {selected_wo}"):
                        if recipient_email:
                            try:
                                # Generate PDF
                                job_card = JobCard(
                                    wo_number=selected_card['wo_number'],
                                    date=datetime.strptime(selected_card['date'], '%Y-%m-%d').date(),
                                    customer_name=selected_card['customer_name'],
                                    contact_person=selected_card['contact_person'],
                                    contact_no=selected_card['contact_no'],
                                    job_name=selected_card['job_name'],
                                    final_qty=selected_card['final_qty'],
                                    gsm=selected_card['gsm'],
                                    paper_type=selected_card['paper_type'],
                                    paper_size=selected_card['paper_size'],
                                    final_cut_size=selected_card['final_cut_size'],
                                    paper_required=selected_card['paper_required'],
                                    westage=selected_card['westage'],
                                    no_of_colours=selected_card['no_of_colours'],
                                    impression=selected_card['impression'],
                                    sample_given=selected_card['sample_given'],
                                    date_of_delivery=datetime.strptime(selected_card['date_of_delivery'], '%Y-%m-%d').date(),
                                    punch=selected_card['punch'],
                                    punching=selected_card['punching'],
                                    positive_tracing=selected_card['positive_tracing'],
                                    plate=selected_card['plate'],
                                    lamination=selected_card['lamination'],
                                    binding=selected_card['binding'],
                                    gripper_palti=selected_card['gripper_palti'],
                                    side_palti=selected_card['side_palti'],
                                    single_side=selected_card['single_side'],
                                    front_back=selected_card['front_back'],
                                    remarks=selected_card['remarks'],
                                    job_details=selected_card['job_details']
                                )
                                
                                pdf_content = generate_pdf(job_card)
                                
                                # Send email
                                success, message = send_job_card_email(
                                    recipient_email=recipient_email,
                                    wo_number=str(selected_wo),
                                    customer_name=selected_card['customer_name'],
                                    pdf_content=pdf_content
                                )
                                
                                if success:
                                    st.success(message)
                                else:
                                    st.error(message)
                                    
                            except Exception as e:
                                st.error(f"Error sending email: {str(e)}")
                        else:
                            st.error("Please enter a valid email address")
                else:
                    st.info("📧 Email functionality requires SMTP configuration. Please set SMTP_SERVER, SMTP_USERNAME, and SMTP_PASSWORD in your secrets.")
        else:
            st.info("No job cards found. Create your first job card!")
            
    except Exception as e:
        st.error(f"Error loading job cards: {str(e)}")

elif page == "Edit Job Card":
    st.header("Edit Job Card")
    
    try:
        job_cards = get_all_job_cards()
        
        if job_cards:
            # Select job card to edit
            selected_wo = st.selectbox(
                "Select W.O. Number to edit",
                options=[card['wo_number'] for card in job_cards],
                format_func=lambda x: f"W.O. {x}"
            )
            
            if selected_wo:
                selected_card = next(card for card in job_cards if card['wo_number'] == selected_wo)
                
                st.info(f"Editing Job Card W.O. {selected_wo}")
                
                # Initialize session state for editing
                if 'edit_job_details' not in st.session_state or st.session_state.get('current_edit_wo') != selected_wo:
                    st.session_state.edit_job_details = selected_card['job_details'].copy()
                    st.session_state.current_edit_wo = selected_wo
                
                # Create two columns for the form
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("Basic Information")
                    
                    wo_number = st.text_input("W.O. No.", value=str(selected_wo), disabled=True)
                    
                    job_date = st.date_input("Date", value=datetime.strptime(selected_card['date'], '%Y-%m-%d').date())
                    
                    customer_name = st.text_input("Name*", value=selected_card['customer_name'])
                    contact_person = st.text_input("Contact Person", value=selected_card['contact_person'] or "")
                    contact_no = st.text_input("Contact No.", value=selected_card['contact_no'] or "")
                    
                    job_name = st.text_input("Job Name / File Name*", value=selected_card['job_name'])
                    
                with col2:
                    st.subheader("Paper & Job Specifications")
                    
                    col2a, col2b = st.columns(2)
                    with col2a:
                        final_qty = st.number_input("Final Qty.", min_value=0, value=selected_card['final_qty'])
                        paper_size = st.text_input("Paper Size", value=selected_card['paper_size'] or "")
                        paper_required = st.number_input("Paper Required", min_value=0, value=selected_card['paper_required'])
                        no_of_colours = st.number_input("No. of Colours", min_value=0, value=selected_card['no_of_colours'])
                        
                    with col2b:
                        gsm = st.text_input("GSM", value=selected_card['gsm'] or "")
                        paper_type = st.text_input("Paper Type", value=selected_card['paper_type'] or "")
                        final_cut_size = st.text_input("Final Cut Size", value=selected_card['final_cut_size'] or "")
                        westage = st.text_input("Westage", value=selected_card['westage'] or "")
                        impression = st.text_input("Impression", value=selected_card['impression'] or "")
                    
                    sample_given = st.selectbox("Sample Given", ["Not Given", "Given"], 
                                               index=0 if selected_card['sample_given'] == "Not Given" else 1)
                    date_of_delivery = st.date_input("Date of Delivery", 
                                                    value=datetime.strptime(selected_card['date_of_delivery'], '%Y-%m-%d').date())
                
                # Processing options
                st.subheader("Processing Options")
                col3, col4, col5, col6 = st.columns(4)
                
                with col3:
                    punch = st.checkbox("Punch", value=selected_card['punch'])
                    punching = st.checkbox("Punching", value=selected_card['punching'])
                    
                with col4:
                    positive_tracing = st.checkbox("Positive / Tracing", value=selected_card['positive_tracing'])
                    plate = st.text_input("Plate", value=selected_card['plate'] or "")
                    
                with col5:
                    lamination = st.checkbox("Lamination", value=selected_card['lamination'])
                    binding = st.text_input("Binding", value=selected_card['binding'] or "")
                    
                with col6:
                    st.write("**Imposition:**")
                    gripper_palti = st.checkbox("Gripper Palti", value=selected_card['gripper_palti'])
                    side_palti = st.checkbox("Side Palti", value=selected_card['side_palti'])
                    single_side = st.checkbox("Single Side", value=selected_card['single_side'])
                    front_back = st.checkbox("Front Back", value=selected_card['front_back'])
                
                # Remarks
                remarks = st.text_area("Remarks", value=selected_card['remarks'] or "")
                
                # Job Details Table
                st.subheader("Job Details")
                
                # Add new job detail
                with st.expander("Add Job Detail", expanded=False):
                    col_detail1, col_detail2, col_detail3, col_detail4 = st.columns(4)
                    
                    with col_detail1:
                        detail_description = st.text_input("Job Description", key="edit_new_detail_desc")
                    with col_detail2:
                        detail_qty = st.number_input("Quantity", min_value=0, value=0, key="edit_new_detail_qty")
                    with col_detail3:
                        detail_rate = st.number_input("Rate", min_value=0.0, value=0.0, step=0.01, key="edit_new_detail_rate")
                    with col_detail4:
                        if st.button("Add Detail", key="edit_add_detail"):
                            if detail_description and detail_qty > 0 and detail_rate > 0:
                                payment = detail_qty * detail_rate
                                st.session_state.edit_job_details.append({
                                    'description': detail_description,
                                    'qty': detail_qty,
                                    'rate': detail_rate,
                                    'payment': payment
                                })
                                st.rerun()
                            else:
                                st.error("Please fill all fields with valid values")
                
                # Display job details table
                if st.session_state.edit_job_details:
                    df = pd.DataFrame(st.session_state.edit_job_details)
                    
                    df_display = df.copy()
                    df_display.index = range(1, len(df_display) + 1)
                    df_display.columns = ['Job Description', 'Qty', 'Rate', 'Payment']
                    
                    st.dataframe(df_display, use_container_width=True)
                    
                    total_payment = sum([detail['payment'] for detail in st.session_state.edit_job_details])
                    st.metric("Total Payment", f"₹ {total_payment:.2f}")
                    
                    if len(st.session_state.edit_job_details) > 0:
                        detail_to_remove = st.selectbox(
                            "Select detail to remove",
                            options=range(len(st.session_state.edit_job_details)),
                            format_func=lambda x: f"{x+1}. {st.session_state.edit_job_details[x]['description']}",
                            key="edit_remove_select"
                        )
                        if st.button("Remove Selected Detail", key="edit_remove_detail"):
                            st.session_state.edit_job_details.pop(detail_to_remove)
                            st.rerun()
                
                # Form submission
                st.markdown("---")
                col_submit1, col_submit2 = st.columns(2)
                
                with col_submit1:
                    if st.button("Update Job Card", type="primary"):
                        if not customer_name or not job_name:
                            st.error("Please fill all required fields (marked with *)")
                        else:
                            try:
                                from database import update_job_card
                                
                                job_card = JobCard(
                                    wo_number=wo_number,
                                    date=job_date,
                                    customer_name=customer_name,
                                    contact_person=contact_person,
                                    contact_no=contact_no,
                                    job_name=job_name,
                                    final_qty=final_qty,
                                    gsm=gsm,
                                    paper_type=paper_type,
                                    paper_size=paper_size,
                                    final_cut_size=final_cut_size,
                                    paper_required=paper_required,
                                    westage=westage,
                                    no_of_colours=no_of_colours,
                                    impression=impression,
                                    sample_given=sample_given,
                                    date_of_delivery=date_of_delivery,
                                    punch=punch,
                                    punching=punching,
                                    positive_tracing=positive_tracing,
                                    plate=plate,
                                    lamination=lamination,
                                    binding=binding,
                                    gripper_palti=gripper_palti,
                                    side_palti=side_palti,
                                    single_side=single_side,
                                    front_back=front_back,
                                    remarks=remarks,
                                    job_details=st.session_state.edit_job_details
                                )
                                
                                if update_job_card(job_card):
                                    st.success(f"Job Card {wo_number} updated successfully!")
                                    if 'edit_job_details' in st.session_state:
                                        del st.session_state.edit_job_details
                                    if 'current_edit_wo' in st.session_state:
                                        del st.session_state.current_edit_wo
                                    st.rerun()
                                else:
                                    st.error("Failed to update job card")
                                    
                            except Exception as e:
                                st.error(f"Error updating job card: {str(e)}")
                
                with col_submit2:
                    if st.button("Cancel"):
                        if 'edit_job_details' in st.session_state:
                            del st.session_state.edit_job_details
                        if 'current_edit_wo' in st.session_state:
                            del st.session_state.current_edit_wo
                        st.rerun()
        else:
            st.info("No job cards available to edit. Create your first job card!")
            
    except Exception as e:
        st.error(f"Error loading job cards: {str(e)}")

elif page == "Dashboard":
    st.header("📊 Dashboard")
    
    try:
        from utils import generate_report_summary
        job_cards = get_all_job_cards()
        
        if job_cards:
            # Generate summary statistics
            summary = generate_report_summary(job_cards)
            
            # Display key metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Jobs", summary['total_jobs'])
            
            with col2:
                st.metric("Total Revenue", f"₹ {summary['total_revenue']:,.2f}")
            
            with col3:
                st.metric("Avg Job Value", f"₹ {summary['avg_job_value']:,.2f}")
            
            with col4:
                st.metric("Total Customers", summary['total_customers'])
            
            st.markdown("---")
            
            # Recent jobs
            st.subheader("Recent Job Cards")
            recent_jobs = job_cards[:10]
            
            recent_data = []
            for card in recent_jobs:
                total_payment = sum([detail['payment'] for detail in card['job_details']]) if card['job_details'] else 0
                recent_data.append({
                    'W.O. No.': card['wo_number'],
                    'Date': card['date'],
                    'Customer': card['customer_name'],
                    'Job Name': card['job_name'],
                    'Payment': f"₹ {total_payment:.2f}",
                    'Delivery': card['date_of_delivery']
                })
            
            recent_df = pd.DataFrame(recent_data)
            st.dataframe(recent_df, use_container_width=True)
            
            # Revenue by customer
            st.markdown("---")
            st.subheader("Top Customers by Revenue")
            
            customer_revenue = {}
            for card in job_cards:
                customer = card['customer_name']
                total = sum([detail['payment'] for detail in card['job_details']]) if card['job_details'] else 0
                if customer in customer_revenue:
                    customer_revenue[customer] += total
                else:
                    customer_revenue[customer] = total
            
            top_customers = sorted(customer_revenue.items(), key=lambda x: x[1], reverse=True)[:10]
            
            if top_customers:
                customer_df = pd.DataFrame(top_customers, columns=['Customer', 'Total Revenue'])
                customer_df['Total Revenue'] = customer_df['Total Revenue'].apply(lambda x: f"₹ {x:,.2f}")
                customer_df.index = range(1, len(customer_df) + 1)
                st.dataframe(customer_df, use_container_width=True)
            
            # Bulk PDF Export
            st.markdown("---")
            st.subheader("📄 Bulk PDF Export")
            
            st.write("Select job cards to export as PDFs:")
            
            selected_cards = st.multiselect(
                "Select Job Cards",
                options=[card['wo_number'] for card in job_cards],
                format_func=lambda x: f"W.O. {x} - {next(c['customer_name'] for c in job_cards if c['wo_number'] == x)}"
            )
            
            if selected_cards:
                if st.button("Generate Bulk PDF"):
                    try:
                        import zipfile
                        
                        # Create a BytesIO buffer for the zip file
                        zip_buffer = io.BytesIO()
                        
                        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                            for wo_num in selected_cards:
                                card_dict = next(c for c in job_cards if c['wo_number'] == wo_num)
                                
                                # Convert to JobCard object
                                job_card = JobCard(
                                    wo_number=card_dict['wo_number'],
                                    date=datetime.strptime(card_dict['date'], '%Y-%m-%d').date(),
                                    customer_name=card_dict['customer_name'],
                                    contact_person=card_dict['contact_person'],
                                    contact_no=card_dict['contact_no'],
                                    job_name=card_dict['job_name'],
                                    final_qty=card_dict['final_qty'],
                                    gsm=card_dict['gsm'],
                                    paper_type=card_dict['paper_type'],
                                    paper_size=card_dict['paper_size'],
                                    final_cut_size=card_dict['final_cut_size'],
                                    paper_required=card_dict['paper_required'],
                                    westage=card_dict['westage'],
                                    no_of_colours=card_dict['no_of_colours'],
                                    impression=card_dict['impression'],
                                    sample_given=card_dict['sample_given'],
                                    date_of_delivery=datetime.strptime(card_dict['date_of_delivery'], '%Y-%m-%d').date(),
                                    punch=card_dict['punch'],
                                    punching=card_dict['punching'],
                                    positive_tracing=card_dict['positive_tracing'],
                                    plate=card_dict['plate'],
                                    lamination=card_dict['lamination'],
                                    binding=card_dict['binding'],
                                    gripper_palti=card_dict['gripper_palti'],
                                    side_palti=card_dict['side_palti'],
                                    single_side=card_dict['single_side'],
                                    front_back=card_dict['front_back'],
                                    remarks=card_dict['remarks'],
                                    job_details=card_dict['job_details']
                                )
                                
                                # Generate PDF
                                pdf_content = generate_pdf(job_card)
                                
                                # Add to zip (sanitize filename)
                                safe_wo_num = str(wo_num).replace('/', '-')
                                zip_file.writestr(f"job_card_{safe_wo_num}.pdf", pdf_content)
                        
                        zip_buffer.seek(0)
                        
                        st.download_button(
                            label=f"Download {len(selected_cards)} Job Cards as ZIP",
                            data=zip_buffer.getvalue(),
                            file_name="job_cards_bulk_export.zip",
                            mime="application/zip"
                        )
                        
                        st.success(f"Successfully generated {len(selected_cards)} PDFs!")
                        
                    except Exception as e:
                        st.error(f"Error generating bulk PDFs: {str(e)}")
                
                # Bulk email functionality
                st.markdown("---")
                st.subheader("📧 Email Bulk Export")
                
                from email_sender import is_email_configured, send_bulk_job_cards_email
                
                if is_email_configured():
                    bulk_recipient_email = st.text_input(
                        "Recipient Email Address for Bulk Export",
                        key="bulk_email_recipient"
                    )
                    
                    if st.button("Send Bulk Export via Email"):
                        if bulk_recipient_email:
                            try:
                                # Generate ZIP file
                                zip_buffer = io.BytesIO()
                                
                                with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                                    for wo_num in selected_cards:
                                        card_dict = next(c for c in job_cards if c['wo_number'] == wo_num)
                                        
                                        # Convert to JobCard object
                                        job_card = JobCard(
                                            wo_number=card_dict['wo_number'],
                                            date=datetime.strptime(card_dict['date'], '%Y-%m-%d').date(),
                                            customer_name=card_dict['customer_name'],
                                            contact_person=card_dict['contact_person'],
                                            contact_no=card_dict['contact_no'],
                                            job_name=card_dict['job_name'],
                                            final_qty=card_dict['final_qty'],
                                            gsm=card_dict['gsm'],
                                            paper_type=card_dict['paper_type'],
                                            paper_size=card_dict['paper_size'],
                                            final_cut_size=card_dict['final_cut_size'],
                                            paper_required=card_dict['paper_required'],
                                            westage=card_dict['westage'],
                                            no_of_colours=card_dict['no_of_colours'],
                                            impression=card_dict['impression'],
                                            sample_given=card_dict['sample_given'],
                                            date_of_delivery=datetime.strptime(card_dict['date_of_delivery'], '%Y-%m-%d').date(),
                                            punch=card_dict['punch'],
                                            punching=card_dict['punching'],
                                            positive_tracing=card_dict['positive_tracing'],
                                            plate=card_dict['plate'],
                                            lamination=card_dict['lamination'],
                                            binding=card_dict['binding'],
                                            gripper_palti=card_dict['gripper_palti'],
                                            side_palti=card_dict['side_palti'],
                                            single_side=card_dict['single_side'],
                                            front_back=card_dict['front_back'],
                                            remarks=card_dict['remarks'],
                                            job_details=card_dict['job_details']
                                        )
                                        
                                        # Generate PDF
                                        pdf_content = generate_pdf(job_card)
                                        
                                        # Add to zip (sanitize filename)
                                        safe_wo_num = str(wo_num).replace('/', '-')
                                        zip_file.writestr(f"job_card_{safe_wo_num}.pdf", pdf_content)
                                
                                zip_buffer.seek(0)
                                
                                # Send email
                                success, message = send_bulk_job_cards_email(
                                    recipient_email=bulk_recipient_email,
                                    zip_content=zip_buffer.getvalue(),
                                    wo_numbers=[str(wo) for wo in selected_cards]
                                )
                                
                                if success:
                                    st.success(message)
                                else:
                                    st.error(message)
                                    
                            except Exception as e:
                                st.error(f"Error sending bulk email: {str(e)}")
                        else:
                            st.error("Please enter a valid email address")
                else:
                    st.info("📧 Email functionality requires SMTP configuration. Please set SMTP_SERVER, SMTP_USERNAME, and SMTP_PASSWORD in your secrets.")
        else:
            st.info("No job cards available. Create your first job card to see dashboard statistics!")
            
    except Exception as e:
        st.error(f"Error loading dashboard: {str(e)}")

elif page == "Search Job Cards":
    st.header("Search Job Cards")
    
    # Search options
    search_type = st.selectbox("Search by", ["W.O. Number", "Customer Name", "Job Name", "Date Range"])
    
    if search_type == "W.O. Number":
        wo_search = st.text_input("Enter W.O. Number", placeholder="e.g., 2025/Sep/1")
        if st.button("Search") and wo_search:
            try:
                job_card = get_job_card_by_wo(wo_search)
                if job_card:
                    st.success(f"Found Job Card W.O. {wo_search}")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Customer:** {job_card['customer_name']}")
                        st.write(f"**Job Name:** {job_card['job_name']}")
                        st.write(f"**Date:** {job_card['date']}")
                    
                    with col2:
                        st.write(f"**Contact Person:** {job_card['contact_person']}")
                        st.write(f"**Contact No.:** {job_card['contact_no']}")
                        st.write(f"**Delivery Date:** {job_card['date_of_delivery']}")
                    
                    if job_card['job_details']:
                        st.subheader("Job Details")
                        job_details_df = pd.DataFrame(job_card['job_details'])
                        job_details_df.columns = ['Description', 'Qty', 'Rate', 'Payment']
                        st.dataframe(job_details_df, use_container_width=True)
                        
                        total = sum([detail['payment'] for detail in job_card['job_details']])
                        st.metric("Total Payment", f"₹ {total:.2f}")
                else:
                    st.warning(f"No job card found with W.O. Number {wo_search}")
            except Exception as e:
                st.error(f"Error searching: {str(e)}")
    
    elif search_type == "Customer Name":
        customer_search = st.text_input("Enter Customer Name")
        if st.button("Search") and customer_search:
            try:
                job_cards = get_all_job_cards()
                filtered_cards = [card for card in job_cards if customer_search.lower() in card['customer_name'].lower()]
                
                if filtered_cards:
                    st.success(f"Found {len(filtered_cards)} job card(s) for customer: {customer_search}")
                    
                    summary_data = []
                    for card in filtered_cards:
                        total_payment = sum([detail['payment'] for detail in card['job_details']]) if card['job_details'] else 0
                        summary_data.append({
                            'W.O. No.': card['wo_number'],
                            'Date': card['date'],
                            'Job Name': card['job_name'],
                            'Total Payment': f"₹ {total_payment:.2f}",
                        })
                    
                    df = pd.DataFrame(summary_data)
                    st.dataframe(df, use_container_width=True)
                else:
                    st.warning(f"No job cards found for customer: {customer_search}")
            except Exception as e:
                st.error(f"Error searching: {str(e)}")
    
    elif search_type == "Job Name":
        job_search = st.text_input("Enter Job Name")
        if st.button("Search") and job_search:
            try:
                job_cards = get_all_job_cards()
                filtered_cards = [card for card in job_cards if job_search.lower() in card['job_name'].lower()]
                
                if filtered_cards:
                    st.success(f"Found {len(filtered_cards)} job card(s) with job name containing: {job_search}")
                    
                    summary_data = []
                    for card in filtered_cards:
                        total_payment = sum([detail['payment'] for detail in card['job_details']]) if card['job_details'] else 0
                        summary_data.append({
                            'W.O. No.': card['wo_number'],
                            'Customer': card['customer_name'],
                            'Date': card['date'],
                            'Total Payment': f"₹ {total_payment:.2f}",
                        })
                    
                    df = pd.DataFrame(summary_data)
                    st.dataframe(df, use_container_width=True)
                else:
                    st.warning(f"No job cards found with job name containing: {job_search}")
            except Exception as e:
                st.error(f"Error searching: {str(e)}")
    
    elif search_type == "Date Range":
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start Date")
        with col2:
            end_date = st.date_input("End Date")
        
        if st.button("Search"):
            try:
                job_cards = get_all_job_cards()
                filtered_cards = []
                
                for card in job_cards:
                    card_date = datetime.strptime(card['date'], '%Y-%m-%d').date()
                    if start_date <= card_date <= end_date:
                        filtered_cards.append(card)
                
                if filtered_cards:
                    st.success(f"Found {len(filtered_cards)} job card(s) between {start_date} and {end_date}")
                    
                    summary_data = []
                    for card in filtered_cards:
                        total_payment = sum([detail['payment'] for detail in card['job_details']]) if card['job_details'] else 0
                        summary_data.append({
                            'W.O. No.': card['wo_number'],
                            'Customer': card['customer_name'],
                            'Job Name': card['job_name'],
                            'Date': card['date'],
                            'Total Payment': f"₹ {total_payment:.2f}",
                        })
                    
                    df = pd.DataFrame(summary_data)
                    st.dataframe(df, use_container_width=True)
                else:
                    st.warning(f"No job cards found between {start_date} and {end_date}")
            except Exception as e:
                st.error(f"Error searching: {str(e)}")

# Footer
st.markdown("---")
st.markdown("© 2025 Kashica Job Card Management System")
