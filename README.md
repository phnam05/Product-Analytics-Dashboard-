# ⚡ ProductPulse Analytics Dashboard

A production-grade **User & Product Analytics Dashboard** built with Streamlit, SQLite, and Plotly.

## 🚀 Live Demo
> Deploy your own → see instructions below

## 📊 Features
- **Growth** — Monthly signups by plan, acquisition channel mix, geo breakdown
- **Retention & Churn** — Cohort retention heatmap, churn by plan, tenure analysis
- **Feature Usage** — Adoption by plan, device split, top features
- **Revenue** — MRR trends, ARPU by channel, revenue share

## 🛠 Tech Stack
| Layer | Tool |
|---|---|
| App framework | Streamlit |
| Database | SQLite (in-memory) |
| Query language | SQL (via `sqlite3` + `pandas`) |
| Charts | Plotly Express & Graph Objects |
| Fonts | Space Mono + DM Sans |

## ⚙️ Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 🌐 Deploy to Streamlit Cloud (Free)

1. Push this folder to a GitHub repo
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your repo → select `app.py`
4. Click **Deploy** — live in ~2 minutes ✅

## 📁 Dataset
Synthetic dataset generated on startup:
- **1,800 users** across Free / Pro / Enterprise plans
- **~80,000 sessions** over 450 days
- **Revenue** for paying users by month
- **Feature event** logs across 6 product features

---
Built by [Your Name] · [LinkedIn](https://linkedin.com) · [GitHub](https://github.com)
