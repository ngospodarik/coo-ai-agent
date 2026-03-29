from tools.context import CalendarReadTool, ContactReadTool, DocumentReadTool, EmailReadTool


DEMO_CALENDAR_DATA = {
    "work": {
        "default": [
            "09:00 Team standup",
            "11:00 Product planning",
            "16:00 Client follow-up",
        ]
    },
    "personal": {
        "default": [
            "08:30 Workout",
            "19:00 Family dinner",
        ]
    },
}

DEMO_EMAIL_DATA = {
    "work": {
        "default": [
            "Budget approval thread",
            "Reply to client proposal",
        ]
    },
    "personal": {
        "default": [
            "Travel booking confirmation",
        ]
    },
}

DEMO_CONTACT_DATA = {
    "alex ivanov": [
        "Курирует операционные процессы и любит конкретные договоренности.",
        "Обычно ждет короткие решения и четкие сроки.",
    ],
    "anna petrova": [
        "Сильна в продуктовой стратегии и задает неудобные, но полезные вопросы.",
        "Любит, когда встреча заканчивается зафиксированными owner'ами.",
    ],
}

DEMO_DOCUMENT_DATA = {
    "quarterly planning": [
        "Ключевая тема: приоритизация найма и удержание фокуса команды.",
        "Есть риск распыления между тремя параллельными инициативами.",
    ],
    "partner sync": [
        "Нужно согласовать ближайшие шаги и дедлайн по совместному предложению.",
        "Открытый вопрос: кто владелец следующего черновика документа.",
    ],
}


class DemoCalendarReadTool(CalendarReadTool):
    tool_name = "calendar.read.demo"

    def list_events(self, *, user_id: str, workspace: str, date: str) -> list[str]:
        del user_id, date
        workspace_data = DEMO_CALENDAR_DATA.get(workspace, {})
        return list(workspace_data.get("default", []))


class DemoEmailReadTool(EmailReadTool):
    tool_name = "email.read.demo"

    def list_unanswered_threads(self, *, user_id: str, workspace: str, date: str) -> list[str]:
        del user_id, date
        workspace_data = DEMO_EMAIL_DATA.get(workspace, {})
        return list(workspace_data.get("default", []))


class DemoContactReadTool(ContactReadTool):
    tool_name = "contacts.read.demo"

    def get_attendee_notes(self, *, user_id: str, workspace: str, attendee: str) -> list[str]:
        del user_id, workspace
        return list(DEMO_CONTACT_DATA.get(attendee.strip().lower(), []))


class DemoDocumentReadTool(DocumentReadTool):
    tool_name = "documents.search.demo"

    def get_project_notes(self, *, user_id: str, workspace: str, title: str) -> list[str]:
        del user_id, workspace
        return list(DEMO_DOCUMENT_DATA.get(title.strip().lower(), []))
