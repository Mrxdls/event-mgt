from flask_sqlalchemy import SQLAlchemy
from flask import Blueprint
from datetime import datetime
from sqlalchemy.dialects.postgresql import UUID
import uuid
from sqlalchemy.dialects.postgresql import NUMRANGE
from sqlalchemy.dialects.postgresql import INT4RANGE
from datetime import datetime
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy import Index
from sqlalchemy.dialects.postgresql import ARRAY


models = Blueprint('models', __name__)
db = SQLAlchemy()  # Initialize SQLAlchemy

class TimeStamp(object):
    created_date = db.Column(db.Date, default=datetime.now)
    created_time = db.Column(db.TIME, default=datetime.now)
    updated_date = db.Column(db.Date, default=datetime.now, onupdate=datetime.now)
    updated_time = db.Column(db.TIME, default=datetime.now, onupdate=datetime.now)

class Modules(db.Model):
    __tablename__ = 'modules'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(100), nullable=False, unique=True)  # Module name
    status = db.Column(db.Boolean, default=True)  # Status of the module (active, inactive)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # Creation timestamp
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Roles(db.Model, TimeStamp):
    __tablename__ = 'roles'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(100), nullable=False, unique=True)
    status = db.Column(db.Boolean, default=True)
    org_id = db.Column(UUID(as_uuid=True), db.ForeignKey('organizations.id'), nullable=True)
    users = db.relationship('User', back_populates='role')

class Permissions(db.Model, TimeStamp):
    __tablename__ = 'permissions'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    role_id = db.Column(UUID(as_uuid=True), db.ForeignKey('roles.id'), nullable=False)
    module_id = db.Column(UUID(as_uuid=True), db.ForeignKey('modules.id'), nullable=False)
    can_create = db.Column(db.Boolean, default=False)
    can_read = db.Column(db.Boolean, default=False)
    can_update = db.Column(db.Boolean, default=False)
    can_delete = db.Column(db.Boolean, default=False)
    status = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    role = db.relationship('Roles', backref=db.backref('permissions', lazy=True))
    module = db.relationship('Modules', backref=db.backref('permissions', lazy=True))

class TokenBlackList(db.Model, TimeStamp):
    __tablename__ = 'blacklist'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    jti = db.Column(db.String(36), nullable=True, index=True)
    token_type = db.Column(db.String, nullable=True) # "access" or "refresh"
    user_identity = db.Column(db.String, nullable=True)
    revoked = db.Column(db.Boolean)
    expires = db.Column(db.DateTime)
    epoch_expires = db.Column(db.Integer)
    client_id = db.Column(db.String)

class Countries(db.Model):
    __tablename__ = 'countries'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(100), nullable=False, unique=True)
    iso_code = db.Column(db.String(10), nullable=False, unique=True)  # ISO country code
    phone_code = db.Column(db.String(10), nullable=True)
    currency = db.Column(db.String(10), nullable=True)
    status = db.Column(db.Boolean, default=True)  # Active or inactive country

class Organizations(db.Model, TimeStamp):
    __tablename__ = 'organizations'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(100), nullable=False)
    website = db.Column(db.String(100), nullable=True, unique=True)
    email = db.Column(db.String(100), nullable=True, unique=True)
    phone = db.Column(db.String(15), nullable=True, unique=True)
    country_id = db.Column(db.String(10), nullable=True)
    is_verified = db.Column(db.Boolean, default=False)
    status = db.Column(db.Boolean, default=True)

    audit_logs = db.relationship('OrgAuditLog', backref='organization', lazy=True)
    users = db.relationship('User', backref='organization', lazy=True)
    events = db.relationship('Event', backref='organization', lazy=True)
    
class OrgAuditLog(db.Model, TimeStamp):
    __tablename__ = 'org_audit_logs'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    org_id = db.Column(UUID(as_uuid=True), db.ForeignKey('organizations.id'), nullable=False)
    action = db.Column(db.String(50), nullable=False)  # e.g., 'created', 'updated', 'deleted'
    performed_by = db.Column(UUID(as_uuid=True), db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=True)  # Name of the organization    
    details = db.Column(db.Text, nullable=True)  # Additional details about the action
    org = db.relationship('Organizations', backref=db.backref('audit_logs', lazy=True))
    user = db.relationship('User', backref=db.backref('org_audit_logs', lazy=True))

class User(db.Model, TimeStamp):
    __tablename__ = 'users'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(80), unique=True, nullable=False)
    dob = db.Column(db.Date, nullable=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)  # Hashed password
    status = db.Column(db.Boolean, default=True)  # Active or inactive user
    
    event_attendances = db.relationship('EventAtendee', back_populates='recipient')

class user_role_org_association(db.Model):
    __tablename__ = 'user_role_org_association'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = db.Column(UUID(as_uuid=True), db.ForeignKey('users.id'), nullable=False)
    role_id = db.Column(UUID(as_uuid=True), db.ForeignKey('roles.id'), nullable=False)
    org_id = db.Column(UUID(as_uuid=True), db.ForeignKey('organizations.id'), nullable=False)
    
    user = db.relationship('User', back_populates='role')
    role = db.relationship('Roles', back_populates='users')
    org = db.relationship('Organizations', back_populates='users')
    
