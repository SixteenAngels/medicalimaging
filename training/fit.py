"""Research training orchestration with best-validation checkpoint."""
import torch
from pathlib import Path
from training.dynamic_epoch import run_epoch

def fit(model, train_loader, val_loader, class_ids, task, output, device="cpu",
        epochs=30, patience=5, lr=1e-4, architecture="unspecified"):
    if epochs < 1 or patience < 1 or lr <= 0:
        raise ValueError("Invalid training configuration")
    if len(class_ids) < 2 or len(set(class_ids)) != len(class_ids):
        raise ValueError("Invalid class mapping")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    model.to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=max(0, patience//2))
    best, stale, history = float("inf"), 0, []
    for epoch in range(1, epochs+1):
        train = run_epoch(model, train_loader, device, task, optimizer)
        val = run_epoch(model, val_loader, device, task)
        scheduler.step(val["loss"])
        history.append({"epoch":epoch,"train":train,"val":val})
        if val["loss"] < best:
            best, stale = val["loss"], 0
            temp = output/"best.tmp"
            torch.save({"state_dict":model.state_dict(),"class_ids":list(class_ids),
                        "task":task,"architecture":architecture,"epoch":epoch,
                        "validation_loss":best}, temp)
            temp.replace(output/"best.pt")
        else:
            stale += 1
            if stale >= patience:
                break
    import json
    (output/"history.json").write_text(json.dumps(history, indent=2), encoding="utf-8")
    return history
