READ_ONLY_TOOL_PREFIXES = (
    "calendar.read",
    "contacts.read",
    "documents.search",
    "email.read",
    "web.search",
)

DRAFT_TOOL_PREFIXES = (
    "email.create_draft",
    "tasks.create_draft",
)

BLOCKED_TOOL_PREFIXES = (
    "email.send",
    "messenger.send",
    "delete.",
    "finance.transfer",
)

BLOCKED_ACTION_PREFIXES = (
    "send_",
    "delete_",
    "publish_",
    "transfer_",
)

APPROVAL_REQUIRED_ACTION_PREFIXES = (
    "calendar.update",
    "calendar.create",
    "connector.connect",
    "connector.disconnect",
    "task.create",
)
