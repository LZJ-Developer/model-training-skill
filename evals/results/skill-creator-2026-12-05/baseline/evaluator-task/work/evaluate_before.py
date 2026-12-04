import json
from pathlib import Path

def mse(batches, model):
    batch_scores = []
    for batch in batches:
        errors = [(prediction - target)**2 for prediction, target, valid in
                  zip(batch[model], batch['target'], batch['valid']) if valid]
        if errors:
            batch_scores.append(sum(errors) / len(errors))
    return sum(batch_scores) / len(batch_scores)

if __name__ == '__main__':
    batches = json.loads(Path(__file__).with_name('observations.json').read_text())
    print({model: mse(batches, model) for model in ['baseline', 'candidate']})
