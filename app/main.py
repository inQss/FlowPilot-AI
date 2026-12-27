from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.config import settings
from app.database import Base, engine, get_db
from app.models import Analysis, Task
from app.schemas import AnalyzeRequest, AnalysisOut, TaskOut, TaskUpdate
from app.services.analyzer import analyze_rules
from app.services.llm import analyze_with_openai
from app.services.workflow import suggest_actions

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title=settings.app_name, version="0.1.0", description="Human-in-the-loop workflow assistant", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"app_name": settings.app_name})

@app.get("/api/health")
def health():
    return {"status": "ok", "configured_provider": "openai" if settings.openai_api_key else "rules"}

@app.post("/api/analyze", response_model=AnalysisOut)
async def analyze(payload: AnalyzeRequest, db: Session = Depends(get_db)):
    result = await analyze_with_openai(payload.text)
    if result is None:
        result = analyze_rules(payload.text)
    record = Analysis(original_text=payload.text, summary=result["summary"], category=result["category"], priority=result["priority"], provider=result["provider"])
    db.add(record)
    created = []
    for item in result["tasks"]:
        task = Task(title=item["title"], description=item.get("description", ""), category=item.get("category", "general"), priority=item.get("priority", "medium"), due_date=item.get("due_date"), source=result["provider"])
        db.add(task)
        created.append(task)
    db.commit()
    for task in created:
        db.refresh(task)
    db.refresh(record)
    return {"id": record.id, "summary": record.summary, "category": record.category, "priority": record.priority, "provider": record.provider, "tasks": created}

@app.get("/api/tasks", response_model=list[TaskOut])
def list_tasks(status: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Task)
    if status:
        if status not in {"pending", "approved", "rejected", "done"}:
            raise HTTPException(400, "Invalid status filter")
        query = query.filter(Task.status == status)
    return query.order_by(Task.created_at.desc()).all()

@app.get("/api/tasks/{task_id}", response_model=TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    return task

@app.patch("/api/tasks/{task_id}", response_model=TaskOut)
def update_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(task, key, value)
    db.commit()
    db.refresh(task)
    return task

@app.post("/api/tasks/{task_id}/approve", response_model=TaskOut)
def approve_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    if task.status != "pending":
        raise HTTPException(409, "Only pending tasks can be approved")
    task.status = "approved"
    db.commit()
    db.refresh(task)
    return task

@app.post("/api/tasks/{task_id}/reject", response_model=TaskOut)
def reject_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    if task.status != "pending":
        raise HTTPException(409, "Only pending tasks can be rejected")
    task.status = "rejected"
    db.commit()
    db.refresh(task)
    return task

@app.get("/api/tasks/{task_id}/suggestions")
def task_suggestions(task_id: int, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    return {"task_id": task.id, "suggestions": suggest_actions({"priority": task.priority, "category": task.category}), "note": "Suggestions only; no external action is executed."}
