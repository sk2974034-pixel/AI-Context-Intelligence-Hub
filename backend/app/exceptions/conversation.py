class ConversationError(Exception):
    pass

class ConversationNotFoundError(ConversationError):
    pass

class ConversationAccessDeniedError(ConversationError):
    pass

class ConversationValidationError(ConversationError):
    pass

class ConversationMessageError(ConversationError):
    pass

class ConversationGenerationError(ConversationError):
    pass
