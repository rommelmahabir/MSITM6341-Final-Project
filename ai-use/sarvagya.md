# Sarvagya's AI Use Log

Tools: ChatGPT. I also used the step-by-step project guidance shared by Rommel. Add Claude here only if you personally used Claude directly while completing the project.

Overall: I used AI as a development and problem-solving assistant to help understand implementation steps, troubleshoot Flask backend and frontend integration issues, improve route validation and error handling, and review test behavior. I made the project changes, ran the application and tests, and checked the relevant behavior myself rather than treating AI output as automatically correct.

## 11/28: Page templates (PR #8)

- Tool: ChatGPT.
- What I asked: Help understanding the template task, organizing the shared page layout, and implementing the trip-list and trip-detail pages with the required form fields.
- What I used: Guidance while creating and refining `base.html`, `index.html`, `trip.html`, and the `preview_templates.py` helper.
- What I changed or checked myself: Created and saved the template files, ran the preview helper, opened the pages with sample data, and opened PR #8.

## 11/30–12/1: Error pages (PR #20) and reviews of PRs #17 and #18

- Tool: ChatGPT.
- What I asked: Help implementing custom 404 and 500 pages and understanding how Flask should respond differently to browser routes and API routes.
- What I used: Explanations and troubleshooting guidance for the error templates and handlers in `app.py`.
- What I changed or checked myself: Implemented the templates and handlers, tested a missing trip route and an unknown API route, checked that browser requests showed the friendly HTML page and API requests returned JSON, and reviewed PRs #17 and #18. I also suggested sorting the rate history by date, which was added to PR #18.

## 12/2: Delete expense (PR #26) and the trip dashboard (PR #27)

- Tool: ChatGPT.
- What I asked: Help planning and debugging the delete-expense route and dashboard work, including expected HTTP status codes, page behavior, and test results.
- What I used: Step-by-step explanations and troubleshooting suggestions for the POST delete route, dashboard summary, charts, and exchange-signal display.
- What I changed or checked myself: Implemented and tested the delete flow, checked that deleting an expense updated the trip view, and checked the expected 404 response for a missing expense and 405 response for a GET request to the delete endpoint. I also checked the dashboard's budget summary, progress bar, 90% warning, category chart, exchange signal, and rate-history chart. I ran the project tests; the task guide records 28 passing tests.

## 12/4–12/6: Slide notes and report Section 4

- Tool: ChatGPT.
- What I asked: Help organizing my implementation contributions into a clear final-report section and documenting how I used AI.
- What I used: The Section 4 draft and the project task guide as a starting point for the report and this AI-use log.
- What I changed or checked myself: Reviewed the report against the features I worked on and the relevant pull requests. I will make any wording changes needed so I can explain each technical detail, verify that the screenshot paths exist in the repository, and check that the two files are the only files included in the report PR.

I used AI for explanations, drafting, and troubleshooting. I remained responsible for the code changes, testing, reviewing the results, and deciding what to include in the project.
