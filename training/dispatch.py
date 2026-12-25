"""Explicit task/architecture dispatch for research training."""
def train(config):
    if config.get("research_only") is not True:
        raise ValueError("Research-only acknowledgement required")
    task=config.get("task")
    if task in ("single_label","multi_label"):
        from training.train_configured import train as run
    elif task=="segmentation":
        from training.train_segmentation import train as run
    elif task in ("detection","instance_segmentation"):
        from training.train_detection import train as run
    elif task=="multimodal_classification":
        from training.train_fusion import train as run
    else:
        raise ValueError("Training task not integrated; no fallback")
    return run(config)
