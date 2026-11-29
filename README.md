# UniLib — University Library Management System (SE3002 SQE)

A comprehensive Quality Assurance & Software Testing suite for **UniLib**, developed for **SE3002 — Software Quality Engineering (Assignment 3)** at the National University of Computer & Emerging Sciences (FAST-NUCES).

## Group Members
- **Muhammad Suleman** (24P-3114)
- **Sadam Hussain** (24P-3123)
- **Muhammad Huzaifa** (24P-3016)

## Project Overview & Testing Scope
**UniLib** is a Python Flask web application backed by an SQLite database and RESTful APIs. This repository contains automated white-box unit tests, browser UI automation scripts, REST API test collections, and performance load testing artifacts covering all core modules:
1. Student Registration & User Authentication
2. Book Catalog Management (CRUD Operations)
3. Catalog Search & Category Filtering
4. Book Issue, Return & Fine Calculation Workflow

## Repository Structure
```text
unilib-sqe-project/
├── app.py                                       # Main Flask application and REST API routes
├── library_logic.py                             # Student borrowing & fine calculation logic
├── test_whitebox.py                             # Pytest basis-path tests (V(G) = 8)
├── selenium-tests/
│   └── unilib_automation.test.js                # Selenium WebDriver UI automation suite
├── postman/
│   └── UniLib_API_Tests.postman_collection.json # Exported Postman Collection v2.1
├── jmeter/
│   ├── UniLib_Performance_TestPlan.jmx          # Apache JMeter 5.6.3 load test plan
│   └── summary_results.csv                      # Recorded JMeter performance metrics
├── .gitignore                                   # Git ignore rules
└── README.md                                    # Project setup and test execution guide
```

## Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/unilib-sqe-project.git
cd unilib-sqe-project
```

### 2. Install Python Dependencies
```bash
pip install flask pytest radon
```

### 3. Install Node.js Dependencies (for Selenium UI Tests)
```bash
cd selenium-tests
npm install selenium-webdriver
cd ..
```

### 4. Start the Local Application Server
```bash
python app.py
```
The UniLib application will run locally at `http://127.0.0.1:5000`.

## Test Execution Instructions

### 1. White-Box Basis-Path & Complexity Testing (Task 2)
Run all 8 independent execution path tests using `pytest` and verify Cyclomatic Complexity ($V(G) = 8$) using `radon`:
```bash
pytest test_whitebox.py -v
radon cc library_logic.py -s -a
```

### 2. Automated Browser UI Testing (Task 4)
Ensure the Flask server (`python app.py`) is running in a separate terminal, then execute the Selenium WebDriver suite:
```bash
node selenium-tests/unilib_automation.test.js
```

### 3. REST API Testing (Task 5)
1. Open **Postman Desktop** and import `postman/UniLib_API_Tests.postman_collection.json`.
2. Ensure `app.py` is running on `http://127.0.0.1:5000`.
3. Run the collection via **Postman Collection Runner** to execute all 6 requests and 12 automated assertions.

### 4. Performance & Load Testing (Task 6)
1. Open **Apache JMeter 5.6.3** and load `jmeter/UniLib_Performance_TestPlan.jmx`.
2. Execute the thread groups sequentially (5 concurrent users and 20 concurrent users, 5s ramp-up, 20 loops) against `GET /api/books` and view the **Summary Report**.

## Summary of Results
- **Black-Box Testing (Tasks 1 & 3):** 14 test cases executed (12 Passed, 2 Failed — uncovered `DEF-01` and `DEF-02`).
- **White-Box Testing (Task 2):** $V(G) = 8$ confirmed; 8/8 basis-path test cases passed (100%).
- **UI Automation (Task 4):** 4/4 automated Selenium test cases passed (100%).
- **API Testing (Task 5):** 6/6 API requests and 12/12 assertions passed (100%, avg. 106 ms).
- **Performance Testing (Task 6):** 500/500 requests completed with 0.00% error rate (30 ms avg. at 5 users; 75 ms avg. at 20 users).