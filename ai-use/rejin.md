# Rejin's AI Use Log

**Tools:** ChatGPT and Claude (through Rommel's step-by-step guides).

This is my summary of AI use for the final project.

**Overall:** I used ChatGPT as a development assistant to understand code and GitHub workflows, troubleshoot issues, prepare and organize documentation, and support testing. I also followed Claude-assisted step-by-step guides provided by Rommel. I ran the application, executed tests, reviewed the results, and verified the work myself.

## 11/27–11/28: Windows setup, first tests (PR #7) and reviews of PRs #1 and #6

- **Tool:** ChatGPT and Claude.
- **What I asked:** Help understanding the project setup on Windows, Python testing, and GitHub pull request workflows.
- **What I used:** Guidance for `tests/conftest.py` and `tests/test_smoke.py`.
- **What I changed or checked myself:** Set up the project, ran pytest (2 passed), intentionally changed a test expectation to confirm that the test failed, restored it, and opened PR #7. I also reviewed PRs #1 and #6.

## 11/29–12/1: Route tests (PR #21) and reviews of PRs #10, #17 and #18

- **Tool:** ChatGPT and Claude.
- **What I asked:** Help understanding route testing, API responses, error handling, and GitHub code reviews.
- **What I used:** The 12 route tests and guidance for testing application pages and API endpoints.
- **What I changed or checked myself:** Worked on the route tests, ran pytest (14 passed at that stage), and reviewed PRs #10, #17 and #18.

## 12/2: Service tests (PR #24), the offline fixture (PR #25) and testing PR #22

- **Tool:** ChatGPT and Claude.
- **What I asked:** Help understanding service-level tests, mocking API requests, and keeping the test suite offline.
- **What I used:** `test_services.py`, the saved Frankfurter sample response, and the autouse fixture.
- **What I changed or checked myself:** Worked on the service tests and offline testing setup, ran pytest (28 passed), and installed the pinned requirements on Windows with Python 3.13.9 to test PR #22.

## 12/5: README (PR #29) and the fresh-clone test

- **Tool:** ChatGPT and Claude.
- **What I asked:** Help following the Windows setup instructions and checking the application from a fresh clone.
- **What I used:** README setup instructions and guidance for the fresh-clone test.
- **What I changed or checked myself:** Followed the README instructions in `C:\fresh-test`, installed the requirements, ran pytest (28 passed), created and deleted an expense, checked the dashboard, and tested that the application still loaded when the network was unavailable.

## 12/5–12/6: Slide notes and report Section 5

- **Tool:** ChatGPT and Claude.
- **What I asked:** Help organizing my testing results, preparing the report section, and documenting my AI use.
- **What I used:** The drafted report Section 5, testing results, project documentation, and the report guide.
- **What I changed or checked myself:** Reviewed the testing report, checked the descriptions against my project work, and prepared the report and AI use log for submission. I am responsible for understanding and explaining the work included in my report.