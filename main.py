from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="R&D Management Dashboard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


# ---------- Models ----------
class Summary(BaseModel):
    total_projects: int
    planned_investment_cr: int
    on_track_pct: int
    new_product_launches: int


class Investment(BaseModel):
    year: str
    planned: int
    forecast: int


class HealthSlice(BaseModel):
    label: str
    pct: int
    color: str


class RoadmapItem(BaseModel):
    label: str
    start: int  # % of 3-year timeline
    end: int
    color: str


class Project(BaseModel):
    name: str
    completion_pct: int
    variance_days: int


class Allocation(BaseModel):
    category: str
    amount_cr: int
    color: str


class YearBudget(BaseModel):
    year: str
    total_cr: int
    allocations: list[Allocation]


class KpiRow(BaseModel):
    name: str
    values: list[str]  # Year 1..3


class TrlRow(BaseModel):
    category: str
    values: list[int]  # Year 1..3


# ---------- Data ----------
SUMMARY = Summary(total_projects=120, planned_investment_cr=850, on_track_pct=82, new_product_launches=36)

INVESTMENT = [
    Investment(year="2027–28", planned=250, forecast=235),
    Investment(year="2028–29", planned=280, forecast=270),
    Investment(year="2029–30", planned=320, forecast=310),
]

HEALTH = [
    HealthSlice(label="On track", pct=82, color="#16a34a"),
    HealthSlice(label="At risk", pct=12, color="#eab308"),
    HealthSlice(label="Delayed", pct=6, color="#dc2626"),
]

ROADMAP = [
    RoadmapItem(label="Radar systems", start=0, end=100, color="--blue"),
    RoadmapItem(label="Electronic warfare", start=8, end=92, color="--teal"),
    RoadmapItem(label="Communication", start=0, end=67, color="--blue"),
    RoadmapItem(label="AI-enabled systems", start=17, end=100, color="--purple"),
    RoadmapItem(label="Electro-optics", start=8, end=75, color="--teal"),
    RoadmapItem(label="Indigenization", start=0, end=100, color="--slate"),
    RoadmapItem(label="MBSE adoption", start=0, end=58, color="--purple"),
    RoadmapItem(label="Digital engineering", start=25, end=100, color="--blue"),
]

PROJECTS = [
    Project(name="Advanced radar", completion_pct=65, variance_days=0),
    Project(name="EW system", completion_pct=45, variance_days=15),
    Project(name="Communication", completion_pct=80, variance_days=0),
    Project(name="AI platform", completion_pct=25, variance_days=45),
    Project(name="Electro-optics", completion_pct=90, variance_days=0),
]

_CATS = [
    ("Manpower", "--blue"),
    ("Materials and prototypes", "--teal"),
    ("Test infrastructure", "--purple"),
    ("Software and tools", "--slate"),
    ("External collaboration", "--orange"),
]
_BUDGET_VALUES = {
    "2027–28": (250, [85, 65, 45, 35, 20]),
    "2028–29": (280, [95, 70, 50, 40, 25]),
    "2029–30": (320, [105, 80, 60, 45, 30]),
}
BUDGET = [
    YearBudget(
        year=y,
        total_cr=total,
        allocations=[Allocation(category=c, amount_cr=v, color=col) for (c, col), v in zip(_CATS, vals)],
    )
    for y, (total, vals) in _BUDGET_VALUES.items()
]

FINANCIAL_KPIS = [
    KpiRow(name="R&D budget (₹ Cr)", values=["250", "280", "320"]),
    KpiRow(name="Target utilization", values=["94%", "96%", "97%"]),
    KpiRow(name="Sponsored R&D (₹ Cr)", values=["80", "100", "130"]),
    KpiRow(name="Internal R&D (₹ Cr)", values=["170", "180", "190"]),
    KpiRow(name="Expected order potential (₹ Cr)", values=["500", "750", "1,200"]),
]

TRL = [
    TrlRow(category="TRL 1–3", values=[30, 20, 10]),
    TrlRow(category="TRL 4–6", values=[35, 40, 30]),
    TrlRow(category="TRL 7–8", values=[15, 25, 40]),
]

KPIS = [
    KpiRow(name="New products developed", values=["8", "12", "16"]),
    KpiRow(name="Patents filed", values=["15", "25", "35"]),
    KpiRow(name="Indigenous content", values=["65%", "75%", "85%"]),
    KpiRow(name="Technology transfers", values=["5", "8", "12"]),
    KpiRow(name="On-time project completion", values=["80%", "85%", "95%"]),
    KpiRow(name="Design reuse", values=["25%", "35%", "50%"]),
    KpiRow(name="MBSE adoption", values=["20%", "50%", "80%"]),
    KpiRow(name="PLM adoption", values=["60%", "85%", "100%"]),
    KpiRow(name="Development cycle reduction", values=["5%", "15%", "25%"]),
    KpiRow(name="Industry and academia collaborations", values=["10", "15", "20"]),
]


# ---------- Routes ----------
@app.get("/api/summary", response_model=Summary)
def summary():
    return SUMMARY


@app.get("/api/investment", response_model=list[Investment])
def investment():
    return INVESTMENT


@app.get("/api/health", response_model=list[HealthSlice])
def health():
    return HEALTH


@app.get("/api/roadmap", response_model=list[RoadmapItem])
def roadmap():
    return ROADMAP


@app.get("/api/projects", response_model=list[Project])
def projects():
    return PROJECTS


@app.get("/api/budget", response_model=list[YearBudget])
def budget():
    return BUDGET


@app.get("/api/budget/{year}", response_model=YearBudget)
def budget_year(year: str):
    for b in BUDGET:
        if b.year == year:
            return b
    raise HTTPException(404, f"No budget for {year}")


@app.get("/api/financial-kpis", response_model=list[KpiRow])
def financial_kpis():
    return FINANCIAL_KPIS


@app.get("/api/trl", response_model=list[TrlRow])
def trl():
    return TRL


@app.get("/api/kpis", response_model=list[KpiRow])
def kpis():
    return KPIS


@app.get("/api/dashboard")
def dashboard():
    """Everything the frontend needs in one request."""
    return {
        "summary": SUMMARY,
        "investment": INVESTMENT,
        "health": HEALTH,
        "roadmap": ROADMAP,
        "projects": PROJECTS,
        "budget": BUDGET,
        "financial_kpis": FINANCIAL_KPIS,
        "trl": TRL,
        "kpis": KPIS,
    }
