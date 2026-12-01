Feature: Sprint-end alert reaches the owner by email
  The alert is written by github-actions[bot], so GitHub emails the assignee.

  @REQ-1 @unit
  Scenario: Issue calls use the workflow token
    Given the environment has GH_TOKEN "project-token" and ISSUE_GH_TOKEN "issue-token"
    And a sprint ends tomorrow with 3 open items
    And no open alert exists for the sprint
    When the sprint-alert script runs
    Then every gh label call and every gh issue call uses the token "issue-token"

  @REQ-2 @unit
  Scenario: Project queries use the project token
    Given the environment has GH_TOKEN "project-token" and ISSUE_GH_TOKEN "issue-token"
    When the script loads the sprint state from the project board
    Then the gh api graphql call uses the token "project-token"

  @REQ-3 @unit
  Scenario: A changed alert gets a comment
    Given the environment has GH_TOKEN "project-token" and ISSUE_GH_TOKEN "issue-token"
    And an open alert titled "ends tomorrow" exists for the sprint
    And the sprint now ends today with 3 open items
    When the sprint-alert script runs
    Then the alert is edited with the token "issue-token"
    And a comment with the new title is added with the token "issue-token"

  @REQ-4 @unit
  Scenario: An unchanged alert gets no write call
    Given an open alert exists for the sprint with the same title and body as the new alert
    When the sprint-alert script runs
    Then no gh issue edit call is made
    And no gh issue comment call is made

  @REQ-5 @unit
  Scenario: The issue token is missing
    Given the environment has GH_TOKEN "project-token" and no ISSUE_GH_TOKEN
    And no open alert exists for the sprint
    When the sprint-alert script runs
    Then every gh issue call uses the token "project-token"

  @REQ-6 @unit
  Scenario: Dry run prints the alert only
    Given a sprint ends tomorrow with 3 open items
    When the sprint-alert script runs with --dry-run
    Then the output contains the alert title and body
    And no gh label call is made
    And no gh issue call is made

  @REQ-7 @unit
  Scenario: The workflow passes both tokens
    Given the file .github/workflows/sprint-alert.yml
    When a reader looks at the step that runs the sprint-alert script
    Then ISSUE_GH_TOKEN is set from github.token
    And GH_TOKEN is set from secrets.PROJECT_TOKEN

  @REQ-8 @unit
  Scenario: The schedule is off-peak
    Given the file .github/workflows/sprint-alert.yml
    When a reader looks at the schedule
    Then the cron expression is "17 5 * * *"

  @REQ-9 @unit
  Scenario: An alert is closed when its sprint has no open items
    Given an open alert exists for the sprint
    And the sprint has no open items
    When the sprint-alert script runs
    Then the alert is closed with the token "issue-token"
    And the close comment says that the sprint has no open items

  @REQ-10 @unit
  Scenario: An alert stays open when its sprint has open items
    Given an open alert exists for the sprint
    And the sprint ended 5 days ago with 2 open items
    When the sprint-alert script runs
    Then no gh issue close call is made
