from app.forms import LoginForm, RegistrationForm, DoctorForm, DepartmentForm, AppointmentForm, TreatmentForm, SearchForm, AvailabilityForm
from flask import render_template, flash, redirect, url_for, request
from app import app, db
from app.models import User, Doctor, Patient, Appointment, Department, Treatment
from flask_login import current_user, login_user, logout_user, login_required
from werkzeug.urls import url_parse
from datetime import datetime, timedelta

@app.route('/')
@app.route('/index')
def index():
    doctors = Doctor.query.limit(3).all()
    return render_template('index.html', title='Home', doctors=doctors)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password')
            return redirect(url_for('login'))
        login_user(user, remember=form.remember_me.data)
        next_page = request.args.get('next')
        if not next_page or url_parse(next_page).netloc != '':
            next_page = url_for('index')
        return redirect(next_page)
    return render_template('login.html', title='Sign In', form=form)

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data, role='patient')
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        patient = Patient(user_id=user.id, name=user.username)
        db.session.add(patient)
        db.session.commit()
        flash('Congratulations, you are now a registered user!')
        return redirect(url_for('login'))
    return render_template('register.html', title='Register', form=form)

@app.route('/admin/dashboard', methods=['GET', 'POST'])
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))
    
    form = SearchForm()
    if form.validate_on_submit():
        return redirect(url_for('search', search_query=form.search_query.data, search_type=form.search_type.data))

    doctors = Doctor.query.count()
    patients = Patient.query.count()
    appointments = Appointment.query.count()
    return render_template('admin_dashboard.html', title='Admin Dashboard', doctors=doctors, patients=patients, appointments=appointments, form=form)

@app.route('/admin/add_department', methods=['GET', 'POST'])
@login_required
def add_department():
    if current_user.role != 'admin':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))
    form = DepartmentForm()
    if form.validate_on_submit():
        department = Department(name=form.name.data, description=form.description.data)
        db.session.add(department)
        db.session.commit()
        flash('Department added successfully.')
        return redirect(url_for('admin_dashboard'))
    return render_template('add_department.html', title='Add Department', form=form)

@app.route('/admin/add_doctor', methods=['GET', 'POST'])
@login_required
def add_doctor():
    if current_user.role != 'admin':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))
    form = DoctorForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data, role='doctor')
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        doctor = Doctor(user_id=user.id, name=form.name.data, specialization_id=form.specialization.data, availability=form.availability.data)
        db.session.add(doctor)
        db.session.commit()
        flash('Doctor added successfully.')
        return redirect(url_for('admin_dashboard'))
    return render_template('add_doctor.html', title='Add Doctor', form=form)

@app.route('/admin/doctors')
@login_required
def doctors():
    if current_user.role != 'admin':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))
    doctors = Doctor.query.all()
    return render_template('doctors.html', title='Doctors', doctors=doctors)

@app.route('/admin/edit_doctor/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_doctor(id):
    if current_user.role != 'admin':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))
    doctor = Doctor.query.get_or_404(id)
    form = DoctorForm(obj=doctor)
    if form.validate_on_submit():
        doctor.name = form.name.data
        doctor.specialization_id = form.specialization.data
        doctor.availability = form.availability.data
        db.session.commit()
        flash('Doctor updated successfully.')
        return redirect(url_for('doctors'))
    return render_template('edit_doctor.html', title='Edit Doctor', form=form)

@app.route('/admin/delete_doctor/<int:id>', methods=['POST'])
@login_required
def delete_doctor(id):
    if current_user.role != 'admin':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))
    doctor = Doctor.query.get_or_404(id)
    user = User.query.get(doctor.user_id)
    db.session.delete(doctor)
    db.session.delete(user)
    db.session.commit()
    flash('Doctor deleted successfully.')
    return redirect(url_for('doctors'))

