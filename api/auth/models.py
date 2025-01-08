from sqlalchemy import Column, String, Integer, Float, TIMESTAMP, Sequence, ForeignKey, Boolean, NUMERIC, BigInteger
from sqlalchemy.orm import Relationship, backref, declared_attr

from api.db.main import Base


class User(Base):
    __tablename__ = 'user'
    id = Column(Integer, primary_key=True, nullable=False, autoincrement=True)
    active =Column('is_active',Boolean(), nullable=False, server_default='1')
    username =Column(String(24), unique=True, index=True)
    email =Column(String(255))
    password =Column(String(255), nullable=False, server_default='')
    sign_in_count =Column(Integer, nullable=False, default=0)
    current_sign_in_on =Column(TIMESTAMP)  # AwareDateTime())
    current_sign_in_ip =Column(String(45))
    last_sign_in_on =Column(TIMESTAMP)  #
    last_sign_in_ip =Column(String(45))
    session_token =Column(String(40), index=True)
    user_id = Column(String(4), unique=True, index=True)
    employee_id = Column(String(24), ForeignKey('employee.emp_id'))
    employee = Relationship("Employee")
    branches = Relationship('Branch', secondary="user_branch", backref=backref('user', lazy='dynamic'))
    branch_id = Column(String(5), ForeignKey('branch.id'))
    branch = Relationship("Branch")

    dept_approve_role_id = Column(Integer, ForeignKey('role.id'))
    dept_approve_role = Relationship("Role", foreign_keys=[dept_approve_role_id])
    division_approve_role_id = Column(Integer, ForeignKey('role.id'))
    division_approve_role = Relationship("Role", foreign_keys=[division_approve_role_id])
    scm_request = Column('scm_request', Boolean(), nullable=False, server_default='0')


class UserBranch(Base):
    __tablename__ = 'user_branch'
    id = Column(Integer, primary_key=True, nullable=False, autoincrement=True)
    user_id = Column(String(4), ForeignKey('user.user_id'), primary_key=True)
    branch_id = Column(String(5), ForeignKey('branch.id'), primary_key=True)


class Role(Base):
    __tablename__ = 'role'
    id = Column(Integer, primary_key=True, nullable=False, autoincrement=True)
    name = Column(String(80), unique=True)
    description = Column(String(255))
    role_type = Column(String(128), server_default='Other')
    # reports = Relationship('Report', secondary="report_role", backref=backref('role', lazy='dynamic'))
    # permissions = Relationship('PermissionView', secondary="permission_view_role",
    #                            backref=backref('role', lazy='dynamic'))
    job_id = Column(Integer)


class Branch(Base):
    __tablename__ = 'branch'
    id = Column(String(5), primary_key=True, nullable=False, autoincrement=False)
    address = Column(String(500))
    tell = Column(String(250))
    status = Column(Boolean(), nullable=False, server_default='0')
    rate = Column(Float)
    base = Column(Float)
    has_category = Column(Boolean(), nullable=False, server_default='0')
    discount_rate = Column(Float)
    logo = Column(String(100))
    cate_rate_one = Column(Float)
    cat_rate_two = Column(Float)
    company = Column(String(100))


class Employee(Base):
    __tablename__ = 'employee'
    id = Column(BigInteger, primary_key=True, nullable=False, autoincrement=True)
    emp_id = Column(String(24), unique=True, index=True)
    name = Column(String(100))
    name_to_english = Column(String(100))
    mothers_name = Column(String(50), index=True)
    birth_date = Column(TIMESTAMP)
    birth_place = Column(String(50))
    gender = Column(String(50))
    mobile = Column(String(20), index=True)
    mobile_two = Column(String(20), index=True)
    email = Column(String(50), index=True)
    bank_account = Column(String(20))
    Degree = Column(String(50))
    specialization_Subject = Column(String(300))
    Institution_name = Column(String(200))
    Institute_start_date = Column(TIMESTAMP)
    Institute_Complete_date = Column(TIMESTAMP)
    job_exp_desc = Column(String(1000))
    Exp_company_name = Column(String(200))
    Exp_company_Location = Column(String(200))
    Exp_Job_Position = Column(String(200))
    period_from = Column(TIMESTAMP)
    period_to = Column(TIMESTAMP)
    Exp_years = Column(BigInteger)
    hire_date = Column(TIMESTAMP)

    is_manager = Column(Boolean(), index=True, server_default='0')
    emp_type = Column(String(50), server_default='Normal')
    remarks_status = Column(String(50), server_default='Normal')
    status = Column(String(10))

    desc = Column(String(500))
    blood_group = Column(String(15))
    emer_contact_name = Column(String(100))
    emer_contact_phone = Column(String(100))
    emer_contact_relation = Column(String(100))
    emer_contact_workplace = Column(String(100))
    emer_contact_address = Column(String(100))
    profilephoto = Column(String(500))
    registared_user = Column(String(6))
    user_id = Column(String(6))
    group = Column(String(20))
    emp_bail_desc = Column(String(500))

    salary = Column(NUMERIC(18, 4))
    commission = Column(NUMERIC(18, 4))
    bonus = Column(NUMERIC(18, 4))
    probation_amount = Column(NUMERIC(18, 4))
    incentive_amount = Column(NUMERIC(18, 4), server_default='0')
    special_merit = Column(NUMERIC(18, 4), server_default='0')
    active_salary_type = Column(String(15))
    default_ar_account = Column(BigInteger)
    shift_type = Column(String(20), server_default='Day_Shift')
    shift_group = Column(String(20), server_default='Class A')
    att_status = Column(Boolean(), server_default='0')
    marital_status = Column(String(25))
    action_type = Column(String(25), server_default="Active")
    action_type_date = Column(TIMESTAMP)

    nationality = Column(String(50))
    passport_number = Column(String(100))

class Report(Base):
    __tablename__ = 'report'
    id = Column(Integer, Sequence('report_id_seq'), primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    group = Column(String(100))
    report_url = Column('url', String(100))
    blueprint_method = Column(String(255))
    icon = Column(String(100))