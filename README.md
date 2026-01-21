
---

# 📬 Personalized AI Knowledge Digest Platform

A production-style backend system that **collects, summarizes, personalizes, ranks, and emails AI/tech content** to users based on their interests.

This project demonstrates **backend architecture**, **AI pipelines**, **data modeling**, and **personalization logic**.

---

## 🧠 System Overview (What Happens Daily)

1. Scrape content from Blogs, Newsletters, and YouTube
2. Store raw articles in database (deduplicated)
3. Use AI to:
   * Summarize each article **once**
   * Extract a canonical **topic**
4. Match articles strictly to user interests
5. Rank articles per user
6. Generate a daily AI-written overview
7. Send personalized HTML email

---

                    ┌──────────────────────┐
                    │   External Sources   │
                    │──────────────────────│
                    │ • Blogs (RSS)        │
                    │ • Newsletters (RSS)  │
                    │ • YouTube Videos     │
                    └─────────┬────────────┘
                              │
                              ▼
┌──────────────────────────────────────────────────┐
│              Ingestion Layer                     │
│──────────────────────────────────────────────────│
│ blog_scraper.py                                  │
│ newsletter_scraper.py                            │
│ youtube_scraper.py                               │
│                                                  │
│ → Extract raw title, content, url, published_at  │
└─────────┬────────────────────────────────────────┘
          │
          ▼
┌──────────────────────────────────────────────────┐
│           Persistence Layer                      │
│──────────────────────────────────────────────────│
│ persist.py                                       │
│ • Deduplicate articles (URL-based)               │
│ • Save raw articles to DB                        │
└─────────┬────────────────────────────────────────┘
          │
          ▼
┌──────────────────────────────────────────────────┐
│                AI Layer                          │
│──────────────────────────────────────────────────│
│ processor.py                                     │
│ • Article summarization (once per article)       │
│ • Topic extraction (canonical topics)            │
│ • Digest overview generation                     │
│                                                  │
│ Powered by OpenRouter LLM                        │
└─────────┬────────────────────────────────────────┘
          │
          ▼
┌──────────────────────────────────────────────────┐
│               Database                           │
│──────────────────────────────────────────────────│
│ Tables:                                          │
│ • users (email, interests)                       │
│ • articles (summary, topic, takeaways)           │
│ • sources                                        │
│ • digests                                        │
└─────────┬────────────────────────────────────────┘
          │
          ▼
┌──────────────────────────────────────────────────┐
│         Personalization Engine                   │
│──────────────────────────────────────────────────│
│ generator.py                                     │
│ • Strict interest → topic filtering              │
│ • No fallback (hard enforcement)                 │
│ • Select user-relevant articles only             │
└─────────┬────────────────────────────────────────┘
          │
          ▼
┌──────────────────────────────────────────────────┐
│            Ranking Engine                        │
│──────────────────────────────────────────────────│
│ ranker.py                                        │
│ • Ranks articles per user                        │
│ • Same data → different output per user          │
└─────────┬────────────────────────────────────────┘
          │
          ▼
┌──────────────────────────────────────────────────┐
│           Digest Generation                      │
│──────────────────────────────────────────────────│
│ • Top 5 ranked articles                          │
│ • AI-generated overview                          │
│ • Digest saved to DB                             │
└─────────┬────────────────────────────────────────┘
          │
          ▼
┌──────────────────────────────────────────────────┐
│              Email Layer                         │
│──────────────────────────────────────────────────│
│ templates.py  → HTML email                       │
│ sender.py     → SMTP delivery                    │
│                                                  │
│ Personalized email per user                      │
└──────────────────────────────────────────────────┘

---

## 🗂️ Project Structure (Complete)

