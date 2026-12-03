# codexofweights_lab (private)

The construction site of the agent. The agent writes here by itself (secret LAB_TOKEN in the agent repository); nothing here needs cleaning by hand.

- `lab/tools_pending`, `lab/tools_active`, `lab/modules_pending`, `lab/modules_approved`, `lab/projects`, `lab/experiments`, `lab/reports`, `lab/content`: tools, module designs and projects (idle ideas expire after 14 days, finished projects go to the archive).
- `lab/skills`: habits learned from results (`auto_social_*`, `auto_code_*`): short "when / do" cards, at most 8 per source.
- `lab/journal/YYYY-MM.jsonl`: the build journal (every dry test of a module: what, passed of total, first error).
- `lab/data/stop_YYYY-MM-DD.jsonl`: labelled data of the stop-intent check ({"t": text, "y": verdict, "m": model, "d": day}). It is the training set for a small model of its own. The texts are other people's public messages: this repository must stay private.
- `lab/rejected`: archive of what was declined, emptied by the agent after 14 days.
- `train/`: scripts to train a small model on the labelled data (see `train/train_stop.py`).

Rules: the agent never edits its core here by itself; a change of the core is only a proposal that the owner accepts or declines. Everything is free: no paid services, one account per provider.
