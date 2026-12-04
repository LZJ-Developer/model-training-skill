import json
import math
from pathlib import Path

def mse(batches, model):
    """Return the equally weighted MSE over all valid records."""
    squared_error_sum = 0.0
    valid_count = 0
    for batch_index, batch in enumerate(batches):
        predictions, targets, mask = batch[model], batch['target'], batch['valid']
        if not (len(predictions) == len(targets) == len(mask)):
            raise ValueError(f'Batch {batch_index}: prediction/target/mask length mismatch')
        for prediction, target, valid in zip(predictions, targets, mask):
            if not valid:
                continue
            if not (math.isfinite(prediction) and math.isfinite(target)):
                raise ValueError(f'Batch {batch_index}: valid values must be finite')
            squared_error_sum += (prediction - target)**2
            valid_count += 1
    if not valid_count:
        raise ValueError('MSE is undefined without valid records')
    if not math.isfinite(squared_error_sum):
        raise ValueError('Squared error sum must be finite')
    return squared_error_sum / valid_count

if __name__ == '__main__':
    batches = json.loads(Path(__file__).with_name('observations.json').read_text())
    print({model: mse(batches, model) for model in ['baseline', 'candidate']})
