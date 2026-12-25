"""COCO-style detection evaluation via TorchMetrics."""
def evaluate(predictions,targets):
    from torchmetrics.detection.mean_ap import MeanAveragePrecision
    if not predictions or len(predictions)!=len(targets):raise ValueError("Aligned nonempty predictions and targets required")
    metric=MeanAveragePrecision(box_format="xyxy",iou_type="bbox",class_metrics=True)
    metric.update(predictions,targets)
    return {k:v.detach().cpu().tolist() for k,v in metric.compute().items()}
