"""Template (untested on a GPU): fine-tune a small open model as a yes/no classifier of the stop-intent check.
Run on a free GPU (Kaggle or Colab): upload lab/data/stop_*.jsonl, then `pip install transformers peft datasets accelerate` and `python train_stop.py`.
Compare the result with the big model on the SAME held-out lines before replacing anything; keep the old path as the fallback."""
import glob, json, random
from datasets import Dataset
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForSequenceClassification, AutoTokenizer, Trainer, TrainingArguments
BASE = "distilbert-base-multilingual-cased"      # small, free, handles Russian and English
rows, seen = [], set()
for f in sorted(glob.glob("stop_*.jsonl")):
    for l in open(f, encoding="utf-8"):
        try: r = json.loads(l)
        except Exception: continue
        if r.get("y") in (True, False) and r["t"] not in seen: seen.add(r["t"]); rows.append({"text": r["t"], "label": int(r["y"])})
random.seed(1); random.shuffle(rows); cut = int(len(rows) * 0.85); tr, ev = rows[:cut], rows[cut:]
print("train", len(tr), "held out", len(ev))
tok = AutoTokenizer.from_pretrained(BASE); model = get_peft_model(AutoModelForSequenceClassification.from_pretrained(BASE, num_labels=2), LoraConfig(r=8, lora_alpha=16, target_modules=["q_lin", "v_lin"], task_type="SEQ_CLS"))
enc = lambda d: Dataset.from_list(d).map(lambda b: tok(b["text"], truncation=True, max_length=192, padding="max_length"), batched=True)
t = Trainer(model=model, args=TrainingArguments("out", num_train_epochs=3, per_device_train_batch_size=16, learning_rate=2e-4, report_to=[]), train_dataset=enc(tr))
t.train()
import numpy as np
pred = np.argmax(t.predict(enc(ev)).predictions, axis=1); acc = float((pred == np.array([r["label"] for r in ev])).mean()); print("held-out accuracy", acc)
model.save_pretrained("stop_lora"); tok.save_pretrained("stop_lora")
