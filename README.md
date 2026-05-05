# 🛢️ WellReport AI

**Automated well data reporting for oil & gas — powered by Claude API**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![Claude API](https://img.shields.io/badge/Claude-API-orange.svg)](https://anthropic.com)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active-brightgreen.svg)]()

---

## The Problem

Every petroleum engineer knows this workflow:

1. Export raw data from the tool → **LAS or CSV file**
2. Open Excel, copy numbers manually
3. Paste into Word, fix formatting that breaks
4. Write the summary paragraph from scratch
5. Repeat for every well, every shift

**That's 3–5 hours per report. For data that already exists.**

---

## The Solution

WellReport AI takes your raw LAS/CSV well data and generates a **structured, professional PDF report in under 60 seconds.**

```
Input:  raw_well_data.csv  (Hook Load, Torque, ROP, Mud Weight, Depth...)
Output: WELL-HASSI001-Report.pdf  (Summary stats + data table + status flags)
```

No copy-paste. No formatting. No wasted hours.

---

## 📊 Results

| Metric | Before | After |
|--------|--------|-------|
| Time per report | 3–5 hours | < 60 seconds |
| Manual data entry | ~200 cells | 0 |
| Formatting errors | Common | Eliminated |
| Reports per shift | 1–2 | Unlimited |

---

## 🔧 Tech Stack

| Component | Technology |
|-----------|-----------|
| AI Engine | Claude API (Anthropic) |
| PDF Generation | ReportLab |
| Data Processing | Pandas |
| Automation | Make.com (webhook) |
| Language | Python 3.9+ |

---

## 📁 Sample Output

### Summary Statistics Table
```
Parameter    | Min      | Max      | Average
-------------|----------|----------|---------
Depth (m)    | 1000.00  | 1300.00  | 1150.00
Hook Load    | 148.00   | 208.00   | 182.71
Torque       | 15.20    | 25.10    | 18.81
ROP          | 4.20     | 22.10    | 15.77
Mud Weight   | 10.50    | 10.90    | 10.66
```

### Well Data with Status Flags
```
Depth | Hook_Load | Torque | ROP  | Mud_Weight | Status
------|-----------|--------|------|------------|--------
1000  | 205       | 15.2   | 22.1 | 10.5       | ✅ Stable
1050  | 208       | 15.8   | 21.5 | 10.5       | ✅ Stable
1100  | 195       | 16.1   | 20.8 | 10.6       | ✅ Stable
1150  | 188       | 17.5   | 18.2 | 10.6       | ⚠️ Caution
1200  | 175       | 19.2   | 15.1 | 10.7       | ⚠️ Caution
1250  | 160       | 22.8   | 8.5  | 10.8       | 🔴 Warning
1300  | 148       | 25.1   | 4.2  | 10.9       | 🔴 Warning
```

---

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/sidalinoufalk-AI/Well-Report-AI.git
cd Well-Report-AI
```

### 2. Install dependencies
```bash
pip install anthropic pandas reportlab
```

### 3. Set your API key
```bash
export ANTHROPIC_API_KEY="your-key-here"
```

### 4. Run with your data
```bash
python well_report.py --input your_well_data.csv --well-name HASSI-001
```

### 5. Get your PDF
```
✅ Report generated: HASSI-001_Report_2026-05-05.pdf
⏱️  Processing time: 47 seconds
📄 Pages: 3
```

---

## 📋 Input Format

Your CSV should contain these columns (LAS format also supported):

```csv
Depth,Hook_Load,Torque,ROP,Mud_Weight
1000,205,15.2,22.1,10.5
1050,208,15.8,21.5,10.5
...
```

---

## 🏗️ Architecture

```
CSV/LAS File
     │
     ▼
┌─────────────┐
│ Data Parser │  → Pandas (cleaning + validation)
└─────────────┘
     │
     ▼
┌─────────────┐
│ Claude API  │  → Intelligent analysis + status flagging
└─────────────┘
     │
     ▼
┌─────────────┐
│  ReportLab  │  → Professional PDF generation
└─────────────┘
     │
     ▼
  PDF Report
```

---

## 🌍 Use Cases

- **Well site engineers** — end-of-shift reporting
- **Drilling supervisors** — daily operational summaries
- **Data analysts** — batch processing multiple wells
- **Service companies** — client-ready deliverables

---

## 👷 About the Author

**Sidali Noufal Kadri** — Petroleum Measurement Technician + AI Automation Builder

3 years on drilling sites in Hassi Messaoud. Watched engineers copy well data into Word documents. Every. Single. Day.

That combination — petroleum domain knowledge + AI automation — is rare.  
Most developers don't understand the data.  
Most field technicians don't build automation tools.  
I sit at that intersection.

📧 sidalinoufalk@gmail.com  
🔗 [LinkedIn](https://linkedin.com/in/sidali-noufal-kadri)  
💼 [Upwork Profile](https://upwork.com)

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

*Built in Ouargla, Algeria 🇩🇿 — for the petroleum industry worldwide*
