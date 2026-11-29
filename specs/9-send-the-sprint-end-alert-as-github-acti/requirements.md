# Requirements

- REQ-1 (ubiquitous): The sprint-alert script shall run every gh label and gh issue call with the value of ISSUE_GH_TOKEN as GH_TOKEN.
- REQ-2 (ubiquitous): The sprint-alert script shall run the project board queries with the inherited GH_TOKEN.
- REQ-3 (event): When the open alert for a sprint has a different title or body from the new alert, the sprint-alert script shall add a comment with the new title to that issue.
- REQ-4 (event): When the open alert for a sprint has the same title and body as the new alert, the sprint-alert script shall make no write call to that issue.
- REQ-5 (unwanted): If ISSUE_GH_TOKEN is not set, then the sprint-alert script shall run the issue calls with the inherited GH_TOKEN.
- REQ-6 (event): When the script runs with --dry-run, the sprint-alert script shall print the alert and make no gh label or gh issue call.
- REQ-7 (ubiquitous): The sprint-alert workflow shall pass github.token to the sprint-alert script as ISSUE_GH_TOKEN and PROJECT_TOKEN as GH_TOKEN.
- REQ-8 (ubiquitous): The sprint-alert workflow shall run on the schedule 17 5 * * *.
