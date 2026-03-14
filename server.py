from fastapi import FastAPI, BackgroundTasks, HTTPException
from pydantic import BaseModel
import uuid
import os
import yaml
import asyncio
import nest_asyncio
from agents import DeepResearchAgent, ReviewAgent, get_llms
from report_generator import ReportGenerator

nest_asyncio.apply()

app = FastAPI(title="CoI-Agent API", description="Autonomous Research Idea Development API")

# Load configuration
if os.path.exists('config.yaml'):
    with open('config.yaml', 'r') as file:
        config = yaml.safe_load(file)
    for key, value in config.items():
        if value:
            os.environ[key] = str(value)

# In-memory task storage
tasks = {}

class ResearchRequest(BaseModel):
    topic: str
    anchor_paper_path: str = None
    save_file: str = "saves/"
    improve_cnt: int = 1
    max_chain_length: int = 5
    min_chain_length: int = 3
    max_chain_numbers: int = 1

class TaskStatus(BaseModel):
    task_id: str
    status: str
    message: str = ""

async def run_research_task(task_id: str, request: ResearchRequest):
    try:
        tasks[task_id]["status"] = "processing"
        main_llm, cheap_llm = get_llms()

        review_agent = ReviewAgent(save_file=request.save_file, llm=main_llm, cheap_llm=cheap_llm)
        deep_research_agent = DeepResearchAgent(
            llm=main_llm,
            cheap_llm=cheap_llm,
            save_file=request.save_file,
            improve_cnt=request.improve_cnt,
            max_chain_length=request.max_chain_length,
            min_chain_length=request.min_chain_length,
            max_chain_numbers=request.max_chain_numbers
        )

        tasks[task_id]["message"] = "Generating idea and experiment..."
        # Note: asyncio.run might fail if already in a loop, but here it's an async function
        # so we just await the agents' methods directly.
        idea, related_experiments, entities, idea_chain, ideas, trend, future, human, year = await deep_research_agent.generate_idea_with_chain(request.topic, request.anchor_paper_path)

        tasks[task_id]["message"] = "Generating experiment details..."
        experiment = await deep_research_agent.generate_experiment(idea, related_experiments, entities)

        tasks[task_id]["message"] = "Improving experiment..."
        for i in range(request.improve_cnt):
            experiment = await deep_research_agent.improve_experiment(review_agent, idea, experiment, entities)

        result = {
            "idea": idea,
            "experiment": experiment,
            "related_experiments": related_experiments,
            "entities": entities,
            "idea_chain": idea_chain,
            "ideas": ideas,
            "trend": trend,
            "future": future,
            "year": year,
            "human": human
        }

        tasks[task_id]["result"] = result

        tasks[task_id]["message"] = "Generating scientific report..."
        report_gen = ReportGenerator(llm=main_llm)
        report_content = await report_gen.generate_markdown_report(result, request.topic)
        report_path = os.path.join(request.save_file, f"report_{task_id}.md")
        report_gen.save_report(report_content, report_path)

        tasks[task_id]["report_path"] = report_path
        tasks[task_id]["status"] = "completed"
        tasks[task_id]["message"] = "Research and report generation completed successfully."

    except Exception as e:
        tasks[task_id]["status"] = "failed"
        tasks[task_id]["message"] = str(e)

@app.post("/research/start", response_model=TaskStatus)
async def start_research(request: ResearchRequest, background_tasks: BackgroundTasks):
    task_id = str(uuid.uuid4())
    tasks[task_id] = {"status": "queued", "message": "Task queued", "result": None}
    background_tasks.add_task(run_research_task, task_id, request)
    return {"task_id": task_id, "status": "queued"}

@app.get("/research/status/{task_id}", response_model=TaskStatus)
async def get_status(task_id: str):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"task_id": task_id, "status": tasks[task_id]["status"], "message": tasks[task_id]["message"]}

@app.get("/research/result/{task_id}")
async def get_result(task_id: str):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    if tasks[task_id]["status"] != "completed":
        raise HTTPException(status_code=400, detail="Task not completed yet")
    return tasks[task_id]["result"]

if __name__ == "__main__":
    import uvicorn
    config = uvicorn.Config(app, host="0.0.0.0", port=8000)
    server = uvicorn.Server(config)
    server.run()
