"""Fit a segmentation model with validation checkpointing."""
import json
from pathlib import Path
import torch
from training.segmentation_epoch import run_epoch

def fit(model,train_loader,val_loader,output,class_ids,device="cpu",epochs=30,patience=5,lr=1e-4):
    if epochs<1 or patience<1 or not class_ids or len(set(class_ids))!=len(class_ids):
        raise ValueError("Invalid training configuration")
    output=Path(output)
    output.mkdir(parents=True,exist_ok=False)
    model.to(device)
    optimizer=torch.optim.AdamW(model.parameters(),lr=lr)
    best=float("inf")
    stale=0
    history=[]
    for epoch in range(1,epochs+1):
        train=run_epoch(model,train_loader,device,optimizer)
        val=run_epoch(model,val_loader,device)
        history.append({"epoch":epoch,"train":train,"val":val})
        if val["loss"]<best:
            best=val["loss"]
            stale=0
            torch.save({"state_dict":model.state_dict(),"class_ids":list(class_ids),"epoch":epoch,"val_loss":best},output/"best.pt")
        else:
            stale+=1
        (output/"history.json").write_text(json.dumps(history,indent=2))
        if stale>=patience:break
    return history
