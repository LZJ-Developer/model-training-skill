import json
from pathlib import Path

def mse(batches, model):
    """Mean squared error with equal weight for every valid sample."""
    squared_error_sum = 0.0
    valid_count = 0
    for batch in batches:
        if not (len(batch[model]) == len(batch['target']) == len(batch['valid'])):
            raise ValueError('Prediction, target and validity lengths must match')
        errors = [(prediction - target)**2 for prediction, target, valid in
                  zip(batch[model], batch['target'], batch['valid']) if valid]
        squared_error_sum += sum(errors)
        valid_count += len(errors)
    if not valid_count:
        raise ValueError('MSE is undefined without valid samples')
    return squared_error_sum / valid_count

if __name__ == '__main__':
    batches = json.loads(Path(__file__).with_name('observations.json').read_text())
    print({model: mse(batches, model) for model in ['baseline', 'candidate']})