```text
ai-knowledge-digest/
│
├── .env                         # Environment variables (DB, SMTP, API keys)
├── .gitignore
├── alembic.ini                  # DB migration config (future use)
├── requirements.txt             # Python dependencies
│
├── app/
│   ├── main.py                  # Application entry point
│   ├── __init__.py
│   │
│   ├── ai/
│   │   ├── openrouter_client.py # Wrapper for OpenRouter LLM API
│   │   ├── processor.py         # AI summarization & overview generation
│   │   └── __init__.py
│   │
│   ├── config/
│   │   ├── settings.py          # Env-based config (DB, SMTP, API keys)
│   │   ├── logging.py           # Centralized logging config
│   │   └── __init__.py
│   │
│   ├── database/
│   │   ├── db.py                # SQLAlchemy engine & session
│   │   ├── models.py            # ORM models (User, Article, Digest, Source)
│   │   ├── migrations/
│   │   │   └── README.md
│   │   └── __init__.py
│   │
│   ├── ingestion/
│   │   ├── base.py              # Base scraper interface
│   │   ├── blog_scraper.py      # RSS blog scraping
│   │   ├── newsletter_scraper.py# Newsletter RSS scraping
│   │   ├── youtube_scraper.py   # YouTube transcript scraping
│   │   ├── persist.py           # Deduplication & DB storage
│   │   └── __init__.py
│   │
│   ├── ranking/
│   │   ├── ranker.py             # Interest-aware article ranking
│   │   └── __init__.py
│   │
│   ├── digest/
│   │   ├── generator.py          # Core personalization pipeline
│   │   ├── templates.py          # HTML email templates
│   │   └── __init__.py
│   │
│   ├── email/
│   │   ├── sender.py             # SMTP email sender
│   │   └── __init__.py
│   │
│   ├── scheduler/
│   │   ├── cron.py               # Daily job scheduler
│   │   └── __init__.py
│   │
│   ├── utils/
│   │   ├── topics.py             # Canonical topic & interest mapping
│   │   └── __init__.py
│   │
│   └── __pycache__/
│
├── scripts/
│   ├── init_db.py                # Seed users & sources
│   ├── backfill_topics.py        # AI topic backfill for old articles
│   ├── update_user_interests.py  # Normalize user interests
│   └── __pycache__/
│
├── docker/
│   ├── Dockerfile                # App container
│   ├── docker-compose.yml        # App + DB orchestration
│
├── logs/
│   └── ai_digest.log             # Runtime logs
│
└── README.md
```

---

## 🔍 Folder-by-Folder Explanation

---

### 🔹 `app/main.py`

**Application entry point**

* Initializes DB
* Starts scheduler
* Runs daily job in DEV mode
* Orchestrates the full pipeline

---

### 🔹 `app/ai/`

**AI responsibility only**

* `openrouter_client.py`

  * Handles LLM API calls
* `processor.py`

  * Summarizes articles
  * Extracts topics
  * Generates digest overview

✔ AI runs **once per article**, not per user (cost-efficient)

---

### 🔹 `app/database/`

**Persistent storage layer**

* `models.py`

  * User
  * Article
  * Digest
  * Source
* `db.py`

  * SQLAlchemy engine/session

✔ Clean separation between ORM & business logic

---

### 🔹 `app/ingestion/`

**Data collection layer**

* `blog_scraper.py` → RSS feeds
* `newsletter_scraper.py` → Newsletters
* `youtube_scraper.py` → Transcripts
* `persist.py`

  * Deduplicates articles
  * Saves to DB

✔ Easy to add new sources

---

### 🔹 `app/utils/topics.py`

**Canonical topic system**

Maps user interests → normalized topics.

Example:

```text
User interest: "MLOps"
Allowed topics: mlops, devops, cloud
```

✔ Prevents noisy keyword matching
✔ Ensures strict personalization

---

### 🔹 `app/ranking/`

**Personalized ranking engine**

Ranks articles based on:

* Topic relevance
* User interests
* Recency
* Source quality

✔ Same articles → different order per user

---

### 🔹 `app/digest/`

**Core business logic**

* `generator.py`

  * Enforces strict interest filtering
  * Runs ranking
  * Generates overview
  * Saves digest
* `templates.py`

  * HTML email layout
  * Short summaries for email

✔ No fallback = true personalization

---

### 🔹 `app/email/`

**Delivery layer**

* SMTP-based sender
* HTML + plain text support
* Batch-safe

---

### 🔹 `app/scheduler/`

**Automation layer**

* Daily cron job
* DEV mode auto-run
* Production-ready scheduling

---

### 🔹 `scripts/`

**One-time & maintenance scripts**

| Script                     | Purpose                       |
| -------------------------- | ----------------------------- |
| `init_db.py`               | Seed users & sources          |
| `backfill_topics.py`       | Add AI topics to old articles |
| `update_user_interests.py` | Normalize interests           |

---

## 🔐 Personalization Guarantees

* ❌ No random articles
* ❌ No cross-user reuse
* ❌ No fallback content
* ✅ Strict topic enforcement
* ✅ User-specific ranking

Each email is **uniquely generated**.

---

## 📌 Why This Architecture Is Strong

* Modular & scalable
* AI used correctly (not overused)
* Cost-efficient
* Production-style logging
* Clear data flow
* Easy to extend

---

## 🚀 Possible Improvements

* User dashboard
* Feedback loop
* Vector embeddings
* API endpoints
* Frontend client

---

## 👨‍💻 Author

**Priyanshu Patel**
Personalized AI Knowledge Digest Platform

---
