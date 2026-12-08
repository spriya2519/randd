import { useEffect, useState } from "react";

const YEARS = ["2027–28", "2028–29", "2029–30"];
const fmtVariance = (d) => (d === 0 ? "0 days" : `+${d} days`);

function Tile({ label, value, sub, good }) {
  return (
    <div className="tile">
      <div className="muted">{label}</div>
      <div className={`big${good ? " good" : ""}`}>{value}</div>
      {sub && <div className="muted">{sub}</div>}
    </div>
  );
}

function DataTable({ head, rows }) {
  return (
    <div className="scroll">
      <table>
        <thead>
          <tr>{head.map((h) => <th key={h}>{h}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r[0]}>{r.map((c, i) => <td key={i}>{c}</td>)}</tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function InvestmentChart({ data }) {
  const max = 340;
  return (
    <section className="card">
      <h3>Year-wise R&amp;D investment (₹ crore)</h3>
      <div className="key">
        <span style={{ "--c": "var(--sky)" }}>Planned budget</span>
        <span style={{ "--c": "var(--sky2)" }}>Forecast expenditure</span>
      </div>
      <div className="chart">
        {data.map((d) => (
          <div className="grp" key={d.year}>
            {[["planned", "--sky"], ["forecast", "--sky2"]].map(([k, c]) => (
              <div className="col" key={k}>
                {d[k]}
                <b style={{ height: `${(d[k] / max) * 100}%`, background: `var(${c})` }} />
              </div>
            ))}
          </div>
        ))}
      </div>
      <div className="xl">{data.map((d) => <span key={d.year}>{d.year}</span>)}</div>
    </section>
  );
}

function Health({ data }) {
  return (
    <section className="card">
      <h3>Project portfolio health</h3>
      <div className="health">
        {data.map((s) => (
          <div key={s.label} style={{ width: `${s.pct}%`, background: s.color }} />
        ))}
      </div>
      <div className="legend">
        {data.map((s) => (
          <span key={s.label}>
            <i className="dot" style={{ background: s.color }} />
            {s.label} {s.pct}%
          </span>
        ))}
      </div>
    </section>
  );
}

function RoadmapRow({ r }) {
  return (
    <>
      <div>{r.label}</div>
      <div className="track">
        <i style={{ left: `${r.start}%`, width: `${r.end - r.start}%`, background: `var(${r.color})` }} />
      </div>
    </>
  );
}

function Roadmap({ items }) {
  return (
    <section className="card">
      <h3>Technology and product development roadmap</h3>
      <div className="gantt">
        <div className="years">{YEARS.map((y) => <span key={y}>{y}</span>)}</div>
        {items.map((r) => <RoadmapRow key={r.label} r={r} />)}
      </div>
      <div className="note">
        <i className="dot" style={{ background: "#555", width: 12, height: 12 }} />
        Planned completion milestone
      </div>
    </section>
  );
}

function Financials({ budget }) {
  const [year, setYear] = useState(budget[0].year);
  const current = budget.find((b) => b.year === year);
  return (
    <section className="card">
      <div className="tabs" role="tablist">
        {budget.map((b) => (
          <button key={b.year} role="tab" aria-selected={b.year === year} onClick={() => setYear(b.year)}>
            {b.year}
          </button>
        ))}
      </div>
      <div className="muted">Annual R&amp;D budget allocation</div>
      <div className="budget">₹{current.total_cr} crore</div>
      {current.allocations.map((a) => (
        <div key={a.category}>
          <div className="row">
            <span>{a.category}</span>
            <b>₹{a.amount_cr} Cr</b>
          </div>
          <div className="meter">
            <span style={{ width: `${(a.amount_cr / current.total_cr) * 100}%`, background: `var(${a.color})` }} />
          </div>
        </div>
      ))}
    </section>
  );
}

function Trl({ data }) {
  const colors = ["--sky", "--sky2", "--sky3"];
  return (
    <section className="card trl">
      <h3>Technology maturity progression</h3>
      <div className="muted">Number of projects by TRL category at year-end</div>
      {data.map((row) => (
        <div key={row.category}>
          <h4>{row.category}</h4>
          {row.values.map((v, i) => (
            <div key={i}>
              <div className="r">
                <span>Year {i + 1}</span>
                <b>{v}</b>
              </div>
              <div className="meter" style={{ height: 8 }}>
                <span style={{ width: `${(v / 45) * 100}%`, background: `var(${colors[i]})` }} />
              </div>
            </div>
          ))}
        </div>
      ))}
    </section>
  );
}

export default function App() {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  const load = () => {
    setError(null);
    fetch("/api/dashboard")
      .then((r) => {
        if (!r.ok) throw new Error(`Server returned ${r.status}`);
        return r.json();
      })
      .then(setData)
      .catch((e) => setError(e.message));
  };
  useEffect(load, []);

  if (error)
    return (
      <div className="status">
        Couldn’t load the dashboard: {error}
        <br />
        <button onClick={load}>Try again</button>
      </div>
    );
  if (!data) return <div className="status">Loading dashboard…</div>;

  const { summary: s } = data;
  return (
    <main>
      <div className="grid">
        <Tile label="Total R&D projects" value={s.total_projects} sub="Across 3 financial years" />
        <Tile label="Planned investment" value={`₹${s.planned_investment_cr} Cr`} sub="Three-year budget" />
        <Tile label="Projects on track" value={`${s.on_track_pct}%`} good />
        <Tile label="New product launches" value={s.new_product_launches} />
      </div>

      <InvestmentChart data={data.investment} />
      <Health data={data.health} />

      <h2>2. Three-year strategic R&amp;D roadmap</h2>
      <Roadmap items={data.roadmap} />

      <section className="card">
        <DataTable
          head={["Project", "Completion", "Schedule variance"]}
          rows={data.projects.map((p) => [p.name, `${p.completion_pct}%`, fmtVariance(p.variance_days)])}
        />
      </section>

      <h2>3. R&amp;D financial management dashboard</h2>
      <Financials budget={data.budget} />

      <section className="card">
        <h3 style={{ fontWeight: 400 }}>Additional financial KPIs:</h3>
        <DataTable head={["KPI", "Year 1", "Year 2", "Year 3"]} rows={data.financial_kpis.map((k) => [k.name, ...k.values])} />
      </section>

      <h2>4. Technology Readiness Level (TRL) dashboard</h2>
      <Trl data={data.trl} />

      <h2>6. Recommended three-year R&amp;D management KPIs</h2>
      <section className="card">
        <DataTable head={["Performance indicator", "Year 1", "Year 2", "Year 3"]} rows={data.kpis.map((k) => [k.name, ...k.values])} />
        <p className="note">Year 3 values for some rows were cut off in the screenshot; they are estimates.</p>
      </section>
    </main>
  );
}
