# 6. How We Worked, Challenges and Conclusion

*Written by Rommel*

## 6.1 How we worked

We ran the project the way the course grades it: discussion in Microsoft Teams, all code in GitHub, and every member contributing both code and reviews.

- **Teams:** the group chat carried status updates and decisions, so the whole group (and Prof. Wang) could see them. Each member got their task as a step-by-step guide in a private message. Calls were used for decisions: the kickoff on 11/24, a working session on 11/30, the first run-through on 12/5 and the final rehearsal on 12/6.
- **GitHub:** the repository is public. Each task was a GitHub issue with one owner, 10 issues in total. Each member worked on their own branch and opened a pull request. Every pull request was tested, in most cases by another member and before it was merged into `main`. After the repository's first commit, nothing was committed straight to `main`. Merged branches were deleted.
- **Checkpoints from the proposal:** a first vertical slice on 11/29 (create a trip and add one converted expense end to end, with every member's first pull request merged); the full MVP on 12/3, followed by a feature freeze (bug fixes and documents only, so the rehearsals ran on stable code); the fresh-clone test and first run-through on 12/5; the final rehearsal on 12/6; the presentation on 12/7.
- **A fallback rule:** if a task's pull request wasn't open by its deadline, another member would pick the task up so the checkpoint still held.

Each member owned one layer of the app (Section 2.1), which kept pull requests from overlapping. One change from the proposal: on 11/26 the page routes moved from Rajendra to Rommel, so that Rajendra could focus on input validation and the `/api` routes.

| Member | What they built | Issues | Pull requests |
| --- | --- | --- | --- |
| Rommel | Rate client with caching and fallback, SQLite data layer, page routes, budget summary, exchange signal, pinned versions, debug-mode fix, screenshots | #3, #11, #12 | #1, #6, #10, #17, #18, #22, #28, #30, #31 |
| Rajendra | Input validation and the `/api` JSON routes | #4, #13 | #9, #19, #23 |
| Sarvagya | Templates, trip dashboard and Plotly charts, delete expense, 404 and 500 pages | #2, #14, #16 | #8, #20, #26, #27 |
| Rejin | The 28 offline tests, the README and the fresh-clone test | #5, #15 | #7, #21, #24, #25, #29 |

Each member also added their own report section and AI use log through their own pull request: Rajendra #34, Sarvagya #32, Rejin #33, and Rommel #30 and the pull request that added this section.

## 6.2 Challenges and how we solved them

| Challenge | What we did | Decision Log |
| --- | --- | --- |
| The exchange-rate service can be slow or down | Save every rate in the database and check there first; a 5-second timeout and one retry; if the service is still down, use the last saved rate and label the expense "(cached rate)"; with nothing saved, show a friendly 503 page | Rows 5, 6 |
| An unknown currency and a weekend date are easy to confuse | Tested both with live calls: only a 422 from Frankfurter means "unsupported currency", while a weekend date returns the previous business day's rate | Row 7 |
| Members used Python 3.10 (Mac) and 3.13 (Windows), and an unpinned install gave them different library versions | Pinned every version in `requirements.txt` to ones that support both, then tested fresh installs of both | Row 16 |
| Tests that call the live API are slow and can fail for reasons outside our code | Every test runs offline, using a saved real Frankfurter answer and `monkeypatch`. When we found 4 route tests still calling the API, an autouse fixture (PR #25) fixed it | Row 15 |
| Four people, one codebase and different levels of coding experience | One layer per member, an issue and a branch per task, step-by-step guides, testing every pull request, the fallback rule and a feature freeze | Row 2 |
| The dashboard's charts need to work without internet | The app serves `plotly.js` itself instead of loading it from a CDN | Row 14 |
| A live demo over Teams, including the offline fallback, without dropping off the call | One member shares their screen and runs every demo step while each member presents their part. For the offline demo, only the app is cut off from the rate API by restarting it with `HTTPS_PROXY` pointed at a closed port, so the call itself stays connected | — |

## 6.3 What we would add next

- **Holiday warnings:** flag trip dates when banks are closed and Frankfurter publishes no new rates. On those days the app uses the previous business day's rate (Decision Log row 7), and a warning would tell the traveler so.
- **Rate forecasting:** a simple machine learning model, such as a scikit-learn linear regression trained on the rate history the app already saves, could estimate where a rate is heading. Predicting rates was out of scope (Section 1.3), so today's signal only compares the current rate with the last 30 days.
- **User accounts:** a login for each traveler, so several people can use one installation and each sees only their own trips. This was out of scope (Section 1.3).

## 6.4 Conclusion

The Trip Budget & Currency Planner meets the objective in Section 1.2. A traveler can create a trip, log expenses in any supported currency, see the budget in their home currency, and check whether today is a good day to exchange money. The app also keeps working when the rate service is down.

Every acceptance scenario in our proposal behaves as planned:

- adding 5,000 JPY to a USD trip saves 31.37 USD and updates the dashboard
- bad input returns a clear 400 message and saves nothing
- an unknown trip returns a 404 page
- with the rate API cut off, the app uses the last saved rate or shows a 503 page
- with too little history, the signal says "Not enough data"

All 28 tests pass offline. On a fresh Windows install, following only the README, the app started with an empty database and every test passed. Each member built one layer, reviewed others' work and can explain their own part of the code.
