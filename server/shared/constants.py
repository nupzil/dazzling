VGG_FEATURE_DIM = 4096
RESNET50_FEATURE_DIM = 2048

IMPORT_TASK_QUEUE_NAME = "import-task-queue"
DOMAIN_EVENT_QUEUE_NAME = "domain-event-bus"


def normalize_extension(ext: str) -> str:
    return ext.lstrip(".").lower()
