const express = require("express");
const cors = require("cors");
const fs = require("fs");
const path = require("path");

const app = express();
const PORT = 4001;
const DATA_DIR = path.join(__dirname, "..");

app.use(cors());
app.use(express.json());

function readJSON(file) {
  try {
    return JSON.parse(fs.readFileSync(path.join(DATA_DIR, file), "utf8"));
  } catch {
    return file.includes("users") ? {} : [];
  }
}

// GET /api/jobs?area=Bole&category=0
app.get("/api/jobs", (req, res) => {
  let jobs = readJSON("jobs.json");
  const { area, category } = req.query;
  if (area) jobs = jobs.filter((j) => j.area === area);
  if (category) jobs = jobs.filter((j) => j.category && j.category.includes(category));
  res.json(jobs.reverse()); // newest first
});

// GET /api/workers?area=Bole
app.get("/api/workers", (req, res) => {
  let workers = readJSON("workers.json");
  const { area, category } = req.query;
  if (area) workers = workers.filter((w) => w.area === area);
  if (category) workers = workers.filter((w) => w.category && w.category.includes(category));
  res.json(workers.reverse());
});

// GET /api/stats
app.get("/api/stats", (req, res) => {
  const jobs = readJSON("jobs.json");
  const workers = readJSON("workers.json");
  const users = readJSON("users.json");
  res.json({
    jobs: jobs.length,
    workers: workers.length,
    users: Object.keys(users).length,
    applications: jobs.reduce((sum, j) => sum + (j.applications || 0), 0),
  });
});

app.listen(PORT, () => console.log(`API running on http://localhost:${PORT}`));
