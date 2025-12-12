from fastapi import FastAPI, Request, Form, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.middleware.sessions import SessionMiddleware

from app.database.models import async_session, User, Task

app = FastAPI()

app.add_middleware(SessionMiddleware, secret_key="super-secret-key")

templates = Jinja2Templates(directory="templates")

async def get_db():
    async with async_session() as session:
        yield session


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/about", response_class=HTMLResponse)
async def about(request: Request):
    return templates.TemplateResponse("about.html", {"request": request})

# Форма з іменем (Вимога 4)
@app.get("/form", response_class=HTMLResponse)
async def form_get(request: Request):
    return templates.TemplateResponse("form.html", {"request": request})

@app.post("/form", response_class=HTMLResponse)
async def form_post(request: Request, name: str = Form(...)):
    return templates.TemplateResponse("form.html", {"request": request, "name": name})


@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@app.post("/register")
async def register(request: Request, username: str = Form(...), password: str = Form(...), db: AsyncSession = Depends(get_db)):
    existing = await db.scalar(select(User).where(User.username == username))
    if existing:
        return templates.TemplateResponse("register.html", {"request": request, "error": "Користувач існує"})
    
    new_user = User(username=username, password=password) 
    db.add(new_user)
    await db.commit()
    return RedirectResponse(url="/login", status_code=303)

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
async def login(request: Request, username: str = Form(...), password: str = Form(...), db: AsyncSession = Depends(get_db)):
    user = await db.scalar(select(User).where(User.username == username, User.password == password))
    if not user:
        return templates.TemplateResponse("login.html", {"request": request, "error": "Невірні дані"})
    
    request.session["user_id"] = user.id
    return RedirectResponse(url="/tasks", status_code=303)

@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)

# --- Завдання (Tasks - CRUD) ---

@app.get("/tasks", response_class=HTMLResponse)
async def tasks_list(request: Request, db: AsyncSession = Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    
    tasks = await db.scalars(select(Task).where(Task.user_id == user_id))
    return templates.TemplateResponse("tasks.html", {"request": request, "tasks": tasks})

@app.post("/tasks/add")
async def add_task(request: Request, title: str = Form(...), db: AsyncSession = Depends(get_db)):
    user_id = request.session.get("user_id")
    if user_id:
        db.add(Task(title=title, user_id=user_id))
        await db.commit()
    return RedirectResponse(url="/tasks", status_code=303)

@app.get("/tasks/delete/{task_id}")
async def delete_task(request: Request, task_id: int, db: AsyncSession = Depends(get_db)):
    user_id = request.session.get("user_id")
    if user_id:
        task = await db.get(Task, task_id)
        if task and task.user_id == user_id:
            await db.delete(task)
            await db.commit()
    return RedirectResponse(url="/tasks", status_code=303)

@app.get("/api/tasks")
async def get_tasks_api(db: AsyncSession = Depends(get_db)):
    tasks = await db.scalars(select(Task))
    return tasks.all()