@app.route('/patient/dashboard')
@login_required
def patient_dashboard():
    if current_user.role != 'patient':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))
    
    departments = Department.query.all()
    doctors = Doctor.query.all()
    
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    
    upcoming_appointments = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.date >= datetime.utcnow().date()
    ).order_by(Appointment.date, Appointment.time).all()
    
    past_appointments = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.date < datetime.utcnow().date()
    ).order_by(Appointment.date.desc(), Appointment.time.desc()).all()
    
    return render_template('patient_dashboard.html', 
                           title='Patient Dashboard', 
                           departments=departments, 
                           doctors=doctors,
                           upcoming_appointments=upcoming_appointments,
                           past_appointments=past_appointments)

@app.route('/patient/book_appointment/<int:doctor_id>', methods=['GET', 'POST'])
@login_required
def book_appointment(doctor_id):
    if current_user.role != 'patient':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))
    
    doctor = Doctor.query.get_or_404(doctor_id)
    form = AppointmentForm(doctor_id=doctor_id)
    
    if form.validate_on_submit():
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        appointment = Appointment(
            patient_id=patient.id,
            doctor_id=doctor.id,
            date=form.date.data,
            time=form.time.data
        )
        db.session.add(appointment)
        db.session.commit()
        flash('Appointment booked successfully.')
        return redirect(url_for('patient_dashboard'))
        
    return render_template('book_appointment.html', title='Book Appointment', form=form, doctor=doctor)

@app.route('/patient/cancel_appointment/<int:appointment_id>', methods=['POST'])
@login_required
def cancel_appointment(appointment_id):
    if current_user.role != 'patient':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))
    
    appointment = Appointment.query.get_or_404(appointment_id)
    if appointment.patient.user_id != current_user.id:
        flash('You are not authorized to cancel this appointment.')
        return redirect(url_for('patient_dashboard'))
    
    appointment.status = 'Cancelled'
    db.session.commit()
    flash('Appointment cancelled successfully.')
    return redirect(url_for('patient_dashboard'))

@app.route('/doctor/dashboard', methods=['GET', 'POST'])
@login_required
def doctor_dashboard():
    if current_user.role != 'doctor':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))
    
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()

    if not doctor:
        flash('Doctor profile not found. Please contact admin.')
        return redirect(url_for('index'))

    form = AvailabilityForm()
    
    today = datetime.utcnow().date()
    days_choices = [((today + timedelta(days=i)).strftime('%Y-%m-%d'), (today + timedelta(days=i)).strftime('%A, %b %d')) for i in range(7)]
    form.days.choices = days_choices

    if form.validate_on_submit():
        doctor.available_days = ','.join(form.days.data)
        db.session.commit()
        flash('Your availability has been updated.')
        return redirect(url_for('doctor_dashboard'))
    
    if doctor.available_days:
        form.days.data = doctor.available_days.split(',')
    else:
        form.days.data = []

    upcoming_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.date >= datetime.utcnow().date(),
        Appointment.status == 'Booked'
    ).order_by(Appointment.date, Appointment.time).all()
    
    patient_ids = {apt.patient_id for apt in doctor.appointments}
    patients = Patient.query.filter(Patient.id.in_(patient_ids)).all()
    
    return render_template('doctor_dashboard.html', 
                           title='Doctor Dashboard', 
                           upcoming_appointments=upcoming_appointments,
                           patients=patients,
                           form=form,
                           doctor=doctor)

