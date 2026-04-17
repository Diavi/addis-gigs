import { useState, useEffect } from "react";

const NEIGHBOURHOODS = [
  "Bole", "Kazanchis", "Piassa", "Merkato", "Lideta",
  "Gerji", "CMC", "Ayat", "Sarbet", "Megenagna",
  "4 Kilo", "6 Kilo", "Kolfe", "Akaki", "Nifas Silk"
];

const CATEGORIES = [
  "Construction / ግንባታ",
  "Restaurant / ምግብ ቤት",
  "Delivery / ዴሊቨሪ",
  "Cleaning / ጽዳት",
  "Shop / ሱቅ",
  "Loading & Moving / ጭነት",
  "Babysitting / ልጅ ጠባቂ",
  "IT / ቴክኖሎጂ",
  "Repair / ጥገና",
  "Other / ሌላ"
];

const BOT_URL = "https://t.me/AddisGigsBot";

function formatDate(d) {
  if (!d) return "";
  return new Date(d).toLocaleDateString("en-ET", { month: "short", day: "numeric" });
}

export default function App() {
  const [tab, setTab] = useState("gigs");
  const [jobs, setJobs] = useState([]);
  const [workers, setWorkers] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [areaFilter, setAreaFilter] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("");

  // Init Telegram WebApp
  useEffect(() => {
    if (window.Telegram?.WebApp) {
      window.Telegram.WebApp.ready();
      window.Telegram.WebApp.expand();
    }
  }, []);

  useEffect(() => {
    fetch("/api/stats").then(r => r.json()).then(setStats).catch(() => {});
  }, []);

  useEffect(() => {
    setLoading(true);
    const params = new URLSearchParams();
    if (areaFilter) params.set("area", areaFilter);
    if (categoryFilter) params.set("category", categoryFilter);

    const url = tab === "gigs" ? `/api/jobs?${params}` : `/api/workers?${params}`;
    fetch(url)
      .then(r => r.json())
      .then(data => {
        if (tab === "gigs") setJobs(data);
        else setWorkers(data);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, [tab, areaFilter, categoryFilter]);

  return (
    <>
      {/* Header */}
      <div className="header">
        <h1>🇪🇹 Addis Gigs</h1>
        <p>Extra shifts & tasks in Addis Ababa • አዲስ አበባ ሥራዎች</p>
      </div>

      {/* Tabs */}
      <div className="tabs">
        <div className={`tab ${tab === "gigs" ? "active" : ""}`} onClick={() => setTab("gigs")}>
          💼 Gigs | ሥራዎች
        </div>
        <div className={`tab ${tab === "workers" ? "active" : ""}`} onClick={() => setTab("workers")}>
          👷 Workers | ሠራተኞች
        </div>
      </div>

      {/* Stats */}
      {stats && (
        <div className="stats-bar">
          <span className="stat">💼 {stats.jobs} Gigs</span>
          <span className="stat">👷 {stats.workers} Workers</span>
          <span className="stat">📋 {stats.applications} Applications</span>
        </div>
      )}

      {/* Filters */}
      <div className="filters">
        <select value={areaFilter} onChange={e => setAreaFilter(e.target.value)}>
          <option value="">📍 All Areas | ሁሉም አካባቢ</option>
          {NEIGHBOURHOODS.map(n => (
            <option key={n} value={n}>{n}</option>
          ))}
        </select>
        <select value={categoryFilter} onChange={e => setCategoryFilter(e.target.value)}>
          <option value="">🏷 All Categories | ሁሉም ዓይነት</option>
          {CATEGORIES.map(c => (
            <option key={c} value={c.split("/")[0].trim()}>{c}</option>
          ))}
        </select>
      </div>

      {/* Content */}
      <div className="content">
        {loading ? (
          <div className="loading">Loading... እየጫነ ነው...</div>
        ) : tab === "gigs" ? (
          jobs.length === 0 ? (
            <div className="empty">
              <div className="empty-icon">💼</div>
              <p>No gigs found.<br/>ሥራ አልተገኘም።</p>
            </div>
          ) : (
            jobs.map(job => (
              <div key={job.id} className="card">
                <div className="card-header">
                  <span className="card-title">🏢 {job.company}</span>
                  <span className="card-date">{formatDate(job.created_at)}</span>
                </div>
                <div className="card-meta">
                  {job.area && <span className="badge badge-green">📍 {job.area}</span>}
                  {job.category && <span className="badge badge-blue">{job.category}</span>}
                </div>
                <p className="card-description">{job.description}</p>
                <p className="card-pay">💰 {job.pay}</p>
                <div className="card-footer">
                  <span className="apps-count">👥 {job.applications || 0} applied</span>
                  <a className="btn-apply" href={BOT_URL} target="_blank" rel="noreferrer">
                    ✅ Apply | ያመልክቱ
                  </a>
                </div>
              </div>
            ))
          )
        ) : (
          workers.length === 0 ? (
            <div className="empty">
              <div className="empty-icon">👷</div>
              <p>No workers found.<br/>ሠራተኛ አልተገኘም።</p>
            </div>
          ) : (
            workers.map((worker, i) => (
              <div key={i} className="card worker-card">
                <div className="card-header">
                  <span className="card-title">👷 {worker.name}</span>
                  <span className="card-date">{formatDate(worker.created_at)}</span>
                </div>
                <div className="card-meta">
                  {worker.area && <span className="badge badge-green">📍 {worker.area}</span>}
                  {worker.category && <span className="badge badge-blue">{worker.category}</span>}
                </div>
                <p className="card-description">🛠 {worker.skills}</p>
                <div className="card-footer">
                  <span></span>
                  <a className="btn-contact" href={BOT_URL} target="_blank" rel="noreferrer">
                    📞 Contact | ያነጋግሩ
                  </a>
                </div>
              </div>
            ))
          )
        )}
      </div>

      {/* Bottom CTA */}
      <div className="cta-bar">
        <a className="btn-cta btn-cta-green" href={BOT_URL} target="_blank" rel="noreferrer">
          💼 Post a Gig | ሥራ ለጥፍ
        </a>
        <a className="btn-cta btn-cta-red" href={BOT_URL} target="_blank" rel="noreferrer">
          👷 Find Work | ሥራ ፈልግ
        </a>
      </div>
    </>
  );
}
