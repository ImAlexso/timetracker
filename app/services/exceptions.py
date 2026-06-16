class BusinessRuleError(Exception):
    """Raised when a business rule is violated."""

    def __init__(self, messages):
        if isinstance(messages, str):
            messages = [messages]

        self.messages = messages
        super().__init__(" | ".join(messages))