class Event(db.Model, TimeStamp):
    __tablename__ = 'events'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(200), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    
    org_id = db.Column(UUID(as_uuid=True), db.ForeignKey('organizations.id'), nullable=True)
    created_by = db.Column(UUID(as_uuid=True), db.ForeignKey('users.id'), nullable=False)
    org = db.relationship('Organizations', backref=db.backref('events', lazy=True))
    created_by_user = db.relationship('User', backref=db.backref('events', lazy=True))
    
class EventAudit(db.Model, TimeStamp):
    __tablename__ = 'event_audit_logs'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = db.Column(UUID(as_uuid=True), db.ForeignKey('events.id'), nullable=False)
    action = db.Column(db.String(50), nullable=False)  # e.g., 'created', 'updated', 'deleted'
    performed_by = db.Column(UUID(as_uuid=True), db.ForeignKey('users.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    details = db.Column(db.Text, nullable=True)  # Additional details about the action
    
    event = db.relationship('Event', backref=db.backref('audit_logs', lazy=True))
    user = db.relationship('User', backref=db.backref('event_audit_logs', lazy=True))
    
class EventAtendee(db.Model, TimeStamp):
    __tablename__ = 'event_attendees'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = db.Column(UUID(as_uuid=True), db.ForeignKey('events.id'), nullable=False)
    recipient_id = db.Column(UUID(as_uuid=True), db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(50), nullable=False, default='invited')  # e.g., 'invited', 'confirmed', 'declined'
    type_of_attendee = db.Column(db.String(50), nullable=False)  # e.g., 'guest', 'speaker'
    event = db.relationship('Event', backref=db.backref('attendees', lazy=True))
    recipient = db.relationship('User', back_populates='event_attendances')

class Signatories(db.Model, TimeStamp):
    __tablename__ = 'signatories'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    org_id = db.Column(UUID(as_uuid=True), db.ForeignKey('organizations.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False, unique=True)  # Name of the signatory
    email = db.Column(db.String(100), nullable=False, unique=False)  # Email of the signatory
    phone = db.Column(db.String(50), nullable=True)  # Phone number of the signatory
    is_verified = db.Column(db.Boolean, default=False) 
    salutation = db.Column(db.String(50), nullable=True)  # e.g., Mr., Ms., Dr.
    honorific = db.Column(db.String(50), nullable=True)  # e.g., Sir, Madam
    designation = db.Column(db.String(100), nullable=True)  # e.g., CEO, Manager
    precedence = db.Column(db.Integer, nullable=False, unique=True)  # Unique precedence for ordering
    status = db.Column(db.Boolean, default=True)  # Active or inactive signatory
    
class OrganizingCommittee(db.Model, TimeStamp):
    __tablename__ = 'organizing_committees'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = db.Column(UUID(as_uuid=True), db.ForeignKey('events.id'), nullable=False)
    user_id = db.Column(UUID(as_uuid=True), db.ForeignKey('users.id'), nullable=False)
    role = db.Column(db.String(100), nullable=False)  # Role in the organizing committee
    status = db.Column(db.Boolean, default=True)  # Active or inactive committee member
    
    event = db.relationship('Event', backref=db.backref('organizing_committee', lazy=True))
    user = db.relationship('User', backref=db.backref('organizing_committee', lazy=True))
    

class EventSignatoryAssociation(db.Model, TimeStamp):
    __tablename__ = 'event_signatory_associations'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = db.Column(UUID(as_uuid=True), db.ForeignKey('events.id'), nullable=False)
    signatory_id = db.Column(UUID(as_uuid=True), db.ForeignKey('signatories.id'), nullable=False)
    is_accepted = db.Column(db.Boolean, default=False)  # Whether the signatory has accepted to sign
    
    event = db.relationship('Event', backref=db.backref('signatory_associations', lazy=True))
    signatory = db.relationship('Signatories', backref=db.backref('event_associations', lazy=True))

class SignatoryAuditLog(db.Model, TimeStamp):
    __tablename__ = 'signatory_audit_logs'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    signatory_id = db.Column(UUID(as_uuid=True), db.ForeignKey('signatories.id'), nullable=False)
    action = db.Column(db.String(50), nullable=False)  # e.g., 'created', 'updated', 'deleted'
    details = db.Column(db.Text, nullable=True)  # Additional details about the action
    
    signatory = db.relationship('Signatories', backref=db.backref('audit_logs', lazy=True))
    user = db.relationship('User', backref=db.backref('signatory_audit_logs', lazy=True))

class Certificates(db.Model, TimeStamp):
    __tablename__ = 'certificates'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(100), nullable=False, unique=True)  # Certificate name
    details = db.Column(db.JSON, nullable=True)  # Description of the certificate
    template_path = db.Column(db.String(200), nullable=False)  # Path to the certificate template
    status = db.Column(db.Boolean, default=True)  # Active or inactive certificate



class EventTemplate(db.Model, TimeStamp):
    __tablename__ = 'event_templates'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(100), nullable=False, unique=True)  # Template name
    details = db.Column(db.JSON, nullable=True)  # Description of the template
    template_path = db.Column(db.String(200), nullable=False)  # Path to the template file
    visibility = db.Column(db.String(50), nullable=False, default='private')  # 'public' or 'private'
    status = db.Column(db.Boolean, default=True)  # Active or inactive template