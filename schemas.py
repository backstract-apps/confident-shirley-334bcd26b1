from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CrmActivities(BaseModel):
    lead_id: Optional[Union[int, float]]=None
    performed_by_user_id: Optional[Union[int, float]]=None
    activity_type: str
    notes: Optional[str]=None
    activity_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadCrmActivities(BaseModel):
    lead_id: Optional[Union[int, float]]=None
    performed_by_user_id: Optional[Union[int, float]]=None
    activity_type: str
    notes: Optional[str]=None
    activity_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Employees(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: str
    department_id: Optional[Union[int, float]]=None
    job_title: Optional[str]=None
    salary: Optional[float]=None
    manager_id: Optional[Union[int, float]]=None
    date_of_joining_dt: Optional[Any]=None
    status: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadEmployees(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: str
    department_id: Optional[Union[int, float]]=None
    job_title: Optional[str]=None
    salary: Optional[float]=None
    manager_id: Optional[Union[int, float]]=None
    date_of_joining_dt: Optional[Any]=None
    status: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class HrmAttendanceLogs(BaseModel):
    employee_id: Optional[Union[int, float]]=None
    clock_in_at_dt: Optional[Any]=None
    clock_out_at_dt: Optional[Any]=None
    work_hours: Optional[float]=None
    note: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadHrmAttendanceLogs(BaseModel):
    employee_id: Optional[Union[int, float]]=None
    clock_in_at_dt: Optional[Any]=None
    clock_out_at_dt: Optional[Any]=None
    work_hours: Optional[float]=None
    note: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class HrmDepartments(BaseModel):
    name: str
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadHrmDepartments(BaseModel):
    name: str
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class HrmPayrollRecords(BaseModel):
    employee_id: Optional[Union[int, float]]=None
    pay_period_start_dt: Any
    pay_period_end_dt: Any
    basic_salary: float
    bonuses: Optional[float]=None
    deductions: Optional[float]=None
    net_pay: float
    status: Optional[str]=None
    paid_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadHrmPayrollRecords(BaseModel):
    employee_id: Optional[Union[int, float]]=None
    pay_period_start_dt: Any
    pay_period_end_dt: Any
    basic_salary: float
    bonuses: Optional[float]=None
    deductions: Optional[float]=None
    net_pay: float
    status: Optional[str]=None
    paid_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Leads(BaseModel):
    assigned_to_user_id: Optional[Union[int, float]]=None
    full_name: str
    company_name: Optional[str]=None
    email: Optional[str]=None
    phone: Optional[str]=None
    stage: Optional[str]=None
    deal_value: Optional[float]=None
    last_contacted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadLeads(BaseModel):
    assigned_to_user_id: Optional[Union[int, float]]=None
    full_name: str
    company_name: Optional[str]=None
    email: Optional[str]=None
    phone: Optional[str]=None
    stage: Optional[str]=None
    deal_value: Optional[float]=None
    last_contacted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LeaveRequests(BaseModel):
    employee_id: Optional[Union[int, float]]=None
    leave_type: str
    start_date_dt: Any
    end_date_dt: Any
    status: Optional[str]=None
    reason: Optional[str]=None
    approved_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadLeaveRequests(BaseModel):
    employee_id: Optional[Union[int, float]]=None
    leave_type: str
    start_date_dt: Any
    end_date_dt: Any
    status: Optional[str]=None
    reason: Optional[str]=None
    approved_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Tasks(BaseModel):
    assigned_to_user_id: Optional[Union[int, float]]=None
    lead_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    due_date_dt: Optional[Any]=None
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadTasks(BaseModel):
    assigned_to_user_id: Optional[Union[int, float]]=None
    lead_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    due_date_dt: Optional[Any]=None
    is_completed: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostHrmPayrollRecords(BaseModel):
    employee_id: Optional[int]=None
    pay_period_start_dt: str = Field(..., max_length=100)
    pay_period_end_dt: str = Field(..., max_length=100)
    basic_salary: Any = Field(...)
    bonuses: Optional[Any]=None
    deductions: Optional[Any]=None
    net_pay: Any = Field(...)
    status: Optional[str]=None
    paid_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHrmPayrollRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    employee_id: Optional[int]=None
    pay_period_start_dt: str = Field(..., max_length=100)
    pay_period_end_dt: str = Field(..., max_length=100)
    basic_salary: Any = Field(...)
    bonuses: Optional[Any]=None
    deductions: Optional[Any]=None
    net_pay: Any = Field(...)
    status: Optional[str]=None
    paid_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTasks(BaseModel):
    assigned_to_user_id: Optional[int]=None
    lead_id: Optional[int]=None
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    due_date_dt: Optional[str]=None
    is_completed: Optional[int]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTasksId(BaseModel):
    id: str = Field(..., max_length=100)
    assigned_to_user_id: Optional[int]=None
    lead_id: Optional[int]=None
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    due_date_dt: Optional[str]=None
    is_completed: Optional[int]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeads(BaseModel):
    assigned_to_user_id: Optional[int]=None
    full_name: str = Field(..., max_length=100)
    company_name: Optional[str]=None
    email: Optional[str]=None
    phone: Optional[str]=None
    stage: Optional[str]=None
    deal_value: Optional[Any]=None
    last_contacted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeadsId(BaseModel):
    id: str = Field(..., max_length=100)
    assigned_to_user_id: Optional[int]=None
    full_name: str = Field(..., max_length=100)
    company_name: Optional[str]=None
    email: Optional[str]=None
    phone: Optional[str]=None
    stage: Optional[str]=None
    deal_value: Optional[Any]=None
    last_contacted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeaveRequests(BaseModel):
    employee_id: Optional[int]=None
    leave_type: str = Field(..., max_length=50)
    start_date_dt: str = Field(..., max_length=100)
    end_date_dt: str = Field(..., max_length=100)
    status: Optional[str]=None
    reason: Optional[str]=None
    approved_by_user_id: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaveRequestsId(BaseModel):
    id: str = Field(..., max_length=100)
    employee_id: Optional[int]=None
    leave_type: str = Field(..., max_length=50)
    start_date_dt: str = Field(..., max_length=100)
    end_date_dt: str = Field(..., max_length=100)
    status: Optional[str]=None
    reason: Optional[str]=None
    approved_by_user_id: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCrmActivities(BaseModel):
    lead_id: Optional[Union[int, float]]=None
    performed_by_user_id: Optional[Union[int, float]]=None
    activity_type: str = Field(..., max_length=50)
    notes: Optional[str]=None
    activity_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHrmDepartments(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHrmDepartmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEmployees(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: str = Field(..., max_length=100)
    department_id: Optional[Union[int, float]]=None
    job_title: Optional[str]=None
    salary: Optional[Any]=None
    manager_id: Optional[Union[int, float]]=None
    date_of_joining_dt: Optional[str]=None
    status: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEmployeesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    full_name: str = Field(..., max_length=100)
    department_id: Optional[Union[int, float]]=None
    job_title: Optional[str]=None
    salary: Optional[Any]=None
    manager_id: Optional[Union[int, float]]=None
    date_of_joining_dt: Optional[str]=None
    status: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHrmAttendanceLogs(BaseModel):
    employee_id: Optional[Union[int, float]]=None
    clock_in_at_dt: Optional[str]=None
    clock_out_at_dt: Optional[str]=None
    work_hours: Optional[Any]=None
    note: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHrmAttendanceLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    employee_id: Optional[Union[int, float]]=None
    clock_in_at_dt: Optional[str]=None
    clock_out_at_dt: Optional[str]=None
    work_hours: Optional[Any]=None
    note: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCrmActivitiesId(BaseModel):
    id: str = Field(..., max_length=100)
    lead_id: Optional[Union[int, float]]=None
    performed_by_user_id: Optional[Union[int, float]]=None
    activity_type: str = Field(..., max_length=50)
    notes: Optional[str]=None
    activity_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetHrmPayrollRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_hrm_payroll_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHrmPayrollRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_hrm_payroll_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTasksIdQueryParams(BaseModel):
    """Query parameter validation for get_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTasksIdQueryParams(BaseModel):
    """Query parameter validation for delete_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeadsIdQueryParams(BaseModel):
    """Query parameter validation for get_leads_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeadsIdQueryParams(BaseModel):
    """Query parameter validation for delete_leads_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeaveRequestsIdQueryParams(BaseModel):
    """Query parameter validation for get_leave_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaveRequestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_leave_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCrmActivitiesIdQueryParams(BaseModel):
    """Query parameter validation for get_crm_activities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHrmDepartmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_hrm_departments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHrmDepartmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_hrm_departments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEmployeesIdQueryParams(BaseModel):
    """Query parameter validation for get_employees_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEmployeesIdQueryParams(BaseModel):
    """Query parameter validation for delete_employees_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHrmAttendanceLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_hrm_attendance_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHrmAttendanceLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_hrm_attendance_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCrmActivitiesIdQueryParams(BaseModel):
    """Query parameter validation for delete_crm_activities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