@app.route('/doctor/complete_appointment/<int:appointment_id>', methods=['GET', 'POST'])
@login_required
def complete_appointment(appointment_id):
    if current_user.role != 'doctor':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))
    
    appointment = Appointment.query.get_or_404(appointment_id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()

    if appointment.doctor_id != doctor.id:
        flash('You are not authorized to complete this appointment.')
        return redirect(url_for('doctor_dashboard'))

    form = TreatmentForm()
    if form.validate_on_submit():
        treatment = Treatment(
            appointment_id=appointment.id,
            diagnosis=form.diagnosis.data,
            prescription=form.prescription.data,
            notes=form.notes.data
        )
        db.session.add(treatment)
        appointment.status = 'Completed'
        db.session.commit()
        flash('Appointment marked as complete.')
        return redirect(url_for('doctor_dashboard'))

    return render_template('add_treatment.html', title='Add Treatment', form=form, appointment=appointment)

@app.route('/doctor/cancel_appointment/<int:appointment_id>', methods=['POST'])
@login_required
def doctor_cancel_appointment(appointment_id):
    if current_user.role != 'doctor':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))
    
    appointment = Appointment.query.get_or_404(appointment_id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()

    if appointment.doctor_id != doctor.id:
        flash('You are not authorized to cancel this appointment.')
        return redirect(url_for('doctor_dashboard'))
    
    appointment.status = 'Cancelled'
    db.session.commit()
    flash('Appointment cancelled successfully.')
    return redirect(url_for('doctor_dashboard'))

@app.route('/doctor/patient_history/<int:patient_id>')
@login_required
def patient_history(patient_id):
    if current_user.role != 'doctor':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))

    patient = Patient.query.get_or_404(patient_id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()

    # Ensure the doctor is authorized to see the patient's history
    appointments = Appointment.query.filter_by(patient_id=patient.id, doctor_id=doctor.id).all()
    if not appointments:
        flash('You are not authorized to view this patient\'s history.')
        return redirect(url_for('doctor_dashboard'))

    return render_template('patient_history.html', title='Patient History', patient=patient, appointments=appointments)

@app.route('/admin/appointments')
@login_required
def admin_appointments():
    if current_user.role != 'admin':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))
    
    appointments = Appointment.query.order_by(Appointment.date.desc(), Appointment.time.desc()).all()
    return render_template('appointments.html', title='All Appointments', appointments=appointments)

@app.route('/admin/cancel_appointment/<int:appointment_id>', methods=['POST'])
@login_required
def admin_cancel_appointment(appointment_id):
    if current_user.role != 'admin':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))
    
    appointment = Appointment.query.get_or_404(appointment_id)
    appointment.status = 'Cancelled'
    db.session.commit()
    flash('Appointment cancelled successfully.')
    return redirect(url_for('admin_appointments'))

@app.route('/search')
@login_required
def search():
    search_query = request.args.get('search_query', '')
    search_type = request.args.get('search_type', 'doctor')
    results = []
    
    if search_type == 'doctor':
        results = Doctor.query.filter(Doctor.name.ilike(f'%{search_query}%')).all()
    elif search_type == 'patient':
        results = Patient.query.filter(Patient.name.ilike(f'%{search_query}%')).all()
    
    return render_template('search_results.html', 
                           title='Search Results', 
                           results=results, 
                           search_query=search_query,
                           search_type=search_type)

@app.route('/admin/patients')
@login_required
def admin_patients():
    if current_user.role != 'admin':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))
    
    patients = Patient.query.all()
    return render_template('admin_patients.html', title='All Patients', patients=patients)

@app.route('/admin/delete_patient/<int:patient_id>', methods=['POST'])
@login_required
def admin_delete_patient(patient_id):
    if current_user.role != 'admin':
        flash('You are not authorized to access this page.')
        return redirect(url_for('index'))
    
    patient = Patient.query.get_or_404(patient_id)
    user = User.query.get(patient.user_id)

    # Delete related appointments and treatments first
    Appointment.query.filter_by(patient_id=patient.id).delete()
    
    db.session.delete(patient)
    db.session.delete(user)
    db.session.commit()
    
    flash('Patient and all related data deleted successfully.')
    return redirect(url_for('admin_patients'))

@app.route('/find_doctor')
def find_doctor():
    doctors = Doctor.query.all()
    return render_template('find_doctor.html', title='Find a Doctor', doctors=doctors)

@app.route('/services')
def services():
    departments = Department.query.all()
    return render_template('services.html', title='Services', departments=departments)

@app.route('/about')
def about():
    return render_template('about.html', title='About Us')

@app.route('/contact')
def contact():
    return render_template('contact.html', title='Contact Us')

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Doctor': Doctor, 'Patient': Patient, 'Appointment': Appointment, 'Department': Department}
