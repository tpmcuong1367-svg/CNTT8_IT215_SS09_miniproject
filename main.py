from datetime import datetime, timezone
from typing import Any, Optional
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI()

courses_db = [
    {"id": 1, "course_name": "FastAPI Masterclass", "duration_hours": 32, "price": 1500000, "status": "active", "created_at": "2026-07-01T02:00:00Z"},
    {"id": 2, "course_name": "NextJS Next-Level", "duration_hours": 45, "price": 1800000, "status": "active", "created_at": "2026-07-01T03:15:00Z"}
]

current_id_tracker = 2

class CourseCreateInput(BaseModel):
    course_name: str = Field(..., min_length=5)
    duration_hours: int = Field(..., gt=0)
    price: int = Field(..., ge=0)

class StandardResponse(BaseModel):
    statusCode: int
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None
    timestamp: str
    path: str

def get_utc_timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

@app.get("/courses", response_model=StandardResponse)
def get_all_courses():
    return {
        "statusCode": 200,
        "message": "Lấy danh sách khóa học thành công!",
        "data": courses_db,
        "error": None,
        "timestamp": get_utc_timestamp(),
        "path": "/courses"
    }

@app.post("/courses", response_model=StandardResponse, status_code=201)
def create_new_course(course_in: CourseCreateInput):
    global current_id_tracker
    
    for course in courses_db:
        if course["course_name"].strip().lower() == course_in.course_name.strip().lower():
            raise HTTPException(
                status_code=400,
                detail={
                    "statusCode": 400,
                    "message": "Lỗi: Tên khóa học này đã tồn tại trong danh mục đào tạo!",
                    "data": None,
                    "error": "ERR-EDU-01: Course name duplicates an existing record in memory array.",
                    "timestamp": get_utc_timestamp(),
                    "path": "/courses"
                }
            )
            
    current_id_tracker += 1
    new_course = {
        "id": current_id_tracker,
        "course_name": course_in.course_name,
        "duration_hours": course_in.duration_hours,
        "price": course_in.price,
        "status": "active",
        "created_at": get_utc_timestamp()
    }
    
    courses_db.append(new_course)
    
    return {
        "statusCode": 201,
        "message": "Tạo mới khóa học thành công!",
        "data": new_course,
        "error": None,
        "timestamp": get_utc_timestamp(),
        "path": "/courses"
    }

@app.delete("/courses/{course_id}", response_model=StandardResponse)
def delete_course_by_id(course_id: int):
    target_index = -1
    
    for index, course in enumerate(courses_db):
        if course["id"] == course_id:
            target_index = index
            break
            
    if target_index == -1:
        raise HTTPException(
            status_code=404,
            detail={
                "statusCode": 404,
                "message": "Lỗi: Không tìm thấy mã khóa học yêu cầu để xóa!",
                "data": None,
                "error": "ERR-EDU-02: Target course ID can not be found.",
                "timestamp": get_utc_timestamp(),
                "path": f"/courses/{course_id}"
            }
        )
        
    courses_db.pop(target_index)
    
    return {
        "statusCode": 200,
        "message": "Xóa khóa học thành công!",
        "data": None,
        "error": None,
        "timestamp": get_utc_timestamp(),
        "path": f"/courses/{course_id}"
    }