from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectField, TextAreaField, DateField, TimeField, SelectMultipleField, HiddenField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError
from app.models import User, Department

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    password2 = PasswordField(
        'Repeat Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError('Please use a different username.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user is not None:
            raise ValidationError('Please use a different email address.')

class DepartmentForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    description = TextAreaField('Description')
    submit = SubmitField('Add Department')

class DoctorForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    username = StringField('Username', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    specialization = SelectField('Specialization', coerce=int, validators=[DataRequired()])
    availability = StringField('Availability', validators=[DataRequired()])
    submit = SubmitField('Submit')

    def __init__(self, *args, **kwargs):
        super(DoctorForm, self).__init__(*args, **kwargs)
        self.specialization.choices = [(d.id, d.name) for d in Department.query.order_by('name').all()]

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError('Please use a different username.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user is not None:
            raise ValidationError('Please use a different email address.')


class AppointmentForm(FlaskForm):
    doctor_id = HiddenField('Doctor ID')
    date = DateField('Date', validators=[DataRequired()], format='%Y-%m-%d')
    time = TimeField('Time', validators=[DataRequired()], format='%H:%M')
    submit = SubmitField('Book Appointment')

    def __init__(self, doctor_id, *args, **kwargs):
        super(AppointmentForm, self).__init__(*args, **kwargs)
        self.doctor_id = doctor_id

    def validate_time(self, time):
        from app.models import Appointment
        appointment = Appointment.query.filter_by(
            doctor_id=self.doctor_id,
            date=self.date.data,
            time=self.time.data).first()
        if appointment:
            raise ValidationError('This time slot is already booked. Please choose a different time.')


class TreatmentForm(FlaskForm):
    diagnosis = TextAreaField('Diagnosis', validators=[DataRequired()])
    prescription = TextAreaField('Prescription', validators=[DataRequired()])
    notes = TextAreaField('Notes')
    submit = SubmitField('Submit Treatment')

class SearchForm(FlaskForm):
    search_query = StringField('Search Query', validators=[DataRequired()])
    search_type = SelectField('Search Type', choices=[('patient', 'Patient'), ('doctor', 'Doctor')], validators=[DataRequired()])
    submit = SubmitField('Search')

class AvailabilityForm(FlaskForm):
    days = SelectMultipleField('Available Days (Next 7 Days)', choices=[], coerce=str, validators=[DataRequired()])
    submit = SubmitField('Update Availability')
