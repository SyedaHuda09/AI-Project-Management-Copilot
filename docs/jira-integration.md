# Jira integration

The app uses Atlassian OAuth 2.0 authorization-code flow (3LO). Register the exact value of JIRA_REDIRECT_URI in the Atlassian developer console. The callback validates the OAuth state cookie, exchanges the code and discovers accessible Jira cloud resources. This initial version selects the first accessible site and stores one connection.

For a real Jira issue creation, set the proposal's project key to a valid project key in that connected site. The initial UI proposal form uses DEMO as a safe placeholder; edit the API payload or UI to select a real project key before approving. Demo mode is active when no Jira connection exists.

Production follow-ups: site selection, encrypted token storage, refresh-token rotation, user authentication and per-user connections.
